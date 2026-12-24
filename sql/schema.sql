-- ============================================================================
-- schema.sql  |  Retail Supply Chain Analytics  |  PostgreSQL 14+
-- ----------------------------------------------------------------------------
-- Normalized (3NF) operational schema for "BharatMart Retail Pvt. Ltd."
--
-- Design notes
--   * The raw `orders.csv` is line-item grained (order repeats per product).
--     We normalize it into  orders (header)  +  order_items (lines)  to remove
--     the repeating group  ->  reaches 3rd Normal Form.
--   * Monetary line values are GENERATED columns so they can never drift out
--     of sync with quantity / price / discount.
--   * Every foreign key is indexed; common filter columns are indexed too.
--
-- Load order (respect FK dependencies):
--   suppliers -> products -> warehouses -> employees -> customers
--   -> inventory -> orders -> order_items -> shipping -> returns
-- ============================================================================

-- Idempotent: drop children first, parents last.
DROP TABLE IF EXISTS returns      CASCADE;
DROP TABLE IF EXISTS shipping     CASCADE;
DROP TABLE IF EXISTS order_items  CASCADE;
DROP TABLE IF EXISTS orders       CASCADE;
DROP TABLE IF EXISTS inventory    CASCADE;
DROP TABLE IF EXISTS customers    CASCADE;
DROP TABLE IF EXISTS employees    CASCADE;
DROP TABLE IF EXISTS warehouses   CASCADE;
DROP TABLE IF EXISTS products     CASCADE;
DROP TABLE IF EXISTS suppliers    CASCADE;


-- ----------------------------------------------------------------------------
-- 1. suppliers  (dimension)
-- ----------------------------------------------------------------------------
CREATE TABLE suppliers (
    supplier_id     VARCHAR(10)  PRIMARY KEY,
    supplier_name   VARCHAR(80)  NOT NULL,
    contact_email   VARCHAR(120),
    city            VARCHAR(40)  NOT NULL,
    region          VARCHAR(20)  NOT NULL,
    rating          NUMERIC(2,1) CHECK (rating BETWEEN 0 AND 5),
    lead_time_days  INT          CHECK (lead_time_days >= 0)
);

-- ----------------------------------------------------------------------------
-- 2. products  (dimension)  --  child of suppliers
-- ----------------------------------------------------------------------------
CREATE TABLE products (
    product_id    VARCHAR(10)   PRIMARY KEY,
    product_name  VARCHAR(80)   NOT NULL,
    category      VARCHAR(40)   NOT NULL,
    subcategory   VARCHAR(40),
    supplier_id   VARCHAR(10)   NOT NULL
                    REFERENCES suppliers(supplier_id)
                    ON UPDATE CASCADE ON DELETE RESTRICT,
    unit_cost     NUMERIC(12,2) NOT NULL CHECK (unit_cost  >= 0),
    unit_price    NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0),
    CONSTRAINT chk_price_ge_cost CHECK (unit_price >= unit_cost)
);

-- ----------------------------------------------------------------------------
-- 3. warehouses  (dimension)
-- ----------------------------------------------------------------------------
CREATE TABLE warehouses (
    warehouse_id    VARCHAR(10) PRIMARY KEY,
    warehouse_name  VARCHAR(80) NOT NULL,
    city            VARCHAR(40) NOT NULL,
    region          VARCHAR(20) NOT NULL,
    capacity_units  INT         CHECK (capacity_units > 0)
);

-- ----------------------------------------------------------------------------
-- 4. employees  (dimension)
-- ----------------------------------------------------------------------------
CREATE TABLE employees (
    employee_id    VARCHAR(10) PRIMARY KEY,
    employee_name  VARCHAR(80) NOT NULL,
    role           VARCHAR(40) NOT NULL,
    region         VARCHAR(20) NOT NULL,
    hire_date      DATE        NOT NULL
);

-- ----------------------------------------------------------------------------
-- 5. customers  (dimension)
-- ----------------------------------------------------------------------------
CREATE TABLE customers (
    customer_id    VARCHAR(10) PRIMARY KEY,
    customer_name  VARCHAR(80) NOT NULL,
    segment        VARCHAR(20) NOT NULL
                     CHECK (segment IN ('Consumer','Corporate','Small Business')),
    city           VARCHAR(40) NOT NULL,
    region         VARCHAR(20) NOT NULL,
    signup_date    DATE        NOT NULL
);

-- ----------------------------------------------------------------------------
-- 6. inventory  (fact, snapshot)  --  composite PK (product x warehouse)
-- ----------------------------------------------------------------------------
CREATE TABLE inventory (
    product_id        VARCHAR(10) NOT NULL
                        REFERENCES products(product_id)   ON DELETE CASCADE,
    warehouse_id      VARCHAR(10) NOT NULL
                        REFERENCES warehouses(warehouse_id) ON DELETE CASCADE,
    stock_on_hand     INT NOT NULL CHECK (stock_on_hand   >= 0),
    reorder_level     INT NOT NULL CHECK (reorder_level   >= 0),
    safety_stock      INT NOT NULL CHECK (safety_stock    >= 0),
    last_restock_date DATE,
    PRIMARY KEY (product_id, warehouse_id)
);

-- ----------------------------------------------------------------------------
-- 7. orders  (fact, header level)  --  one row per order
-- ----------------------------------------------------------------------------
CREATE TABLE orders (
    order_id      VARCHAR(15) PRIMARY KEY,
    customer_id   VARCHAR(10) NOT NULL
                    REFERENCES customers(customer_id)   ON DELETE RESTRICT,
    employee_id   VARCHAR(10) NOT NULL
                    REFERENCES employees(employee_id)   ON DELETE RESTRICT,
    warehouse_id  VARCHAR(10) NOT NULL
                    REFERENCES warehouses(warehouse_id) ON DELETE RESTRICT,
    order_date    DATE        NOT NULL,
    order_status  VARCHAR(15) NOT NULL
                    CHECK (order_status IN ('Completed','Cancelled','Pending'))
);

-- ----------------------------------------------------------------------------
-- 8. order_items  (fact, line level)  --  child of orders + products
--     gross_amount / net_amount are GENERATED so they stay consistent.
-- ----------------------------------------------------------------------------
CREATE TABLE order_items (
    order_line_id VARCHAR(15) PRIMARY KEY,
    order_id      VARCHAR(15) NOT NULL
                    REFERENCES orders(order_id)   ON DELETE CASCADE,
    product_id    VARCHAR(10) NOT NULL
                    REFERENCES products(product_id) ON DELETE RESTRICT,
    quantity      INT           NOT NULL CHECK (quantity > 0),
    unit_price    NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0),
    discount      NUMERIC(4,2)  NOT NULL DEFAULT 0
                    CHECK (discount BETWEEN 0 AND 1),
    gross_amount  NUMERIC(14,2) GENERATED ALWAYS AS
                    (quantity * unit_price) STORED,
    net_amount    NUMERIC(14,2) GENERATED ALWAYS AS
                    (quantity * unit_price * (1 - discount)) STORED
);

-- ----------------------------------------------------------------------------
-- 9. shipping  (fact)  --  one row per order (1:1 with orders)
-- ----------------------------------------------------------------------------
CREATE TABLE shipping (
    shipping_id    VARCHAR(15) PRIMARY KEY,
    order_id       VARCHAR(15) NOT NULL UNIQUE
                     REFERENCES orders(order_id) ON DELETE CASCADE,
    carrier        VARCHAR(30) NOT NULL,
    ship_mode      VARCHAR(15) NOT NULL
                     CHECK (ship_mode IN ('Standard','Express','Same-Day')),
    ship_date      DATE,
    delivery_date  DATE,
    promised_days  INT     CHECK (promised_days >= 0),
    actual_days    INT     CHECK (actual_days   >= 0),
    on_time        BOOLEAN,
    shipping_cost  NUMERIC(10,2) CHECK (shipping_cost >= 0),
    ship_status    VARCHAR(15) NOT NULL
                     CHECK (ship_status IN ('Delivered','In Transit','Cancelled')),
    CONSTRAINT chk_delivery_after_ship
        CHECK (delivery_date IS NULL OR ship_date IS NULL OR delivery_date >= ship_date),
    CONSTRAINT chk_shipping_outcome CHECK (
        (ship_status='Delivered' AND ship_date IS NOT NULL AND delivery_date IS NOT NULL
         AND promised_days IS NOT NULL AND actual_days IS NOT NULL AND on_time IS NOT NULL
         AND actual_days=delivery_date-ship_date AND on_time=(actual_days<=promised_days))
        OR (ship_status<>'Delivered' AND delivery_date IS NULL AND actual_days IS NULL AND on_time IS NULL)
    )
);

-- ----------------------------------------------------------------------------
-- 10. returns  (fact)  --  child of order_items
-- ----------------------------------------------------------------------------
CREATE TABLE returns (
    return_id      VARCHAR(15) PRIMARY KEY,
    order_line_id  VARCHAR(15) NOT NULL UNIQUE
                     REFERENCES order_items(order_line_id) ON DELETE CASCADE,
    order_id       VARCHAR(15) NOT NULL
                     REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id     VARCHAR(10) NOT NULL
                     REFERENCES products(product_id) ON DELETE RESTRICT,
    return_date    DATE NOT NULL,
    reason         VARCHAR(30) NOT NULL,
    refund_amount  NUMERIC(14,2) CHECK (refund_amount >= 0)
);

-- ============================================================================
-- INDEXES  --  speed up joins (FKs) and the most common analytical filters
-- ============================================================================
-- Foreign-key columns (Postgres does NOT auto-index FKs)
CREATE INDEX idx_products_supplier   ON products(supplier_id);
CREATE INDEX idx_orders_customer     ON orders(customer_id);
CREATE INDEX idx_orders_employee     ON orders(employee_id);
CREATE INDEX idx_orders_warehouse    ON orders(warehouse_id);
CREATE INDEX idx_items_order         ON order_items(order_id);
CREATE INDEX idx_items_product       ON order_items(product_id);
CREATE INDEX idx_returns_line        ON returns(order_line_id);

-- Common analytical filters
CREATE INDEX idx_orders_date         ON orders(order_date);
CREATE INDEX idx_orders_status       ON orders(order_status);
CREATE INDEX idx_products_category   ON products(category);
CREATE INDEX idx_shipping_ontime     ON shipping(on_time);

-- ============================================================================
-- End of schema.sql
-- ============================================================================
