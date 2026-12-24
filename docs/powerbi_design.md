> Design only; not built or tested in Power BI Desktop. The authoritative definitions and retrospective cohort/snapshot conventions are in docs/metric_contract.md.

# Power BI Dashboard — Design & Build Specification

This is the blueprint for `powerbi/RetailSupplyChain.pbix`. It defines the
**data model (star schema)**, **Power Query** transformations, and the six
report pages with their **KPIs, visuals, slicers, filters, and DAX measures**.
(All DAX formulas are written out in `docs/dax_measures.md` — Step 10.)

Data source: the cleaned tables in `data/processed/` (one CSV per table) plus a
generated Date dimension.

---

## 1. Data model — Star Schema

We load the **normalized cleaned tables** (not the wide `sales_analytics.csv`)
so the model is a proper star schema — the shape Power BI is optimized for.

```mermaid
erDiagram
    Dim_Date       ||--o{ Fact_OrderItems : order_date
    Dim_Date       ||--o{ Fact_Shipping   : ship_date
    Dim_Date       ||--o{ Fact_Returns    : return_date
    Dim_Customer   ||--o{ Fact_OrderItems : customer_id
    Dim_Product    ||--o{ Fact_OrderItems : product_id
    Dim_Employee   ||--o{ Fact_OrderItems : employee_id
    Dim_Warehouse  ||--o{ Fact_OrderItems : warehouse_id
    Dim_Product    ||--o{ Fact_Inventory  : product_id
    Dim_Warehouse  ||--o{ Fact_Inventory  : warehouse_id
    Dim_Product    ||--o{ Fact_Returns    : product_id
    Dim_Supplier   ||--o{ Dim_Product     : supplier_id
```

### Tables

| Table | Type | Grain | Key columns | Source |
|-------|------|-------|-------------|--------|
| **Fact_OrderItems** | Fact | 1 order line | order_id, product_id, customer_id, employee_id, warehouse_id, order_date | `orders_clean.csv` |
| **Fact_Shipping** | Fact | 1 order | order_id, ship_date | `shipping_clean.csv` |
| **Fact_Inventory** | Fact | product × warehouse | product_id, warehouse_id | `inventory_clean.csv` |
| **Fact_Returns** | Fact | 1 return | order_line_id, product_id, return_date | `returns_clean.csv` |
| **Dim_Date** | Dim | 1 day | Date (PK) | generated (DAX `CALENDAR`) |
| **Dim_Customer** | Dim | 1 customer | customer_id (PK) | `customers_clean.csv` |
| **Dim_Product** | Dim | 1 product | product_id (PK), supplier_id | `products_clean.csv` |
| **Dim_Supplier** | Dim | 1 supplier | supplier_id (PK) | `suppliers_clean.csv` |
| **Dim_Warehouse** | Dim | 1 warehouse | warehouse_id (PK) | `warehouses_clean.csv` |
| **Dim_Employee** | Dim | 1 employee | employee_id (PK) | `employees_clean.csv` |

### Relationships (all one-to-many, single direction Dim → Fact)
- `Dim_Date[Date]` 1—* `Fact_OrderItems[order_date]` (active)
- `Dim_Date[Date]` 1—* `Fact_Shipping[ship_date]`
- `Dim_Date[Date]` 1—* `Fact_Returns[return_date]`
- `Dim_Customer[customer_id]` 1—* `Fact_OrderItems[customer_id]`
- `Dim_Product[product_id]` 1—* `Fact_OrderItems / Fact_Inventory / Fact_Returns`
- `Dim_Warehouse[warehouse_id]` 1—* `Fact_OrderItems / Fact_Inventory`
- `Dim_Employee[employee_id]` 1—* `Fact_OrderItems[employee_id]`
- `Dim_Supplier[supplier_id]` 1—* `Dim_Product[supplier_id]` (snowflake — supplier
  attributes reached from products; acceptable and keeps facts clean)

> **Design rule:** keep filters flowing **one way** (Dim → Fact). Avoid
> bi-directional relationships unless a specific many-to-many needs them —
> they cause ambiguous filter paths and slow, unpredictable measures.

---

## 2. Power Query (Transform) steps

Do lightweight shaping in Power Query; do calculations in DAX measures.

**Global (each query):**
1. **Source** → `Csv.Document` from `data/processed/…`.
2. **Promote headers** and **Change Type** explicitly (dates as Date, IDs as Text,
   amounts as Decimal, quantities as Whole Number). Never rely on auto-detect.
3. **Trim/Clean** text key columns.
4. Rename query to the model name (e.g. `orders_clean` → `Fact_OrderItems`).

**Table-specific:**
- **Fact_OrderItems** — remove the redundant `region`/`gross_amount`/`net_amount`
  if you prefer measure-driven values, *or* keep `net_amount` as a base column
  (we keep `quantity`, `unit_price`, `discount`, `net_amount`).
- **Dim_Product** — keep `unit_cost` here so profit measures use `RELATED`.
- **Dim_Customer / Dim_Employee** — remove free-text columns not used in visuals.
- **Fact_Shipping** — set `on_time` to True/False/(null); `actual_days` as number.
- **Dim_Date** — created in DAX (see below), **not** Power Query.
- Set **`Enable Load = false`** on any staging/helper queries.

**Dim_Date (DAX calculated table):**
```DAX
Dim_Date =
VAR MinD = MIN ( Fact_OrderItems[order_date] )
VAR MaxD = MAX ( Fact_OrderItems[order_date] )
RETURN
ADDCOLUMNS (
    CALENDAR ( DATE ( YEAR(MinD), 1, 1 ), DATE ( YEAR(MaxD), 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & QUARTER ( [Date] ),
    "MonthNo", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "MMM" ),
    "YearMonth", FORMAT ( [Date], "YYYY-MM" ),
    "Weekday", FORMAT ( [Date], "ddd" ),
    "IsFestive", IF ( MONTH([Date]) IN {10,11,12}, "Festive", "Regular" )
)
```
Then **Mark as Date Table** on `Dim_Date[Date]` (enables time-intelligence).

---

## 3. Report pages

Theme: clean corporate palette (deep blue / teal / orange accents), consistent
KPI cards across the top, visuals below, slicer panel on the left. Naming: page
tabs = *Executive · Inventory · Warehouse · Supplier · Shipping · Customer*.

### Page 1 — Executive Dashboard
**Purpose:** one-glance company health for leadership.
- **KPI cards:** Total Revenue · Total Profit · Profit Margin % · Total Orders ·
  Avg Order Value · Revenue YoY %
- **Visuals:**
  - Line: Revenue by Month (with Dim_Date) + 3-month moving average
  - Clustered bar: Revenue vs Profit by Category
  - Map / bar: Revenue by Region
  - Bar: Top 10 Products by Revenue
  - Donut: Revenue by Segment
- **Slicers:** Year, Region, Segment
- **Filters (page):** `order_status = "Completed"`
- **Measures used:** `Total Revenue, Total Profit, Profit Margin %, Total Orders,
  Avg Order Value, Revenue YoY %, Revenue MoM %`

### Page 2 — Inventory Dashboard
**Purpose:** stock health and replenishment priorities.
- **KPI cards:** Total Stock Value · SKUs Below Reorder · Stockout-Risk SKUs ·
  Total Units On Hand
- **Visuals:**
  - Bar: Stock Value by Warehouse
  - Table: Products at/below reorder level (conditional formatting red)
  - Matrix: ABC Class × count & revenue share
  - Scatter: Units On Hand vs Units Sold (stock-to-sales)
- **Slicers:** Warehouse, Category, ABC Class
- **Measures:** `Stock Value, SKUs Below Reorder, Stockout Risk Count,
  Units On Hand, ABC Class`

### Page 3 — Warehouse Dashboard
**Purpose:** capacity utilization and fulfillment load.
- **KPI cards:** Avg Utilization % · Total Capacity · Units Stored · Orders Fulfilled
- **Visuals:**
  - Gauge/Bar: Utilization % by Warehouse (target line 85%)
  - Bar: Orders Fulfilled by Warehouse
  - Map: Warehouses by Region
- **Slicers:** Region, Warehouse
- **Measures:** `Utilization %, Units Stored, Capacity, Orders Fulfilled`

### Page 4 — Supplier Dashboard
**Purpose:** vendor performance and concentration risk.
- **KPI cards:** Active Suppliers · Avg Supplier Rating · Avg Lead Time (days) ·
  Top Supplier Revenue Share %
- **Visuals:**
  - Table (scorecard): Supplier · Rating · Lead Time · Products · Revenue
  - Bar: Revenue by Supplier
  - Scatter: Lead Time vs Rating (bubble = revenue)
- **Slicers:** Region, Supplier
- **Measures:** `Revenue by Supplier, Avg Rating, Avg Lead Time,
  Supplier Revenue Share %`

### Page 5 — Shipping Dashboard
**Purpose:** delivery reliability and logistics cost.
- **KPI cards:** On-time Delivery % · Avg Delivery Days · Avg Shipping Cost ·
  Total Shipping Spend
- **Visuals:**
  - Bar: On-time % by Carrier (target line)
  - Clustered bar: Avg Days & Cost by Ship Mode
  - Line: Shipping Spend by Month
  - Table: Worst delayed orders
- **Slicers:** Carrier, Ship Mode, Year
- **Measures:** `On-time Delivery %, Avg Delivery Days, Avg Shipping Cost,
  Total Shipping Spend`

### Page 6 — Customer Dashboard
**Purpose:** customer value, retention, concentration.
- **KPI cards:** Total Customers · New Customers · Repeat Rate % ·
  Top-20% Revenue Share · Avg Customer Lifetime Value
- **Visuals:**
  - Donut: Revenue by Segment
  - Table: Top 10 Customers (Revenue, Orders, Recency)
  - Bar: Customers by Region
  - Column: Customer count by value quartile (NTILE)
- **Slicers:** Segment, Region
- **Measures:** `Total Customers, New Customers, Repeat Rate %,
  Top 20% Revenue Share, Customer LTV`

---

## 4. Interactivity & UX
- **Slicer sync:** Year/Region synced across pages via *Sync slicers*.
- **Drill-through:** from Executive category bar → product detail page.
- **Tooltips:** custom tooltip page showing mini revenue trend on hover.
- **Bookmarks:** a "Reset filters" bookmark button.
- **Conditional formatting:** red/amber/green on reorder, on-time, utilization.

## 5. Build order (recommended)
1. Get Data → load 9 CSVs → shape in Power Query → rename to model names.
2. Create relationships (star) + `Dim_Date` + Mark as Date Table.
3. Add measures (Step 10) in a dedicated `_Measures` table.
4. Build Executive page, then replicate KPI card style to other pages.
5. Add slicers, sync, drill-through, formatting.
6. Export each page as PNG → `dashboard_images/`.
