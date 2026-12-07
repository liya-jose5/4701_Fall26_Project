from flask_login import UserMixin
from db.database import get_db_connection
import logging


# --------------------------------------------------
# USER MODEL
# --------------------------------------------------
class User(UserMixin):
    def __init__(self, user_id, name, role):
        self.id = f"{role}:{user_id}"
        self.name = name
        self.role = role


# --------------------------------------------------
# LOAD AUTHENTICATED USER
# --------------------------------------------------
def load_user(user_id):
    db = None
    cursor = None

    # Extract role and database ID
    try:
        role, database_id = user_id.split(":", 1)
        if role not in ("customer", "employee"):
            return None
        database_id = int(database_id)

    except (ValueError, AttributeError):
        return None
    try:
        # Connect using the appropriate database account
        db = get_db_connection(role)
        cursor = db.cursor()

        # ------------------------------------------
        # LOAD CUSTOMER
        # ------------------------------------------
        if role == "customer":
            cursor.execute("""
                SELECT customer_id,
                       customer_name
                FROM SYSTEM.CUSTOMER
                WHERE customer_id = :user_id
            """, {"user_id": database_id})
            user_data = cursor.fetchone()

            if user_data:
                return User(
                    user_id=user_data[0],
                    name=user_data[1],
                    role="customer"
                )

        # ------------------------------------------
        # LOAD EMPLOYEE
        # ------------------------------------------
        elif role == "employee":
            cursor.execute("""
                SELECT employee_id,
                       employee_name,
                       is_active
                FROM SYSTEM.EMPLOYEE
                WHERE employee_id = :user_id
            """, {"user_id": database_id})
            user_data = cursor.fetchone()

            # Only load active employee accounts
            if user_data and str(user_data[2]).upper() == "Y":
                return User(
                    user_id=user_data[0],
                    name=user_data[1],
                    role="employee"
                )
        return None
    except Exception:
        logging.exception("Unable to load authenticated user")
        return None

    finally:
        if cursor is not None:
            cursor.close()
        if db is not None:
            db.close()
