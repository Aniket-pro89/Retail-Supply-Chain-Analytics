-- ============================================================================
-- insert_data.sql  |  Retail Supply Chain Analytics  |  PostgreSQL 14+
-- ----------------------------------------------------------------------------
-- Loads the 9 raw CSVs (data/raw/) into the normalized schema.
--
-- HOW TO RUN  (from the PROJECT ROOT so the relative CSV paths resolve):
--     psql -U postgres -d retail_supply_chain -f sql/schema.sql
--     psql -U postgres -d retail_supply_chain -f sql/insert_data.sql
--
-- `\copy` is a psql client command (not server-side COPY), so it reads files
-- from YOUR machine and needs no superuser file permissions.
--
-- Dimensions load directly. `orders.csv` is line-item grained, so it lands in
-- a STAGING table and is split into  orders (header) + order_items (lines).
-- ============================================================================

\set ON_ERROR_STOP on
BEGIN;
\echo '>> Loading dimension tables...'

-- Column lists are explicit because some CSV column orders differ from the
-- table definition (e.g. suppliers.csv has `region` last).
\copy suppliers  (supplier_id, supplier_name, contact_email, city, rating, lead_time_days, region) FROM 'data/raw/suppliers.csv'  WITH (FORMAT csv, HEADER true)
\copy products   (product_id, product_name, category, subcategory, supplier_id, unit_cost, unit_price) FROM 'data/raw/products.csv' WITH (FORMAT csv, HEADER true)
\copy warehouses (warehouse_id, warehouse_name, city, region, capacity_units) FROM 'data/raw/warehouses.csv' WITH (FORMAT csv, HEADER true)
\copy employees  (employee_id, employee_name, role, region, hire_date) FROM 'data/raw/employees.csv' WITH (FORMAT csv, HEADER true)
\copy customers  (customer_id, customer_name, segment, city, region, signup_date) FROM 'data/raw/customers.csv' WITH (FORMAT csv, HEADER true)
\copy inventory  (product_id, warehouse_id, stock_on_hand, reorder_level, safety_stock, last_restock_date) FROM 'data/raw/inventory.csv' WITH (FORMAT csv, HEADER true)

\echo '>> Loading orders via staging (split header vs. line items)...'

-- Staging table mirrors the raw line-item CSV exactly.
DROP TABLE IF EXISTS staging_orders;
CREATE TEMP TABLE staging_orders (
    order_line_id VARCHAR(15),
    order_id      VARCHAR(15),
    customer_id   VARCHAR(10),
    employee_id   VARCHAR(10),
    product_id    VARCHAR(10),
    warehouse_id  VARCHAR(10),
    order_date    DATE,
    quantity      INT,
    unit_price    NUMERIC(12,2),
    discount      NUMERIC(4,2),
    region        VARCHAR(20),
    order_status  VARCHAR(15),
    gross_amount  NUMERIC(14,2),
    net_amount    NUMERIC(14,2)
);

\copy staging_orders FROM 'data/raw/orders.csv' WITH (FORMAT csv, HEADER true)

-- Header: ONE row per order. DISTINCT collapses the repeated line rows.
-- (region / gross / net are intentionally dropped -> 3NF.)
INSERT INTO orders (order_id, customer_id, employee_id, warehouse_id, order_date, order_status)
SELECT DISTINCT order_id, customer_id, employee_id, warehouse_id, order_date, order_status
FROM staging_orders;

-- Lines: one row per product per order. gross/net are GENERATED, so omitted.
INSERT INTO order_items (order_line_id, order_id, product_id, quantity, unit_price, discount)
SELECT order_line_id, order_id, product_id, quantity, unit_price, discount
FROM staging_orders;

\echo '>> Loading shipping and returns...'

\copy shipping (shipping_id, order_id, carrier, ship_mode, ship_date, delivery_date, promised_days, actual_days, on_time, shipping_cost, ship_status) FROM 'data/raw/shipping.csv' WITH (FORMAT csv, HEADER true)
\copy returns  (return_id, order_line_id, order_id, product_id, return_date, reason, refund_amount) FROM 'data/raw/returns.csv' WITH (FORMAT csv, HEADER true)

-- Reject cross-table business-rule violations before committing this sample load.
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM orders o JOIN customers c USING(customer_id)
      JOIN employees e USING(employee_id) WHERE o.order_date<c.signup_date OR o.order_date<e.hire_date)
  THEN RAISE EXCEPTION 'Order chronology invalid'; END IF;
  IF EXISTS (SELECT 1 FROM shipping s JOIN orders o USING(order_id)
      WHERE s.ship_date<o.order_date OR s.ship_status <> CASE o.order_status WHEN 'Completed' THEN 'Delivered' WHEN 'Pending' THEN 'In Transit' ELSE 'Cancelled' END)
  THEN RAISE EXCEPTION 'Shipment chronology/status invalid'; END IF;
  IF EXISTS (SELECT 1 FROM orders o LEFT JOIN shipping s USING(order_id) WHERE s.order_id IS NULL)
  THEN RAISE EXCEPTION 'Missing shipment record'; END IF;
  IF EXISTS (SELECT 1 FROM returns r JOIN order_items oi USING(order_line_id)
      JOIN orders o ON o.order_id=oi.order_id LEFT JOIN shipping s ON s.order_id=o.order_id
      WHERE r.order_id<>oi.order_id OR r.product_id<>oi.product_id OR o.order_status<>'Completed'
      OR s.delivery_date IS NULL OR r.return_date<=s.delivery_date OR r.refund_amount IS DISTINCT FROM oi.net_amount
      OR (r.reason='Late Delivery' AND s.on_time IS DISTINCT FROM false))
  THEN RAISE EXCEPTION 'Return integrity failure'; END IF;
  IF EXISTS (SELECT 1 FROM staging_orders s JOIN order_items i USING(order_line_id)
      WHERE s.gross_amount IS DISTINCT FROM i.gross_amount OR s.net_amount IS DISTINCT FROM i.net_amount)
  THEN RAISE EXCEPTION 'Source money does not reconcile'; END IF;
END $$;
COMMIT;

-- Reclaim planner statistics after a bulk load.
ANALYZE;

\echo '>> Load complete.'

-- ============================================================================
-- VERIFICATION  --  row counts + integrity + a business sanity check
-- ============================================================================
\echo ''
\echo '=== Row counts per table ==='
SELECT 'suppliers'   AS table_name, COUNT(*) FROM suppliers
UNION ALL SELECT 'products',    COUNT(*) FROM products
UNION ALL SELECT 'warehouses',  COUNT(*) FROM warehouses
UNION ALL SELECT 'employees',   COUNT(*) FROM employees
UNION ALL SELECT 'customers',   COUNT(*) FROM customers
UNION ALL SELECT 'inventory',   COUNT(*) FROM inventory
UNION ALL SELECT 'orders',      COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'shipping',    COUNT(*) FROM shipping
UNION ALL SELECT 'returns',     COUNT(*) FROM returns
ORDER BY table_name;

\echo ''
\echo '=== Orphan-key check (all should be 0) ==='
SELECT
  (SELECT COUNT(*) FROM order_items oi LEFT JOIN orders o USING(order_id) WHERE o.order_id IS NULL)  AS items_without_order,
  (SELECT COUNT(*) FROM orders o LEFT JOIN customers c USING(customer_id) WHERE c.customer_id IS NULL) AS orders_without_customer,
  (SELECT COUNT(*) FROM shipping s LEFT JOIN orders o USING(order_id) WHERE o.order_id IS NULL)        AS shipping_without_order;

\echo ''
\echo '=== Generated-column check (net = gross * (1 - discount)) ==='
SELECT order_line_id, quantity, unit_price, discount, gross_amount, net_amount
FROM order_items
ORDER BY order_line_id
LIMIT 3;

\echo ''
\echo '=== Business sanity: net revenue of Completed orders (INR) ==='
SELECT TO_CHAR(SUM(oi.net_amount), 'FM99,99,99,999') AS completed_net_revenue_inr
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed';
-- ============================================================================
