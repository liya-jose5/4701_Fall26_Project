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
from werkzeug.security import (
    generate_password_hash, check_password_hash
)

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
# USER REGISTRATION
# --------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        password = request.form["password"]

        # check for missing email or password
        if not email or not password:
            flash("Please enter your email and password.")
            return render_template("partials/login.html")

        if len(password) < 8:
            flash("Password must be at least 8 characters.")
            return render_template("partials/register.html")
        password_hash = generate_password_hash(password)

        db = get_db_connection("customer")
        cursor = db.cursor()

        try:
            cursor.execute("""
                INSERT INTO CUSTOMER
                (customer_name, email, phone, password_hash)
                VALUES (:name, :email, :phone, :password_hash)
            """, {
                "name": name,
                "email": email,
                "phone": phone,
                "password_hash": password_hash
            })
            db.commit()
            flash("Registration successful. Please log in.")
            return redirect(url_for("login"))

        except oracledb.IntegrityError:
            db.rollback()
            flash("This email is already registered.")

        finally:
            cursor.close()
            db.close()
    return render_template("partials/register.html")


# --------------------------------------------------
# CUSTOMER / EMPLOYEE LOGIN
# --------------------------------------------------
# home page 
@app.route("/")
def home():
    return redirect(url_for("login"))

# login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "")

        # validate selected account type
        if role not in ("customer", "employee"):
            flash("Please select a valid account type.")
            return render_template("partials/login.html")

        db = None
        cursor = None

        try:
            db = get_db_connection(role)
            cursor = db.cursor()

            # select oracle table
            if role == "customer":
                cursor.execute("""
                    SELECT customer_id,
                           customer_name,
                           password_hash
                    FROM CUSTOMER
                    WHERE LOWER(email) = LOWER(:email)
                """, {"email": email})

            else:
                cursor.execute("""
                    SELECT employee_id,
                           employee_name,
                           password_hash,
                           is_active
                    FROM EMPLOYEE
                    WHERE LOWER(email) = LOWER(:email)
                """, {"email": email})
            user_data = cursor.fetchone()

            # check if account exists
            if user_data is None:
                flash("Invalid email or password.")
                return render_template("partials/login.html")

            # pull account info
            user_id = user_data[0]
            name = user_data[1]
            password_hash = user_data[2]

            # check employee account status
            if role == "employee" and str(user_data[3]).upper() != "Y":
                flash("This employee account is inactive.")
                return render_template("partials/login.html")

            # verify pw
            if not check_password_hash(password_hash, password):
                flash("Invalid email or password.")
                return render_template("partials/login.html")

            # create authenticated user
            user = User(user_id, name, role)
            login_user(user)

            # redirect based on account type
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
# CUSTOMER DASHBOARD
# --------------------------------------------------
@app.route("/customer/dashboard")
@role_required("customer")
def customer_dashboard():
    return render_template(
        "customer/dashboard.html",
        customer_name=current_user.name
    )

@app.route("/customer/shipments")
@role_required("customer")
def customer_shipments():
    return render_template("customer/shipments.html")


# --------------------------------------------------
# EMPLOYEE DASHBOARD
# --------------------------------------------------
@app.route("/employee/dashboard")
@role_required("employee")
def employee_dashboard():
    return render_template(
        "employee/dashboard.html",
        employee_name=current_user.name
    )

@app.route("/employee/customers")
@role_required("employee")
def employee_customers():
    return render_template("employee/customers.html")


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("login"))


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
