SET DEFINE OFF

DECLARE
  PROCEDURE run(p_sql VARCHAR2, p_ignore NUMBER) IS
  BEGIN
    EXECUTE IMMEDIATE p_sql;
  EXCEPTION
    WHEN OTHERS THEN
      IF SQLCODE <> p_ignore THEN RAISE; END IF;   
  END;
BEGIN
  run('CREATE USER admins IDENTIFIED BY "admins" DEFAULT TABLESPACE users QUOTA UNLIMITED ON users', -1920);
  run('CREATE ROLE pdms_customer_role', -1921);
  run('CREATE ROLE pdms_employee_role', -1921);
  run('CREATE USER web_cust  IDENTIFIED BY "customer"  DEFAULT TABLESPACE users', -1920);
  run('CREATE USER web_staff IDENTIFIED BY "employee" DEFAULT TABLESPACE users', -1920);
END;
/

GRANT CREATE SESSION   TO admins;
GRANT CREATE TABLE     TO admins;
GRANT CREATE VIEW      TO admins;
GRANT CREATE SEQUENCE  TO admins;
GRANT CREATE TRIGGER   TO admins;

GRANT CREATE SESSION TO web_cust;
GRANT CREATE SESSION TO web_staff;
GRANT pdms_customer_role TO web_cust;
GRANT pdms_employee_role TO web_staff;