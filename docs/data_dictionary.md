> See docs/metric_contract.md for canonical semantics: 30 June 2025 inventory snapshot, retrospective recorded shipment/return outcomes, simulated customer/employee labels, full-line refunds.

# Data Dictionary — Retail Supply Chain Analytics

All monetary values are in **INR (₹)**. Grain and keys noted per table.

---

### `suppliers` — vendor master (dimension)
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| supplier_id | VARCHAR(10) | PK | Unique supplier code (e.g. SUP100) |
| supplier_name | VARCHAR(80) | | Vendor legal name |
| contact_email | VARCHAR(120) | | Procurement contact |
| city | VARCHAR(40) | | Supplier city |
| region | VARCHAR(20) | | Sales region (North/South/East/West/Central) |
| rating | NUMERIC(2,1) | | Vendor quality score 0–5 |
| lead_time_days | INT | | Avg days from PO to delivery |

### `products` — product catalog (dimension)
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| product_id | VARCHAR(10) | PK | SKU code (e.g. PRD1001) |
| product_name | VARCHAR(80) | | Item name |
| category | VARCHAR(40) | | Electronics, Furniture, Grocery, … |
| subcategory | VARCHAR(40) | | Finer grouping |
| supplier_id | VARCHAR(10) | FK → suppliers | Sourcing vendor |
| unit_cost | NUMERIC(12,2) | | Purchase cost per unit |
| unit_price | NUMERIC(12,2) | | Selling price per unit (≥ cost) |

### `warehouses` — fulfillment centers (dimension)
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| warehouse_id | VARCHAR(10) | PK | Warehouse code (e.g. WH10) |
| warehouse_name | VARCHAR(80) | | Facility name |
| city / region | VARCHAR | | Location |
| capacity_units | INT | | Max storage capacity |

### `employees` — staff (dimension)
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| employee_id | VARCHAR(10) | PK | Staff code (e.g. EMP200) |
| employee_name | VARCHAR(80) | | Full name |
| role | VARCHAR(40) | | Sales Executive, Warehouse Manager, … |
| region | VARCHAR(20) | | Assigned region |
| hire_date | DATE | | Joining date |

### `customers` — customer master (dimension)
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| customer_id | VARCHAR(10) | PK | Customer code (e.g. CUST5000) |
| customer_name | VARCHAR(80) | | Full name |
| segment | VARCHAR(20) | | Consumer / Corporate / Small Business |
| city / region | VARCHAR | | Location |
| signup_date | DATE | | Account creation date |

### `inventory` — stock snapshot (fact) · PK = (product_id, warehouse_id)
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| product_id | VARCHAR(10) | PK, FK → products | |
| warehouse_id | VARCHAR(10) | PK, FK → warehouses | |
| stock_on_hand | INT | | Current units in stock |
| reorder_level | INT | | Trigger point to reorder |
| safety_stock | INT | | Buffer stock |
| last_restock_date | DATE | | Last replenishment |

### `orders` — order header (fact) · one row per order
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| order_id | VARCHAR(15) | PK | Order code (e.g. ORD100000) |
| customer_id | VARCHAR(10) | FK → customers | Who ordered |
| employee_id | VARCHAR(10) | FK → employees | Handling rep |
| warehouse_id | VARCHAR(10) | FK → warehouses | Fulfilling site |
| order_date | DATE | | Order placement date |
| order_status | VARCHAR(15) | | Completed / Cancelled / Pending |

### `order_items` — order lines (fact) · one row per product per order
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| order_line_id | VARCHAR(15) | PK | Line code (e.g. OL500001) |
| order_id | VARCHAR(15) | FK → orders | Parent order |
| product_id | VARCHAR(10) | FK → products | Item sold |
| quantity | INT | | Units ordered |
| unit_price | NUMERIC(12,2) | | Price at sale time |
| discount | NUMERIC(4,2) | | Fraction 0–1 (0.10 = 10%) |
| gross_amount | NUMERIC(14,2) | *generated* | quantity × unit_price |
| net_amount | NUMERIC(14,2) | *generated* | gross × (1 − discount) |

### `shipping` — delivery record (fact) · 1:1 with orders
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| shipping_id | VARCHAR(15) | PK | Shipment code |
| order_id | VARCHAR(15) | FK → orders (UNIQUE) | Shipped order |
| carrier | VARCHAR(30) | | BlueDart, Delhivery, … |
| ship_mode | VARCHAR(15) | | Standard / Express / Same-Day |
| ship_date / delivery_date | DATE | | Dispatch / delivery |
| promised_days / actual_days | INT | | SLA vs actual |
| on_time | BOOLEAN | | actual ≤ promised |
| shipping_cost | NUMERIC(10,2) | | Freight cost |
| ship_status | VARCHAR(15) | | Delivered / In Transit / Cancelled |

### `returns` — returned items (fact)
| Column | Type | Key | Description |
|--------|------|-----|-------------|
| return_id | VARCHAR(15) | PK | Return code |
| order_line_id | VARCHAR(15) | FK → order_items | Returned line |
| order_id | VARCHAR(15) | FK → orders | Parent order |
| product_id | VARCHAR(10) | FK → products | Returned item |
| return_date | DATE | | Return date |
| reason | VARCHAR(30) | | Damaged, Wrong Item, … |
| refund_amount | NUMERIC(14,2) | | Amount refunded |
