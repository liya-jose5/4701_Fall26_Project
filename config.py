import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY",
    "development-secret-change-me"
    )

    ORACLE_HOST = os.environ.get("ORACLE_HOST", "localhost")
    ORACLE_PORT = os.environ.get("ORACLE_PORT", "1521")
    ORACLE_SERVICE_NAME = os.environ.get("ORACLE_SERVICE_NAME")

    ORACLE_SCHEMA = os.environ.get("ORACLE_SCHEMA", "admin")
    ORACLE_CUST_USER = os.environ.get("ORACLE_CUST_USER", "web_cust")
    ORACLE_CUST_PASSWORD = os.environ.get("ORACLE_CUST_PASSWORD")
    ORACLE_STAFF_USER = os.environ.get("ORACLE_STAFF_USER", "web_staff")
    ORACLE_STAFF_PASSWORD = os.environ.get("ORACLE_STAFF_PASSWORD")

    ORACLE_CLIENT_LIB = os.environ.get("ORACLE_CLIENT_LIB")
    @classmethod
    def dsn(cls):
        return f"{cls.ORACLE_HOST}:{cls.ORACLE_PORT}/{cls.ORACLE_SERVICE_NAME}"