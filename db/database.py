import oracledb
from flask import current_app
import re
from contextlib import contextmanager

import oracledb

from config import Config

_pools = {}
_thick_started = False


class RuleError(Exception):
    """The database refused the change. str(e) is written for the end user."""


def friendly_error(exc):
    """Turn an Oracle error into a user message, or None if it is not one we expect."""
    text = str(exc)
    m = re.search(r"ORA-200\d\d:\s*(.*)", text)          # our triggers: RAISE_APPLICATION_ERROR
    if m:
        return m.group(1).split("\n")[0].strip()
    if "ORA-00001" in text:
        return "That value is already in use (for example the e-mail address)."
    if "ORA-02291" in text:
        return "That refers to a record that does not exist."
    if "ORA-02292" in text:
        return "That record is still in use and cannot be removed."
    return None


def _pool(role):
    global _thick_started
    if Config.ORACLE_CLIENT_LIB and not _thick_started:
        oracledb.init_oracle_client(lib_dir=Config.ORACLE_CLIENT_LIB)
        _thick_started = True
    if role not in _pools:
        user, password = (
            (Config.ORACLE_CUST_USER, Config.ORACLE_CUST_PASSWORD) if role == "customer"
            else (Config.ORACLE_STAFF_USER, Config.ORACLE_STAFF_PASSWORD)
        )
        _pools[role] = oracledb.create_pool(user=user, password=password,
                                            dsn=Config.dsn(), min=1, max=5)
    return _pools[role]


def get_db_connection(role="customer"):
    """
    Get a database connection for either a customer or staff user.
    Remember to close it, or use the connection() context manager.
    """
    db = _pool(role).acquire()

    # Allows SQL statements to reference customer instead of PDMS.customer
    db.current_schema = Config.ORACLE_SCHEMA

    return db


@contextmanager
def connection(role="customer"):
    """
    Context manager that handles database connections,
    commits, rollbacks, and cleanup.
    """
    db = get_db_connection(role)

    try:
        yield db

    except oracledb.DatabaseError as e:
        db.rollback()

        msg = friendly_error(e)

        if msg:
            raise RuleError(msg) from e

        raise

    except Exception:
        db.rollback()
        raise

    finally:
        # Undo any uncommitted changes and return connection to pool
        db.rollback()
        db.close()


def fetch_all(db, sql, **binds):
    """
    Return database rows as dictionaries with lowercase keys.
    Example: row['customer_name']
    """
    cur = db.cursor()

    try:
        cur.execute(sql, binds)

        cols = [d[0].lower() for d in cur.description]

        return [
            dict(zip(cols, row))
            for row in cur.fetchall()
        ]

    finally:
        cur.close()



def fetch_one(db, sql, **binds):
    rows = fetch_all(db, sql, **binds)
    return rows[0] if rows else None


def execute(db, sql, **binds):
    cur = db.cursor()
    try:
        cur.execute(sql, binds)
        return cur.rowcount
    finally:
        cur.close()


def insert_returning(db, table, id_col, **values):
    """INSERT without the id; the BEFORE INSERT trigger numbers the row and
    RETURNING gives the number back."""
    cols = list(values)
    sql = (f"INSERT INTO {table} ({', '.join(cols)}) "
           f"VALUES ({', '.join(':' + c for c in cols)}) RETURNING {id_col} INTO :new_id")
    cur = db.cursor()
    try:
        new_id = cur.var(int)
        cur.execute(sql, {**values, "new_id": new_id})
        return int(new_id.getvalue()[0])
    finally:
        cur.close()