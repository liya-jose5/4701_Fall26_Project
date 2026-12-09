-- =====================================================================
-- Patch for a database that already has the tables: adds the two report views
-- the app reads and the two grants the app needs. Re-runnable, no data touched.
-- Run as the table owner. (Already included in package_tracking.sql.)
-- =====================================================================

-- Customers Report: one row per customer with activity totals.
CREATE OR REPLACE VIEW v_customer_report AS
WITH order_stats AS (
  SELECT co.customer_id, COUNT(*) AS total_orders
    FROM customer_order co
   GROUP BY co.customer_id
), return_stats AS (
  SELECT co.customer_id, COUNT(DISTINCT ro.return_id) AS total_returns
    FROM customer_order co
    JOIN return_orders ro ON ro.order_id = co.order_id
   GROUP BY co.customer_id
), billing_stats AS (
  SELECT b.customer_id, SUM(b.amount) AS total_billed
    FROM billing b
   GROUP BY b.customer_id
)
SELECT c.customer_id,
       c.customer_name,
       c.email,
       c.phone_number,
       c.street_address,
       c.city,
       c.state_name,
       c.zip_code,
       c.customer_type,
       c.created_at,
       NVL(os.total_orders, 0)  AS total_orders,
       NVL(rs.total_returns, 0) AS total_returns,
       NVL(bs.total_billed, 0)  AS total_billed
  FROM customer c
  LEFT JOIN order_stats   os ON os.customer_id = c.customer_id
  LEFT JOIN return_stats  rs ON rs.customer_id = c.customer_id
  LEFT JOIN billing_stats bs ON bs.customer_id = c.customer_id;

-- Billing Report: one row per bill (billing rows are kept even if the customer was deleted).
CREATE OR REPLACE VIEW v_billing_report AS
WITH return_stats AS (
  SELECT order_id,
         MAX(return_date)                 AS return_date,
         SUM(NVL(refund_amount, 0))       AS total_refund,
         LISTAGG(return_status, ', ') WITHIN GROUP (ORDER BY return_date) AS return_status
    FROM return_orders
   GROUP BY order_id
)
SELECT b.billing_id,
       b.billing_date,
       b.billing_type,
       b.prepaid,
       b.card_last4,
       b.amount,
       b.payment_status,
       c.customer_id,
       c.customer_name,
       c.customer_type,
       co.order_id,
       co.order_date,
       co.delivery_date,
       rs.return_date,
       NVL(rs.total_refund, 0)    AS refund_amount,
       NVL(rs.return_status, 'N/A') AS return_status
  FROM billing b
  LEFT JOIN customer c         ON c.customer_id = b.customer_id
  LEFT JOIN customer_order co  ON co.order_id   = b.order_id
  LEFT JOIN return_stats rs    ON rs.order_id   = co.order_id;

GRANT SELECT ON V_Customer_Report TO pdms_employee_role;
GRANT SELECT ON V_Billing_Report TO pdms_employee_role;
GRANT DELETE ON Customer TO pdms_customer_role;
GRANT UPDATE (capacity) ON Warehouse TO pdms_employee_role;

COMMIT;
