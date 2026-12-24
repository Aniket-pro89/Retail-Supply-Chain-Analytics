> Design only; not built or tested in Power BI Desktop. The authoritative definitions and retrospective cohort/snapshot conventions are in docs/metric_contract.md.

# Power BI Desktop build kit — BharatMart Retail Supply Chain

**Status:** This folder provides an implementation-ready blueprint and an
independently reconciled data contract; it does **not** contain a finished
native `.pbix` or validated Power BI Desktop screenshots. The Streamlit app
is an independently runnable portfolio dashboard.

## 1. Set up Desktop and import the exact files

Open Power BI Desktop on Windows. Use **Home → Get data → Text/CSV** and
**Transform Data**, from `data/processed`:

| Model table | File | Row grain |
|---|---|---|
| Fact_OrderItems | orders_clean.csv | One order line |
| Fact_Shipping | shipping_clean.csv | One shipment / order |
| Fact_Returns | returns_clean.csv | One recorded return |
| Fact_Inventory | inventory_clean.csv | Product × warehouse snapshot |
| Dim_Product | products_clean.csv | Product |
| Dim_Supplier | suppliers_clean.csv | Supplier |
| Dim_Customer | customers_clean.csv | Customer |
| Dim_Warehouse | warehouses_clean.csv | Warehouse |

**Use the cleaned, normalized inputs.** The wide
The retired wide `sales_analytics.csv` could duplicate
dimensions if loaded alongside these eight tables.

In Power Query: ensure IDs are **Text**; order, ship and return dates are **Date**;
currency is **Fixed decimal** if precision permits; quantities **Whole Number**;
`on_time` is nullable **True/False**; remove space errors on IDs only after
verifying no accidental identifier collisions. Inspect and report errors.

## 2. Set the relationships intentionally

Create one-to-many, single-direction relationships:

- Dim_Product.product_id → Fact_OrderItems.product_id,
  Fact_Inventory.product_id, Fact_Returns.product_id.
- Dim_Supplier.supplier_id → Dim_Product.supplier_id.
- Dim_Customer.customer_id → Fact_OrderItems.customer_id.
- Dim_Warehouse.warehouse_id → Fact_OrderItems.warehouse_id and
  Fact_Inventory.warehouse_id.

Create Dim_Date in DAX and mark it as a Date table, then connect Date →
Fact_OrderItems.order_date **active**. Keep the date table joined to shipping
ship_date and returns return_date **inactive** unless those pages expressly
use shipment/return date cohorts via `USERELATIONSHIP`. Never imply the
independent date dimensions automatically apply to the same order cohort.

**Important join grain:** Shipping and returns link to selected completed
orders/lines through order IDs and order-line IDs for cohort measures. With a
single-direction star schema, a date/product slicer on Fact_OrderItems does not
automatically propagate into a distinct Fact_Shipping/Fact_Returns table. A
proper `Dim_Order` (unique order_id and order_date, customer_id,
warehouse_id) is recommended to support order-level shipping cohort
filtering. For a full category-filtered shipping cohort, an order-line bridge
or measure-specific `TREATAS` is necessary. Validate the results with the
Streamlit implementation; do not turn bidirectional filtering on blindly.

## 3. Create and format core DAX measures

Select a measure table called `_Measures` and use these definitions:

```DAX
Completed Revenue =
CALCULATE (
    SUM ( Fact_OrderItems[net_amount] ),
    Fact_OrderItems[order_status] = "Completed"
)

Completed Orders =
CALCULATE (
    DISTINCTCOUNT ( Fact_OrderItems[order_id] ),
    Fact_OrderItems[order_status] = "Completed"
)

Completed Units =
CALCULATE (
    SUM ( Fact_OrderItems[quantity] ),
    Fact_OrderItems[order_status] = "Completed"
)

Gross Merchandise Profit =
CALCULATE (
    SUMX (
        Fact_OrderItems,
        Fact_OrderItems[net_amount] -
          Fact_OrderItems[quantity] * RELATED ( Dim_Product[unit_cost] )
    ),
    Fact_OrderItems[order_status] = "Completed"
)

Gross Margin % =
DIVIDE ( [Gross Merchandise Profit], [Completed Revenue] )

Average Order Value =
DIVIDE ( [Completed Revenue], [Completed Orders] )

Completed Gross Amount =
CALCULATE (
    SUM ( Fact_OrderItems[gross_amount] ),
    Fact_OrderItems[order_status] = "Completed"
)

Discount Value =
[Completed Gross Amount] - [Completed Revenue]

Snapshot Inventory at Cost =
SUMX (
    Fact_Inventory,
    Fact_Inventory[stock_on_hand] *
      RELATED ( Dim_Product[unit_cost] )
)

Snapshot Units = SUM ( Fact_Inventory[stock_on_hand] )

Reorder Combinations =
COUNTROWS (
    FILTER (
        Fact_Inventory,
        Fact_Inventory[stock_on_hand] <= Fact_Inventory[reorder_level]
    )
)

Safety Stock Breaches =
COUNTROWS (
    FILTER (
        Fact_Inventory,
        Fact_Inventory[stock_on_hand] < Fact_Inventory[safety_stock]
    )
)
```

**Don't rename merchandise gross profit as net profit.** The cost basis is
the product-master unit cost, not proven historical unit costs. These measures
exclude freight and refunds, which require separate presentation.

### Correct monthly 3-month mean

The previous `docs/dax_measures.md` used `AVERAGEX(DATESINPERIOD(...))`
over individual dates. That averages daily measure evaluations, not monthly
sales totals. Prefer a prebuilt YearMonth dimension/key or iterate the distinct
month keys in the trailing window, including months with no revenue when
monthly calendar series are intended.

In Streamlit, the reference implementation uses
`full-month series with rolling(3,min_periods=3).mean()` on a full monthly
index. Match the declared behavior on both tools, and verify month boundary handling; the DAX example currently requires three complete months.

### Shipping and returns cohorts

For a report with order-date slicers, compute the distinct selected completed
order IDs (or order_line_ids) and apply the selection using `TREATAS` to the
corresponding independent fact table. This avoids double counting when orders
have multiple lines. Denominators must reflect delivered shipments with a
known on-time flag (exclude unknown values). For a return analysis, link
recorded refunds to completed lines by **original order date**, not the later
return date unless explicitly analyzing refunds by return month.

## 4. Implement the six native report pages

Use `docs/powerbi_design.md` for the six pages:
Executive, Inventory, Warehouse, Supplier, Shipping and Customer.

Use 16:9 canvas, consistent Page Navigator, coordinated KPI cards, restrained
blue/teal/orange palette, titles with metric units, slicer sync, accessible
contrast and clear `Synthetic Data` labeling.

Recommended drill-through: Executive category → Product details, and Shipping
carrier → late shipment details. Distinct order counts must be rechecked after
filter propagation. Do not put inventory snapshots on a historical monthly
trend without actual dated inventory snapshots.

## 5. Reconcile against source and Streamlit

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe dashboard\bi_contract.py
.\.venv\Scripts\python.exe -m unittest discover -s dashboard\tests -v
```

Verify `Completed Revenue`, `Gross Merchandise Profit`,
`Completed Orders`, `Delivered Shipments`, `Refund Value` and
`Snapshot Inventory at Cost` for the full period. Repeat under date,
region and product filters. See `dashboard/reconciliation.py` for
independent checks on CSV amounts. For optional loaded PostgreSQL comparison,
see `dashboard/sql_reconcile.py` (`DATABASE_URL`, read-only account).

## 6. Produce genuine report artifacts

Only after building in Power BI Desktop:
1. Save **`powerbi/RetailSupplyChain.pbix`**.
2. Validate each page with slicers and actual Drill-through.
3. Export genuine Page screenshots to `dashboard_images/`, keeping static
   mockups separately if you want a side-by-side.
4. Capture model view and refresh/reconciliation evidence in a
   `powerbi/validation/` folder.
5. Update README claims to distinguish the native Power BI report from the
   independently running Streamlit app.

A DAX specification and a build kit are **not** evidence of hands-on
Power BI Desktop experience until that native report is actually constructed.
