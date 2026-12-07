import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

def get_db_connection(role):
    credentials = {
        "customer": (
            os.getenv("ORACLE_CUSTOMER_USER"),
            os.getenv("ORACLE_CUSTOMER_PASSWORD")
        ),
        "employee": (
            os.getenv("ORACLE_EMPLOYEE_USER"),
            os.getenv("ORACLE_EMPLOYEE_PASSWORD")
        )
    }

    if role not in credentials:
        raise ValueError("Invalid database role")

    username, password = credentials[role]

    return oracledb.connect(
        user=username,
        password=password,
        dsn=os.getenv("ORACLE_DSN")
    )