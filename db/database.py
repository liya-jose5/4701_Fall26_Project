import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

# Schema (user) that owns the tables. The existing queries in app.py say SYSTEM.xxx,
# so the new customer pages use the same owner. Change ORACLE_TABLE_OWNER in .env
# if the tables live in another schema.
OWNER = os.getenv("ORACLE_TABLE_OWNER", "SYSTEM")


def _env(*names, default=None):
    """First environment variable that is set. Accepts both the names in .env
    (ORACLE_CUST_USER ...) and the older ones (ORACLE_CUSTOMER_USER ...)."""
    for n in names:
        if os.getenv(n):
            return os.getenv(n)
    return default


def get_db_connection(role):
    credentials = {
        "customer": (
            _env("ORACLE_CUST_USER", "ORACLE_CUSTOMER_USER"),
            _env("ORACLE_CUST_PASSWORD", "ORACLE_CUSTOMER_PASSWORD"),
        ),
        "employee": (
            _env("ORACLE_STAFF_USER", "ORACLE_EMPLOYEE_USER"),
            _env("ORACLE_STAFF_PASSWORD", "ORACLE_EMPLOYEE_PASSWORD"),
        ),
    }

    if role not in credentials:
        raise ValueError("Invalid database role")

    username, password = credentials[role]
    dsn = _env("ORACLE_DSN") or (
        f"{_env('ORACLE_HOST', default='localhost')}:"
        f"{_env('ORACLE_PORT', default='1521')}/"
        f"{_env('ORACLE_SERVICE_NAME', default='FREEPDB1')}"
    )

    return oracledb.connect(user=username, password=password, dsn=dsn)
