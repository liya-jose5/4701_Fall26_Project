from functools import wraps
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash
)
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)
from werkzeug.security import check_password_hash
from config import Config
from db.database import get_db_connection
from models import User, load_user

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


# --------------------------------------------------
# CUSTOMER TRACKING
# --------------------------------------------------
@app.route("/customer/tracking")
@role_required("customer")
def customer_tracking():
    return render_template(
        "customer/tracking.html",
        customer_name=current_user.name
    )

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

# --------------------------------------------------
# EMPLOYEE INVENTORY
# --------------------------------------------------
@app.route("/employee/inventory")
@role_required("employee")
def employee_inventory():
    return render_template(
        "employee/inventory.html",
        employee_name=current_user.name
    )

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
