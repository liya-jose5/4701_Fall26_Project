from functools import wraps
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, jsonify, session
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import check_password_hash
from config import Config
from db.database import get_db_connection
from models import User, load_user

# HELPER FUNCTION
def get_database_user_id():
    """
    Extract the numeric database ID from Flask-Login's
    role-prefixed user ID.
    """
    return int(current_user.id.split(":", 1)[1])

# --------------------------------------------------
# FLASK CONFIGURATION
# --------------------------------------------------
app = Flask(__name__)
app.config.from_object(Config)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.user_loader(load_user)

# --------------------------------------------------
# ROLE AUTHORIZATION
# --------------------------------------------------
def role_required(required_role):
    def decorator(function):
        @wraps(function)
        @login_required
        def wrapper(*args, **kwargs):
            if current_user.role != required_role:
                return "Access denied", 403
            return function(*args, **kwargs)
        return wrapper
    return decorator

# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------
@app.route("/")
def home():
    return redirect(url_for("login"))

# --------------------------------------------------
# CUSTOMER / EMPLOYEE LOGIN
# --------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "").strip().lower()

        # Validate selected account type
        if role not in ("customer", "employee"):
            flash("Please select a valid account type.", "error")
            return render_template("partials/login.html")

        # Validate email and password
        if not email or not password:
            flash("Please enter your email and password.", "error")
            return render_template("partials/login.html")

        db = None
        cursor = None

        try:
            # Connect using the selected database account
            db = get_db_connection(role)
            cursor = db.cursor()

            # ------------------------------------------
            # CUSTOMER LOGIN QUERY
            # ------------------------------------------
            if role == "customer":
                cursor.execute("""
                    SELECT customer_id,
                           customer_name,
                           password_hash
                    FROM SYSTEM.CUSTOMER
                    WHERE LOWER(email) = LOWER(:email)
                """, {"email": email})

            # ------------------------------------------
            # EMPLOYEE LOGIN QUERY
            # ------------------------------------------
            elif role == "employee":
                cursor.execute("""
                    SELECT employee_id,
                           employee_name,
                           password_hash,
                           is_active
                    FROM SYSTEM.EMPLOYEE
                    WHERE LOWER(email) = LOWER(:email)
                """, {"email": email})
            user_data = cursor.fetchone()

            # ------------------------------------------
            # CHECK IF ACCOUNT EXISTS
            # ------------------------------------------
            if user_data is None:
                flash("Invalid email or password.", "error")
                return render_template("partials/login.html")
            user_id = user_data[0]
            name = user_data[1]
            password_hash = user_data[2]

            # ------------------------------------------
            # CHECK EMPLOYEE ACCOUNT STATUS
            # ------------------------------------------
            if role == "employee":

                if str(user_data[3]).upper() != "Y":
                    flash("This employee account is inactive.", "error")
                    return render_template("partials/login.html")

            # ------------------------------------------
            # VERIFY PASSWORD
            # ------------------------------------------
            if not password_hash or not check_password_hash(
                password_hash, password
            ):
                flash("Invalid email or password.", "error")
                return render_template("partials/login.html")

            # ------------------------------------------
            # CREATE AUTHENTICATED USER
            # ------------------------------------------
            user = User(
                user_id=user_id,
                name=name,
                role=role
            )
            login_user(user)

            # ------------------------------------------
            # REDIRECT BASED ON ACCOUNT TYPE
            # ------------------------------------------
            if role == "customer":
                return redirect(url_for("customer_tracking"))
            elif role == "employee":
                return redirect(url_for("employee_customers_report"))
        except Exception:
            app.logger.exception("Login failed")
            flash(
                "Unable to log in. Please check your account "
                "information or try again.",
                "error"
            )

        finally:
            if cursor is not None:
                cursor.close()
            if db is not None:
                db.close()
    return render_template("partials/login.html")



# ============================================================
# CUSTOMER TRACKING PAGE
# ============================================================

@app.route("/customer/tracking")
@role_required("customer")
def customer_tracking():

    connection = None
    cursor = None

    try:
        connection = get_db_connection("customer")
        cursor = connection.cursor()

        customer_id = get_database_user_id()

        # Retrieve active orders and their latest package status.
        # V_PACKAGE_STATUS provides the latest tracking event,
        # previous location, current location, and next location.
        cursor.execute("""
            SELECT
                co.order_id,
                co.order_date,
                co.delivery_date,
                co.package_id,
                ps.status,
                ps.last_updated,
                ps.previous_location,
                ps.current_location,
                ps.next_location,
                ps.tracking_number

            FROM SYSTEM.CUSTOMER_ORDER co

            LEFT JOIN SYSTEM.V_PACKAGE_STATUS ps
                ON ps.package_id = co.package_id

            WHERE co.customer_id = :customer_id
              AND co.delivery_date IS NULL

            ORDER BY co.order_date DESC, co.order_id DESC
        """, {"customer_id": customer_id})

        rows = cursor.fetchall()

        current_orders = []

        for row in rows:
            current_orders.append({
                "order_id": row[0],
                "order_date": (
                    row[1].strftime("%Y-%m-%d")
                    if row[1] else "N/A"
                ),
                "delivery_date": (
                    row[2].strftime("%Y-%m-%d")
                    if row[2] else "Not delivered"
                ),
                "package_id": row[3],
                "status": row[4] or "Awaiting tracking update",
                "event_time": (
                    row[5].strftime("%Y-%m-%d %H:%M")
                    if row[5] else "N/A"
                ),
                "previous_location": row[6] or "N/A",
                "current_location": row[7] or "Awaiting pickup",
                "next_location": row[8] or "Not yet specified",
                "tracking_number": row[9] or (
                    f"PKG{int(row[3]):06d}"
                    if row[3] is not None else "N/A"
                )
            })

        return render_template(
            "customer/tracking.html",
            customer_name=current_user.name,
            current_orders=current_orders
        )

    except Exception:
        app.logger.exception("Customer tracking page failed")
        flash("Unable to load your tracking information.", "error")
        return redirect(url_for("customer_orders"))

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()



# ============================================================
# SEARCH TRACKING HISTORY BY PACKAGE ID
# ============================================================

@app.route("/customer/tracking/search", methods=["POST"])
@role_required("customer")
def search_package_tracking():

    connection = None
    cursor = None

    try:
        data = request.get_json(silent=True) or {}

        package_id = int(data.get("package_id"))
        customer_id = get_database_user_id()

        if package_id < 1:
            return jsonify({
                "success": False,
                "message": "Enter a valid package ID."
            }), 400

        connection = get_db_connection("customer")
        cursor = connection.cursor()

        # Verify that the package belongs to this customer.
        cursor.execute("""
            SELECT
                order_id,
                order_date,
                delivery_date
            FROM SYSTEM.CUSTOMER_ORDER
            WHERE customer_id = :customer_id
              AND package_id = :package_id
            FETCH FIRST 1 ROW ONLY
        """, {
            "customer_id": customer_id,
            "package_id": package_id
        })

        order = cursor.fetchone()

        if not order:
            return jsonify({
                "success": False,
                "message": (
                    "No order with this package ID was found "
                    "in your account."
                )
            }), 404

        # Retrieve the complete tracking history using the view.
        cursor.execute("""
            SELECT
                tracking_id,
                tracking_number,
                status,
                event_time,
                current_location,
                next_location,
                warehouse_name

            FROM SYSTEM.V_TRACKING_HISTORY

            WHERE package_id = :package_id

            ORDER BY event_time ASC, tracking_id ASC
        """, {"package_id": package_id})

        tracking_rows = cursor.fetchall()

        tracking_history = []

        for row in tracking_rows:
            tracking_history.append({
                "tracking_id": row[0],
                "tracking_number": row[1],
                "event_type": row[2],
                "event_time": (
                    row[3].strftime("%Y-%m-%d %H:%M")
                    if row[3] else "N/A"
                ),
                "current_location": row[4] or "N/A",
                "next_location": row[5] or "N/A",
                "warehouse_name": row[6] or "N/A"
            })

        if not tracking_history:
            return jsonify({
                "success": False,
                "message": (
                    "This package belongs to your account, "
                    "but no tracking events have been recorded yet."
                )
            }), 404

        # Retrieve the latest package status.
        cursor.execute("""
            SELECT
                tracking_number,
                status,
                previous_location,
                current_location,
                next_location,
                last_updated,
                warehouse_name

            FROM SYSTEM.V_PACKAGE_STATUS

            WHERE package_id = :package_id
        """, {"package_id": package_id})

        latest = cursor.fetchone()

        return jsonify({
            "success": True,
            "package_id": package_id,
            "tracking_number": latest[0],
            "order_id": order[0],
            "order_date": (
                order[1].strftime("%Y-%m-%d")
                if order[1] else "N/A"
            ),
            "delivery_date": (
                order[2].strftime("%Y-%m-%d")
                if order[2] else "Not delivered"
            ),
            "status": latest[1] or "Awaiting tracking update",
            "previous_location": latest[2] or "N/A",
            "current_location": latest[3] or "N/A",
            "next_location": latest[4] or "N/A",
            "last_updated": (
                latest[5].strftime("%Y-%m-%d %H:%M")
                if latest[5] else "N/A"
            ),
            "warehouse_name": latest[6] or "N/A",
            "tracking_history": tracking_history
        })

    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Please enter a valid numeric package ID."
        }), 400

    except Exception:
        app.logger.exception("Package tracking search failed")

        return jsonify({
            "success": False,
            "message": "Unable to retrieve tracking information."
        }), 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()



# --------------------------------------------------
# CUSTOMER ORDERS
# --------------------------------------------------
@app.route("/customer/orders")
@role_required("customer")
def customer_orders():
    return render_template(
        "customer/orders.html",
        customer_name=current_user.name
    )

# --------------------------------------------------
# CUSTOMER RETURNS
# --------------------------------------------------
@app.route("/customer/returns")
@role_required("customer")
def customer_returns():
    return render_template(
        "customer/returns.html",
        customer_name=current_user.name
    )

# --------------------------------------------------
# EMPLOYEE CUSTOMERS REPORT
# --------------------------------------------------
@app.route("/employee/customers_report")
@role_required("employee")
def employee_customers_report():
    db = None
    cursor = None
    try:
        # Connect using the employee database account
        db = get_db_connection("employee")
        cursor = db.cursor()
        # --------------------------------------------------
        # 1. Retrieve customer information and statistics
        # --------------------------------------------------
        cursor.execute("""
            WITH order_stats AS (
                SELECT
                    co.customer_id,
                    COUNT(*) AS total_orders
                FROM SYSTEM.CUSTOMER_ORDER co
                GROUP BY co.customer_id
            ),

            return_stats AS (
                SELECT
                    co.customer_id,
                    COUNT(DISTINCT ro.return_id) AS total_returns
                FROM SYSTEM.CUSTOMER_ORDER co
                JOIN SYSTEM.RETURN_ORDERS ro
                    ON ro.order_id = co.order_id
                GROUP BY co.customer_id
            ),

            billing_stats AS (
                SELECT
                    b.customer_id,
                    SUM(b.amount) AS total_billed
                FROM SYSTEM.BILLING b
                GROUP BY b.customer_id
            )

            SELECT
                c.customer_id,
                c.customer_name,
                c.email,
                c.phone_number,
                c.street_address,
                c.city,
                c.state_name,
                c.zip_code,
                c.customer_type,
                c.created_at,

                NVL(os.total_orders, 0) AS total_orders,
                NVL(rs.total_returns, 0) AS total_returns,
                NVL(bs.total_billed, 0) AS total_billed

            FROM SYSTEM.CUSTOMER c

            LEFT JOIN order_stats os
                ON os.customer_id = c.customer_id

            LEFT JOIN return_stats rs
                ON rs.customer_id = c.customer_id

            LEFT JOIN billing_stats bs
                ON bs.customer_id = c.customer_id

            ORDER BY c.customer_id
        """)
        customer_rows = cursor.fetchall()
        customers = []
        for row in customer_rows:
            created_at = row[9]
            customers.append({
                "customer_id": row[0],
                "customer_name": row[1],
                "email": row[2],
                "phone_number": row[3],
                "street_address": row[4],
                "city": row[5],
                "state_name": row[6],
                "zip_code": row[7],
                "customer_type": row[8],
                "created_at": (
                    created_at.strftime("%b %d, %Y")
                    if created_at else "N/A"),
                "created_at_iso": (
                    created_at.strftime("%Y-%m-%d")
                    if created_at else ""),
                "total_orders": int(row[10] or 0),
                "total_returns": int(row[11] or 0),
                "total_billed": float(row[12] or 0)
            })

        # --------------------------------------------------
        # 2. Calculate customer type counts
        # --------------------------------------------------
        regular_count = sum(
            1 for customer in customers
            if str(customer["customer_type"]).strip().lower()
            == "regular")

        infrequent_count = sum(
            1 for customer in customers
            if str(customer["customer_type"]).strip().lower()
            == "infrequent")

        # --------------------------------------------------
        # 3. Calculate current-month orders and returns
        # --------------------------------------------------
        cursor.execute("""
            SELECT
                (
                    SELECT COUNT(*)
                    FROM SYSTEM.CUSTOMER_ORDER
                    WHERE order_date >= TRUNC(SYSDATE, 'MM')
                      AND order_date < ADD_MONTHS(
                          TRUNC(SYSDATE, 'MM'), 1
                      )
                ) AS monthly_orders,

                (
                    SELECT COUNT(*)
                    FROM SYSTEM.RETURN_ORDERS
                    WHERE return_date >= TRUNC(SYSDATE, 'MM')
                      AND return_date < ADD_MONTHS(
                          TRUNC(SYSDATE, 'MM'), 1
                      )
                ) AS monthly_returns

            FROM DUAL
        """)
        monthly_row = cursor.fetchone()
        monthly_orders = int(monthly_row[0] or 0)
        monthly_returns = int(monthly_row[1] or 0)

        # --------------------------------------------------
        # 4. Calculate billing by customer type
        # --------------------------------------------------
        regular_billing = sum(
            customer["total_billed"]
            for customer in customers
            if str(customer["customer_type"]).strip().lower()
            == "regular")

        infrequent_billing = sum(
            customer["total_billed"]
            for customer in customers
            if str(customer["customer_type"]).strip().lower()
            == "infrequent")

        # --------------------------------------------------
        # 5. Render customers report
        # --------------------------------------------------
        return render_template(
            "employee/customers_report.html",
            employee_name=current_user.name,
            customers=customers,
            customer_type_counts={
                "regular": regular_count,
                "infrequent": infrequent_count},
            monthly_activity={
                "orders": monthly_orders,
                "returns": monthly_returns},
            billing_by_type={
                "regular": regular_billing,
                "infrequent": infrequent_billing})

    except Exception:
        app.logger.exception(
            "Unable to load customers report"
        )
        flash(
            "Unable to load the customers report.",
            "error"
        )
        return redirect(url_for("employee_billing"))

    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()

# --------------------------------------------------
# EMPLOYEE BILLING
# --------------------------------------------------
@app.route("/employee/billing")
@role_required("employee")
def employee_billing():
    connection = None
    cursor = None
    yearly_billing = []
    billing_by_type = {
        "regular": 0,
        "infrequent": 0
    }
    cost_comparison = {
        "billing": 0,
        "returns": 0
    }
    billing_records = []

    try:
        connection = get_db_connection("employee")
        cursor = connection.cursor()

        # =================================
        # 1. YEARLY BILLING
        # =================================
        cursor.execute("""
            SELECT
                EXTRACT(YEAR FROM BILLING_DATE) AS BILLING_YEAR,
                NVL(SUM(AMOUNT), 0) AS TOTAL_BILLING
            FROM SYSTEM.BILLING
            WHERE BILLING_DATE IS NOT NULL
            GROUP BY EXTRACT(YEAR FROM BILLING_DATE)
            ORDER BY BILLING_YEAR
        """)

        yearly_billing = [
            {
                "year": int(row[0]),
                "amount": float(row[1] or 0)
            }
            for row in cursor.fetchall()
        ]

        # =================================
        # 2. BILLING BY CUSTOMER TYPE
        # =================================
        cursor.execute("""
            SELECT
                LOWER(CUSTOMER_TYPE) AS CUSTOMER_TYPE,
                NVL(SUM(B.AMOUNT), 0) AS TOTAL_BILLING
            FROM SYSTEM.CUSTOMER C
            LEFT JOIN SYSTEM.BILLING B
                ON C.CUSTOMER_ID = B.CUSTOMER_ID
            GROUP BY LOWER(CUSTOMER_TYPE)
        """)

        for row in cursor.fetchall():
            customer_type = (row[0] or "").lower()
            amount = float(row[1] or 0)
            if customer_type == "regular":
                billing_by_type["regular"] = amount
            elif customer_type == "infrequent":
                billing_by_type["infrequent"] = amount

        # =================================
        # 3. BILLING VS. RETURN COSTS
        # =================================
        cursor.execute("""
            SELECT
                (
                    SELECT NVL(SUM(AMOUNT), 0)
                    FROM SYSTEM.BILLING
                ) AS TOTAL_BILLING,

                (
                    SELECT NVL(SUM(REFUND_AMOUNT), 0)
                    FROM SYSTEM.RETURN_ORDERS
                ) AS TOTAL_RETURNS

            FROM DUAL
        """)

        row = cursor.fetchone()
        cost_comparison = {
            "billing": float(row[0] or 0),
            "returns": float(row[1] or 0)
        }

        # =================================
        # 4. BILLING INFORMATION TABLE
        # =================================
        cursor.execute("""
            WITH return_stats AS (
                SELECT
                    ORDER_ID,
                    MAX(RETURN_DATE) AS RETURN_DATE,
                    SUM(NVL(REFUND_AMOUNT, 0)) AS TOTAL_REFUND,
                    LISTAGG(RETURN_STATUS, ', ')
                        WITHIN GROUP (ORDER BY RETURN_DATE)
                        AS RETURN_STATUS
                FROM SYSTEM.RETURN_ORDERS
                GROUP BY ORDER_ID
            )

            SELECT
                B.BILLING_ID,
                B.BILLING_DATE,
                B.BILLING_TYPE,
                B.PREPAID,
                B.CARD_LAST4,
                B.AMOUNT,
                B.PAYMENT_STATUS,

                C.CUSTOMER_ID,
                C.CUSTOMER_NAME,
                C.CUSTOMER_TYPE,

                CO.ORDER_ID,
                CO.ORDER_DATE,
                CO.DELIVERY_DATE,

                RS.RETURN_DATE,
                NVL(RS.TOTAL_REFUND, 0) AS REFUND_AMOUNT,
                NVL(RS.RETURN_STATUS, 'N/A') AS RETURN_STATUS

            FROM SYSTEM.BILLING B

            LEFT JOIN SYSTEM.CUSTOMER C
                ON B.CUSTOMER_ID = C.CUSTOMER_ID

            LEFT JOIN SYSTEM.CUSTOMER_ORDER CO
                ON B.ORDER_ID = CO.ORDER_ID

            LEFT JOIN return_stats RS
                ON CO.ORDER_ID = RS.ORDER_ID

            ORDER BY B.BILLING_DATE DESC, B.BILLING_ID DESC
        """)
        columns = [column[0].lower() for column in cursor.description]
        billing_records = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

    except Exception:
        app.logger.exception("Error loading employee billing report")
        flash("Unable to load the billing report.", "error")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

    return render_template(
        "employee/billing.html",
        employee_name=current_user.name,
        yearly_billing=yearly_billing,
        billing_by_type=billing_by_type,
        cost_comparison=cost_comparison,
        billing_records=billing_records
    )


# ============================================================
# EMPLOYEE INVENTORY
# ============================================================

def get_inventory_data(cursor):
    """
    Retrieve packages currently located inside warehouses.

    V_WAREHOUSE_INVENTORY identifies packages whose latest
    tracking event is ARRIVED.

    V_PACKAGE_STATUS provides package details and locations.
    """

    cursor.execute("""
        SELECT
            wi.warehouse_id,
            wi.warehouse_name,
            w.warehouse_address,
            p.package_id,
            p.package_size,
            p.weight_lbs,
            co.order_id,
            wi.arrived_at,
            NVL(ss.hazardous, 'N') AS hazardous,
            NVL(ss.international, 'N') AS international,
            ps.previous_location,
            ps.next_location,
            wi.tracking_number

        FROM SYSTEM.V_WAREHOUSE_INVENTORY wi

        JOIN SYSTEM.WAREHOUSE w
            ON w.warehouse_id = wi.warehouse_id

        JOIN SYSTEM.PACKAGE_SPECS p
            ON p.package_id = wi.package_id

        LEFT JOIN SYSTEM.CUSTOMER_ORDER co
            ON co.package_id = p.package_id

        LEFT JOIN SYSTEM.SPECIAL_SHIPMENTS ss
            ON ss.package_id = p.package_id

        LEFT JOIN SYSTEM.V_PACKAGE_STATUS ps
            ON ps.package_id = p.package_id

        ORDER BY wi.warehouse_name, p.package_id
    """)

    rows = cursor.fetchall()

    packages = []

    for row in rows:
        packages.append({
            "warehouse_id": row[0],
            "warehouse_name": row[1],
            "warehouse_address": row[2],
            "package_id": row[3],
            "package_size": row[4],
            "weight_lbs": (
                float(row[5]) if row[5] is not None else 0
            ),
            "order_id": row[6],
            "event_time": (
                row[7].strftime("%Y-%m-%d %H:%M")
                if row[7] else "N/A"
            ),
            "hazardous": row[8],
            "international": row[9],
            "previous_destination": row[10] or "N/A",
            "next_destination": row[11] or "N/A",
            "tracking_number": row[12]
        })

    return packages



def get_warehouse_data(cursor):
    """
    Retrieve warehouse capacity and current inventory
    using V_WAREHOUSE_LOAD.
    """

    cursor.execute("""
        SELECT
            warehouse_id,
            warehouse_name,
            capacity,
            packages_held,
            free_space
        FROM SYSTEM.V_WAREHOUSE_LOAD
        ORDER BY warehouse_name
    """)

    rows = cursor.fetchall()

    warehouses = []

    for row in rows:
        warehouses.append({
            "warehouse_id": row[0],
            "warehouse_name": row[1],
            "capacity": (
                int(row[2]) if row[2] is not None else None
            ),
            "packages_held": int(row[3] or 0),
            "free_space": (
                int(row[4]) if row[4] is not None else None
            )
        })

    return warehouses


@app.route("/employee/inventory")
@role_required("employee")
def employee_inventory():

    connection = None
    cursor = None

    try:
        connection = get_db_connection("employee")
        cursor = connection.cursor()

        warehouses = get_warehouse_data(cursor)
        packages = get_inventory_data(cursor)

        return render_template(
            "employee/inventory.html",
            employee_name=current_user.name,
            warehouses=warehouses,
            packages=packages
        )

    except Exception:
        app.logger.exception("Could not load inventory page")
        flash("Unable to load inventory data.", "error")
        return redirect(url_for("employee_customers_report"))

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ============================================================
# UPDATE WAREHOUSE CAPACITY
# ============================================================

@app.route("/employee/inventory/update-capacity", methods=["POST"])
@role_required("employee")
def update_warehouse_capacity():

    connection = None
    cursor = None

    try:
        data = request.get_json(silent=True) or {}

        warehouse_id = int(data.get("warehouse_id"))
        new_capacity = int(data.get("capacity"))

        if warehouse_id < 1 or new_capacity < 1:
            return jsonify({
                "success": False,
                "message": "Enter a valid warehouse and capacity."
            }), 400

        connection = get_db_connection("employee")
        cursor = connection.cursor()

        # Lock the warehouse row during the capacity update.
        cursor.execute("""
            SELECT capacity
            FROM SYSTEM.WAREHOUSE
            WHERE warehouse_id = :warehouse_id
            FOR UPDATE
        """, {"warehouse_id": warehouse_id})

        warehouse = cursor.fetchone()

        if not warehouse:
            connection.rollback()
            return jsonify({
                "success": False,
                "message": "Warehouse was not found."
            }), 404

        # Get current inventory from the warehouse-load view.
        cursor.execute("""
            SELECT packages_held
            FROM SYSTEM.V_WAREHOUSE_LOAD
            WHERE warehouse_id = :warehouse_id
        """, {"warehouse_id": warehouse_id})

        load = cursor.fetchone()
        packages_held = int(load[0] or 0) if load else 0

        if new_capacity < packages_held:
            connection.rollback()
            return jsonify({
                "success": False,
                "message": (
                    f"Capacity cannot be lower than the "
                    f"{packages_held} packages currently held."
                )
            }), 400

        cursor.execute("""
            UPDATE SYSTEM.WAREHOUSE
            SET capacity = :capacity
            WHERE warehouse_id = :warehouse_id
        """, {
            "capacity": new_capacity,
            "warehouse_id": warehouse_id
        })

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Warehouse capacity updated successfully.",
            "capacity": new_capacity,
            "packages_held": packages_held,
            "free_space": new_capacity - packages_held
        })

    except (TypeError, ValueError):
        if connection:
            connection.rollback()

        return jsonify({
            "success": False,
            "message": "Enter a valid warehouse and capacity."
        }), 400

    except Exception:
        if connection:
            connection.rollback()

        app.logger.exception("Warehouse capacity update failed")

        return jsonify({
            "success": False,
            "message": "Could not update warehouse capacity."
        }), 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ============================================================
# REROUTE PACKAGE TO ANOTHER WAREHOUSE
# ============================================================

@app.route("/employee/inventory/reroute", methods=["POST"])
@role_required("employee")
def reroute_package():

    connection = None
    cursor = None

    try:
        data = request.get_json(silent=True) or {}

        package_id = int(data.get("package_id"))
        destination_id = int(data.get("destination_id"))

        if package_id < 1 or destination_id < 1:
            return jsonify({
                "success": False,
                "message": "Enter a valid package and destination."
            }), 400

        connection = get_db_connection("employee")
        cursor = connection.cursor()

        # Lock the package to prevent simultaneous rerouting.
        cursor.execute("""
            SELECT package_id
            FROM SYSTEM.PACKAGE_SPECS
            WHERE package_id = :package_id
            FOR UPDATE
        """, {"package_id": package_id})

        package = cursor.fetchone()

        if not package:
            connection.rollback()
            return jsonify({
                "success": False,
                "message": "Package was not found."
            }), 404

        # Retrieve the package's latest tracking event.
        # V_LATEST_EVENT also provides the required transport_id.
        cursor.execute("""
            SELECT
                event_type,
                warehouse_id,
                current_location,
                transport_id
            FROM SYSTEM.V_LATEST_EVENT
            WHERE package_id = :package_id
        """, {"package_id": package_id})

        latest_event = cursor.fetchone()

        if (
            not latest_event
            or latest_event[0] != "ARRIVED"
            or latest_event[1] is None
        ):
            connection.rollback()
            return jsonify({
                "success": False,
                "message": (
                    "This package is not currently recorded "
                    "as being inside a warehouse."
                )
            }), 400

        source_id = latest_event[1]
        source_name = latest_event[2]
        transport_id = latest_event[3]

        if transport_id is None:
            connection.rollback()
            return jsonify({
                "success": False,
                "message": (
                    "The package does not have a valid transportation "
                    "record. It cannot be rerouted."
                )
            }), 400

        if source_id == destination_id:
            connection.rollback()
            return jsonify({
                "success": False,
                "message": "Choose a different destination warehouse."
            }), 400

        # Lock destination warehouse while checking its capacity.
        cursor.execute("""
            SELECT
                warehouse_name,
                warehouse_address,
                capacity
            FROM SYSTEM.WAREHOUSE
            WHERE warehouse_id = :destination_id
            FOR UPDATE
        """, {"destination_id": destination_id})

        destination = cursor.fetchone()

        if not destination:
            connection.rollback()
            return jsonify({
                "success": False,
                "message": "Destination warehouse was not found."
            }), 404

        destination_name = destination[0]
        destination_capacity = destination[2]

        # Check current destination inventory using the view.
        cursor.execute("""
            SELECT
                packages_held,
                free_space
            FROM SYSTEM.V_WAREHOUSE_LOAD
            WHERE warehouse_id = :destination_id
        """, {"destination_id": destination_id})

        destination_load = cursor.fetchone()

        destination_packages = (
            int(destination_load[0] or 0)
            if destination_load else 0
        )

        free_space = (
            destination_load[1]
            if destination_load else None
        )

        # NULL capacity means unlimited capacity in this DDL.
        if (
            destination_capacity is not None
            and free_space is not None
            and free_space < 1
        ):
            connection.rollback()
            return jsonify({
                "success": False,
                "message": (
                    f"{destination_name} is at full capacity."
                )
            }), 400

        # Use the authenticated employee's numeric database ID.
        employee_id = get_database_user_id()

        # Record departure from the source warehouse.
        cursor.execute("""
            INSERT INTO SYSTEM.TRACKING (
                tracking_id,
                package_id,
                transport_id,
                event_type,
                event_time,
                current_location,
                next_location,
                warehouse_id,
                employee_id
            )
            VALUES (
                SYSTEM.TRACKING_SEQ.NEXTVAL,
                :package_id,
                :transport_id,
                'DEPARTED',
                SYSTIMESTAMP,
                :source_name,
                :destination_name,
                :source_id,
                :employee_id
            )
        """, {
            "package_id": package_id,
            "transport_id": transport_id,
            "source_name": source_name,
            "destination_name": destination_name,
            "source_id": source_id,
            "employee_id": employee_id
        })

        # Record arrival at the destination.
        # This immediately moves the package into destination inventory.
        cursor.execute("""
            INSERT INTO SYSTEM.TRACKING (
                tracking_id,
                package_id,
                transport_id,
                event_type,
                event_time,
                current_location,
                next_location,
                warehouse_id,
                employee_id
            )
            VALUES (
                SYSTEM.TRACKING_SEQ.NEXTVAL,
                :package_id,
                :transport_id,
                'ARRIVED',
                SYSTIMESTAMP,
                :destination_name,
                NULL,
                :destination_id,
                :employee_id
            )
        """, {
            "package_id": package_id,
            "transport_id": transport_id,
            "destination_name": destination_name,
            "destination_id": destination_id,
            "employee_id": employee_id
        })

        connection.commit()

        return jsonify({
            "success": True,
            "message": (
                f"Package {package_id} was rerouted to "
                f"{destination_name} successfully."
            ),
            "package_id": package_id,
            "source_id": source_id,
            "destination_id": destination_id,
            "destination_name": destination_name,
            "packages_held": destination_packages + 1,
            "free_space": (
                int(free_space) - 1
                if free_space is not None else None
            )
        })

    except (TypeError, ValueError):
        if connection:
            connection.rollback()

        return jsonify({
            "success": False,
            "message": "Enter a valid package and destination."
        }), 400

    except Exception:
        if connection:
            connection.rollback()

        app.logger.exception("Package rerouting failed")

        return jsonify({
            "success": False,
            "message": "Could not reroute package."
        }), 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------
@app.route("/logout")
@login_required
def logout():
    logout_user()
    return render_template("partials/logout.html")

# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
