# DAX Measures — Retail Supply Chain Dashboard (unexecuted design)

Use docs/metric_contract.md as the authority. Create Dim_Date[MonthStart] = DATE(YEAR(Dim_Date[Date]), MONTH(Dim_Date[Date]),1). For shipment and return cohort measures, use TREATAS from eligible completed order IDs and line IDs respectively; the existing relationship alone does not guarantee equivalent filters. Do not present these examples as tested Power BI execution.

All measures for `powerbi/RetailSupplyChain.pbix`. Create an empty table named
**`_Measures`** (Home → Enter Data → blank table) and add every measure there so
they're organized in one place.

**Conventions**
- Revenue is recognized only for `order_status = "Completed"` — baked into the
  base measure so no visual can accidentally include cancelled orders.
- `DIVIDE(num, den)` is used for every ratio — it returns blank instead of a
  divide-by-zero error.
- Profit uses `RELATED(Dim_Product[unit_cost])` — relationship-driven, no
  duplicated cost column in the fact.

---

## 1. Base revenue & profit

```DAX
Total Revenue =
CALCULATE (
    SUM ( Fact_OrderItems[net_amount] ),
    Fact_OrderItems[order_status] = "Completed"
)
```
*Net sales for completed orders — the foundation measure.*

```DAX
Gross Revenue =
CALCULATE (
    SUM ( Fact_OrderItems[gross_amount] ),
    Fact_OrderItems[order_status] = "Completed"
)
```
*Sales before discount.*

```DAX
Total Discount = [Gross Revenue] - [Total Revenue]
```
*Rupees given away in discounts.*

```DAX
Total Cost =
CALCULATE (
    SUMX ( Fact_OrderItems, Fact_OrderItems[quantity] * RELATED ( Dim_Product[unit_cost] ) ),
    Fact_OrderItems[order_status] = "Completed"
)
```
*Cost of goods sold — `SUMX` multiplies row-by-row, `RELATED` pulls unit cost
from the product dimension.*

```DAX
Total Profit = [Total Revenue] - [Total Cost]
```

```DAX
Profit Margin % = DIVIDE ( [Total Profit], [Total Revenue] )
```
*Format as %. Profit per rupee of revenue.*

---

## 2. Order & volume KPIs

```DAX
Total Orders =
CALCULATE (
    DISTINCTCOUNT ( Fact_OrderItems[order_id] ),
    Fact_OrderItems[order_status] = "Completed"
)
```
*`DISTINCTCOUNT` because the fact is line-grained — one order has many lines.*

```DAX
Total Quantity =
CALCULATE ( SUM ( Fact_OrderItems[quantity] ), Fact_OrderItems[order_status] = "Completed" )
```

```DAX
Avg Order Value = DIVIDE ( [Total Revenue], [Total Orders] )
```
*Revenue per order (AOV) — a core retail KPI.*

```DAX
Avg Basket Size = DIVIDE ( [Total Quantity], [Total Orders] )
```
*Average units per order.*

---

## 3. Time intelligence (needs Dim_Date marked as Date Table)

```DAX
Revenue LY =
CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( Dim_Date[Date] ) )
```
*Same period, previous year.*

```DAX
Revenue YoY % = DIVIDE ( [Total Revenue] - [Revenue LY], [Revenue LY] )
```
*Year-over-year growth.*

```DAX
Revenue PM =
CALCULATE ( [Total Revenue], DATEADD ( Dim_Date[Date], -1, MONTH ) )
```
*Previous month.*

```DAX
Revenue MoM % = DIVIDE ( [Total Revenue] - [Revenue PM], [Revenue PM] )
```

```DAX
Revenue YTD = TOTALYTD ( [Total Revenue], Dim_Date[Date] )
```
*Cumulative revenue within the calendar year.*

```DAX
Revenue 3M Moving Avg =
VAR LastMonth = EOMONTH(MAX(Dim_Date[Date]), 0)
VAR FirstDay = EOMONTH(LastMonth, -3) + 1
VAR Months =
    CALCULATETABLE(VALUES(Dim_Date[MonthStart]),
        REMOVEFILTERS(Dim_Date), DATESBETWEEN(Dim_Date[Date], FirstDay, LastMonth))
RETURN IF(COUNTROWS(Months) = 3 && LastMonth <= DATE(2025,6,30),
    AVERAGEX(Months,
        VAR M = Dim_Date[MonthStart]
        RETURN COALESCE(CALCULATE([Total Revenue], REMOVEFILTERS(Dim_Date),
                  Dim_Date[MonthStart] = M),0)))
```
*Smooths monthly noise over a trailing 3-month window.*

---

## 4. Inventory

```DAX
Units On Hand = SUM ( Fact_Inventory[stock_on_hand] )
```

```DAX
Stock Value =
SUMX ( Fact_Inventory, Fact_Inventory[stock_on_hand] * RELATED ( Dim_Product[unit_cost] ) )
```
*Value of inventory at cost.*

```DAX
SKUs Below Reorder =
COUNTROWS ( FILTER ( Fact_Inventory, Fact_Inventory[stock_on_hand] <= Fact_Inventory[reorder_level] ) )
```
*Count of product-warehouse rows needing replenishment.*

```DAX
Stockout Risk Count =
COUNTROWS ( FILTER ( Fact_Inventory, Fact_Inventory[stock_on_hand] < Fact_Inventory[safety_stock] ) )
```

```DAX
Stock-to-Sales Ratio = DIVIDE ( [Units On Hand], [Total Quantity] )
```

**ABC classification:** implement as a dynamic measure, not a static column.
```DAX
ABC Class =
VAR CurrentId = SELECTEDVALUE(Dim_Product[product_id])
VAR CurrentRev = [Total Revenue]
VAR Candidates = FILTER(ALLSELECTED(Dim_Product[product_id]), CALCULATE([Total Revenue]) > 0)
VAR TotalRev = SUMX(Candidates, CALCULATE([Total Revenue]))
VAR PreviousRev = SUMX(FILTER(Candidates,
    CALCULATE([Total Revenue]) > CurrentRev ||
    (CALCULATE([Total Revenue]) = CurrentRev && Dim_Product[product_id] < CurrentId)),
    CALCULATE([Total Revenue]))
VAR Pct = DIVIDE(PreviousRev, TotalRev)
RETURN IF(NOT ISBLANK(CurrentId) && CurrentRev > 0,
    SWITCH(TRUE(), Pct < 0.7, "A", Pct < 0.9, "B", "C"))
```
This specification uses preceding cumulative revenue and product-ID tie breaks. Validate under all report filters in Desktop before claiming parity.

---

## 5. Warehouse

```DAX
Capacity = SUM ( Dim_Warehouse[capacity_units] )
```

```DAX
Utilization % = DIVIDE ( SUM ( Fact_Inventory[stock_on_hand] ), [Capacity] )
```
*Format as %. Stock stored vs capacity.*

```DAX
Orders Fulfilled = [Total Orders]
```
*By warehouse context via the warehouse relationship.*

---

## 6. Supplier

```DAX
Avg Supplier Rating = AVERAGE ( Dim_Supplier[rating] )
```

```DAX
Avg Lead Time = AVERAGE ( Dim_Supplier[lead_time_days] )
```

```DAX
Products Supplied = DISTINCTCOUNT ( Dim_Product[product_id] )
```

```DAX
Supplier Revenue Share % =
DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], ALL ( Dim_Supplier ) ) )
```
*Each supplier's slice of total revenue — reveals concentration risk.*

---

## 7. Shipping and 8. Returns (cohort-filtered)
Configure single-direction dimensions to completed sales facts. For shipping and return metrics, remove independent event-date relationships from the order-cohort page or use separate role-playing dates. The following explicitly applies the eligible distinct IDs.

```DAX
Delivered Orders =
VAR Eligible = CALCULATETABLE(VALUES(Fact_OrderItems[order_id]), Fact_OrderItems[order_status]="Completed")
RETURN CALCULATE(COUNTROWS(Fact_Shipping), TREATAS(Eligible, Fact_Shipping[order_id]),
    Fact_Shipping[ship_status]="Delivered", NOT ISBLANK(Fact_Shipping[on_time]))

On-time Deliveries =
VAR Eligible = CALCULATETABLE(VALUES(Fact_OrderItems[order_id]), Fact_OrderItems[order_status]="Completed")
RETURN CALCULATE(COUNTROWS(Fact_Shipping), TREATAS(Eligible, Fact_Shipping[order_id]),
    Fact_Shipping[ship_status]="Delivered", Fact_Shipping[on_time]=TRUE())

On-time Delivery % = DIVIDE([On-time Deliveries], [Delivered Orders])

Total Shipping Spend =
VAR Eligible = CALCULATETABLE(VALUES(Fact_OrderItems[order_id]), Fact_OrderItems[order_status]="Completed")
RETURN CALCULATE(SUM(Fact_Shipping[shipping_cost]), TREATAS(Eligible, Fact_Shipping[order_id]),
    Fact_Shipping[ship_status]="Delivered")

Avg Shipping Cost = DIVIDE([Total Shipping Spend], [Delivered Orders])

Avg Delivery Days =
VAR Eligible = CALCULATETABLE(VALUES(Fact_OrderItems[order_id]), Fact_OrderItems[order_status]="Completed")
RETURN CALCULATE(AVERAGE(Fact_Shipping[actual_days]), TREATAS(Eligible, Fact_Shipping[order_id]),
    Fact_Shipping[ship_status]="Delivered")

Total Returns =
VAR Eligible = CALCULATETABLE(VALUES(Fact_OrderItems[order_line_id]), Fact_OrderItems[order_status]="Completed")
RETURN CALCULATE(DISTINCTCOUNT(Fact_Returns[order_line_id]), TREATAS(Eligible, Fact_Returns[order_line_id]))

Refund Value =
VAR Eligible = CALCULATETABLE(VALUES(Fact_OrderItems[order_line_id]), Fact_OrderItems[order_status]="Completed")
RETURN CALCULATE(SUM(Fact_Returns[refund_amount]), TREATAS(Eligible, Fact_Returns[order_line_id]))

Completed Lines = CALCULATE(DISTINCTCOUNT(Fact_OrderItems[order_line_id]), Fact_OrderItems[order_status]="Completed")
Return Rate % = DIVIDE([Total Returns], [Completed Lines])
Refund % of Revenue = DIVIDE([Refund Value], [Total Revenue])
```

These are design candidates, not Desktop execution evidence. Carrier/cohort interaction, scope of ALLSELECTED and month coverage still require native testing.

---
## 9. Customer

```DAX
Total Customers = CALCULATE(DISTINCTCOUNT(Fact_OrderItems[customer_id]), Fact_OrderItems[order_status] = "Completed")
```

```DAX
Active Customers =
CALCULATE ( DISTINCTCOUNT ( Fact_OrderItems[customer_id] ),
            Fact_OrderItems[order_status] = "Completed" )
```

```DAX
New Customers =
CALCULATE (
    DISTINCTCOUNT ( Dim_Customer[customer_id] ),
    FILTER ( Dim_Customer,
             YEAR ( Dim_Customer[signup_date] ) = SELECTEDVALUE ( Dim_Date[Year] ) )
)
```
*Customers who signed up in the selected year.*

```DAX
Repeat Customers =
COUNTROWS (
    FILTER (
        VALUES ( Fact_OrderItems[customer_id] ),
        CALCULATE ( DISTINCTCOUNT ( Fact_OrderItems[order_id] ),
                    Fact_OrderItems[order_status] = "Completed" ) > 1
    )
)
```

```DAX
Repeat Rate % = DIVIDE ( [Repeat Customers], [Active Customers] )
```

```DAX
Customer LTV = DIVIDE ( [Total Revenue], [Active Customers] )
```
*Average lifetime revenue per active customer.*

```DAX
Top 20% Revenue Share =
VAR CustRev = ADDCOLUMNS ( VALUES ( Dim_Customer[customer_id] ), "@rev", [Total Revenue] )
VAR N       = COUNTROWS ( CustRev )
VAR Cut     = ROUNDUP ( N * 0.2, 0 )
VAR TopRev  = SUMX ( TOPN ( Cut, CustRev, [@rev], DESC ), [@rev] )
RETURN DIVIDE ( TopRev, [Total Revenue] )
```
*Pareto (80/20) check — share of revenue from the top 20% of customers.*

---

## 10. Usage notes
- Put base measures (`Total Revenue`, `Total Profit`) first; higher measures
  reference them so a single fix propagates everywhere.
- Set **format strings**: currency (₹) for money, `0.0%` for ratios, whole
  number for counts.
- For KPI cards, pair a value measure with its trend (e.g. `Total Revenue` +
  `Revenue YoY %` as the callout).
- Time-intelligence measures **require** `Dim_Date` to be Marked as Date Table.
