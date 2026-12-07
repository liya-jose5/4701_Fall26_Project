from functools import wraps
import oracledb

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
        role = request.form.get("role", "")

        # Validate selected account type
        if role not in ("customer", "employee"):
            flash("Please select a valid account type.", "error")
            return render_template("partials/login.html")

        if not email or not password:
            flash("Please enter your email and password.", "error")
            return render_template("partials/login.html")
        
        db = None
        cursor = None

        try:
            db = get_db_connection(role)
            cursor = db.cursor()

            # Select Oracle table
            if role == "customer":
                cursor.execute("""
                    SELECT customer_id,
                           customer_name,
                           password_hash
                    FROM SYSTEM.CUSTOMER
                    WHERE LOWER(email) = LOWER(:email)
                """, {"email": email})

            else:
                cursor.execute("""
                    SELECT employee_id,
                           employee_name,
                           password_hash,
                           is_active
                    FROM SYSTEM.EMPLOYEE
                    WHERE LOWER(email) = LOWER(:email)
                """, {"email": email})
            user_data = cursor.fetchone()

            # Check if account exists
            if user_data is None:
                flash("Invalid email or password.")
                return render_template("partials/login.html")

            # Pull account information
            user_id = user_data[0]
            name = user_data[1]
            password_hash = user_data[2]

            # Check employee account status
            if role == "employee" and str(user_data[3]).upper() != "Y":
                flash("This employee account is inactive.")
                return render_template("partials/login.html")

            # Verify password
            if not check_password_hash(password_hash, password):
                flash("Invalid email or password.")
                return render_template("partials/login.html")

            # Create authenticated user
            user = User(user_id, name, role)
            login_user(user)

            # Redirect based on account type
            if role == "customer":
                return redirect(url_for("customer_dashboard"))
            return redirect(url_for("employee_dashboard"))

        except Exception:
            app.logger.exception("Login failed")
            flash("Unable to log in. Please try again.")

        finally:
            if cursor is not None:
                cursor.close()

            if db is not None:
                db.close()
    return render_template("partials/login.html")



# --------------------------------------------------
# CUSTOMER DASHBOARD AND NAVIGATION
# --------------------------------------------------
@app.route("/customer/customer_dashboard")
@role_required("customer")
def customer_dashboard():
    return render_template(
        "customer/customer_dashboard.html",
        customer_name=current_user.name
    )

@app.route("/customer/tracking")
@role_required("customer")
def customer_tracking():
    return render_template(
        "customer/tracking.html",
        customer_name=current_user.name
    )

@app.route("/customer/orders")
@role_required("customer")
def customer_orders():
    return render_template(
        "customer/orders.html",
        customer_name=current_user.name
    )

@app.route("/customer/returns")
@role_required("customer")
def customer_returns():
    return render_template(
        "customer/returns.html",
        customer_name=current_user.name
    )


# --------------------------------------------------
# EMPLOYEE DASHBOARD AND NAVIGATION
# --------------------------------------------------
@app.route("/employee/employee_dashboard")
@role_required("employee")
def employee_dashboard():
    return render_template(
        "employee/employee_dashboard.html",
        employee_name=current_user.name
    )

@app.route("/employee/customers_report")
@role_required("employee")
def employee_customers_report():
    return render_template(
        "employee/customers_report.html",
        employee_name=current_user.name
    )

@app.route("/employee/billing")
@role_required("employee")
def employee_billing():
    return render_template(
        "employee/billing.html",
        employee_name=current_user.name
    )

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
