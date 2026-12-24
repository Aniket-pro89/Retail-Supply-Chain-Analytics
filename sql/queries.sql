-- ============================================================================
-- queries.sql  |  Retail Supply Chain Analytics  |  PostgreSQL 14+
-- ----------------------------------------------------------------------------
-- 60+ business / interview-style queries grouped by theme and technique.
-- Run all:            psql -U postgres -d retail_supply_chain -f sql/queries.sql
-- Or copy one query at a time into pgAdmin / psql.
--
-- Convention: revenue = SUM(order_items.net_amount) for order_status='Completed'
--             profit  = net_amount - (quantity * products.unit_cost)
-- ============================================================================


-- ############################################################################
-- SECTION A — REVENUE ANALYSIS
-- ############################################################################

-- Q1. Total net revenue, gross revenue, and discount given (Completed only).
SELECT
    ROUND(SUM(oi.gross_amount), 2)              AS gross_revenue,
    ROUND(SUM(oi.net_amount), 2)                AS net_revenue,
    ROUND(SUM(oi.gross_amount - oi.net_amount), 2) AS total_discount_given
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed';

-- Q2. Total profit and profit margin %.
SELECT
    ROUND(SUM(oi.net_amount), 2)                                   AS revenue,
    ROUND(SUM(oi.net_amount - oi.quantity * p.unit_cost), 2)       AS profit,
    ROUND(100.0 * SUM(oi.net_amount - oi.quantity * p.unit_cost)
              / NULLIF(SUM(oi.net_amount), 0), 2)                  AS profit_margin_pct
FROM order_items oi
JOIN orders o   ON o.order_id  = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.order_status = 'Completed';

-- Q3. Revenue by product category (with share of total via window function).
SELECT
    p.category,
    ROUND(SUM(oi.net_amount), 2) AS revenue,
    ROUND(100.0 * SUM(oi.net_amount) / SUM(SUM(oi.net_amount)) OVER (), 2) AS pct_of_total
FROM order_items oi
JOIN orders o   ON o.order_id  = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;

-- Q4. Average Order Value (AOV): revenue per distinct order.
SELECT ROUND(SUM(oi.net_amount) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed';

-- Q5. Revenue by customer segment.
SELECT c.segment,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(oi.net_amount), 2) AS revenue
FROM order_items oi
JOIN orders o    ON o.order_id    = oi.order_id
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'Completed'
GROUP BY c.segment
ORDER BY revenue DESC;

-- Q6. Top 10 products by revenue.
SELECT p.product_name, p.category,
       ROUND(SUM(oi.net_amount), 2) AS revenue,
       SUM(oi.quantity)             AS units_sold
FROM order_items oi
JOIN orders o   ON o.order_id  = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10;

-- Q7. Bottom 10 products by revenue (candidates to discontinue).
SELECT p.product_name, p.category, ROUND(SUM(oi.net_amount), 2) AS revenue
FROM order_items oi
JOIN orders o   ON o.order_id  = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_name, p.category
ORDER BY revenue ASC
LIMIT 10;

-- Q8. Discount impact: does higher discount actually lift units sold?
SELECT
    CASE WHEN oi.discount = 0 THEN 'No discount'
         WHEN oi.discount <= 0.10 THEN '1-10%'
         WHEN oi.discount <= 0.20 THEN '11-20%'
         ELSE '20%+' END AS discount_band,
    COUNT(*)             AS line_count,
    SUM(oi.quantity)     AS units_sold,
    ROUND(AVG(oi.quantity), 2) AS avg_qty_per_line,
    ROUND(SUM(oi.net_amount), 2) AS revenue
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY discount_band
ORDER BY discount_band;


-- ############################################################################
-- SECTION B — PRODUCT & CATEGORY (subqueries, ranking)
-- ############################################################################

-- Q9. Products priced above the overall average price (scalar subquery).
SELECT product_name, category, unit_price
FROM products
WHERE unit_price > (SELECT AVG(unit_price) FROM products)
ORDER BY unit_price DESC;

-- Q10. Products priced above their OWN category average (correlated subquery).
SELECT p.product_name, p.category, p.unit_price
FROM products p
WHERE p.unit_price > (
    SELECT AVG(p2.unit_price) FROM products p2 WHERE p2.category = p.category
)
ORDER BY p.category, p.unit_price DESC;

-- Q11. Top 3 products by revenue WITHIN each category (window ROW_NUMBER).
WITH prod_rev AS (
    SELECT p.category, p.product_name,
           SUM(oi.net_amount) AS revenue,
           ROW_NUMBER() OVER (PARTITION BY p.category ORDER BY SUM(oi.net_amount) DESC) AS rn
    FROM order_items oi
    JOIN orders o   ON o.order_id  = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.order_status = 'Completed'
    GROUP BY p.category, p.product_name
)
SELECT category, product_name, ROUND(revenue, 2) AS revenue
FROM prod_rev
WHERE rn <= 3
ORDER BY category, revenue DESC;

-- Q12. Highest-margin products (margin % on cost).
SELECT product_name, category,
       ROUND(100.0 * (unit_price - unit_cost) / NULLIF(unit_cost, 0), 2) AS markup_pct
FROM products
ORDER BY markup_pct DESC
LIMIT 10;

-- Q13. Category profitability ranking (RANK window).
SELECT category, revenue, profit,
       RANK() OVER (ORDER BY profit DESC) AS profit_rank
FROM (
    SELECT p.category,
           ROUND(SUM(oi.net_amount), 2) AS revenue,
           ROUND(SUM(oi.net_amount - oi.quantity * p.unit_cost), 2) AS profit
    FROM order_items oi
    JOIN orders o   ON o.order_id  = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.order_status = 'Completed'
    GROUP BY p.category
) t
ORDER BY profit_rank;

-- Q14. Products never ordered (LEFT JOIN anti-pattern / NOT IN).
SELECT p.product_id, p.product_name
FROM products p
LEFT JOIN order_items oi ON oi.product_id = p.product_id
WHERE oi.product_id IS NULL;

-- Q15. Average quantity per line by category.
SELECT p.category, ROUND(AVG(oi.quantity), 2) AS avg_units_per_line
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
GROUP BY p.category
ORDER BY avg_units_per_line DESC;


-- ############################################################################
-- SECTION C — CUSTOMER ANALYSIS
-- ############################################################################

-- Q16. Top 10 customers by lifetime revenue.
SELECT c.customer_id, c.customer_name, c.segment,
       ROUND(SUM(oi.net_amount), 2) AS lifetime_revenue,
       COUNT(DISTINCT o.order_id)   AS orders
FROM order_items oi
JOIN orders o    ON o.order_id    = oi.order_id
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'Completed'
GROUP BY c.customer_id, c.customer_name, c.segment
ORDER BY lifetime_revenue DESC
LIMIT 10;

-- Q17. Customer count and revenue by region.
SELECT c.region,
       COUNT(DISTINCT c.customer_id) AS customers,
       ROUND(SUM(oi.net_amount), 2)  AS revenue
FROM customers c
LEFT JOIN orders o     ON o.customer_id = c.customer_id AND o.order_status = 'Completed'
LEFT JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY c.region
ORDER BY revenue DESC NULLS LAST;

-- Q18. New customers acquired per year (cohort by signup).
SELECT EXTRACT(YEAR FROM signup_date)::INT AS signup_year,
       COUNT(*) AS new_customers
FROM customers
GROUP BY signup_year
ORDER BY signup_year;

-- Q19. RFM building blocks: recency (days since last order), frequency, monetary.
SELECT c.customer_id, c.customer_name,
       (DATE '2025-06-30' - MAX(o.order_date))     AS recency_days,
       COUNT(DISTINCT o.order_id)                  AS frequency,
       ROUND(SUM(oi.net_amount), 2)                AS monetary
FROM customers c
JOIN orders o     ON o.customer_id = c.customer_id AND o.order_status = 'Completed'
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY c.customer_id, c.customer_name
ORDER BY monetary DESC
LIMIT 20;

-- Q20. Customer value tiers using NTILE (quartiles).
WITH cust_rev AS (
    SELECT c.customer_id, c.customer_name, SUM(oi.net_amount) AS revenue
    FROM customers c
    JOIN orders o     ON o.customer_id = c.customer_id AND o.order_status = 'Completed'
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY c.customer_id, c.customer_name
)
SELECT customer_id, customer_name, ROUND(revenue, 2) AS revenue,
       NTILE(4) OVER (ORDER BY revenue DESC) AS value_quartile  -- 1 = top 25%
FROM cust_rev
ORDER BY revenue DESC;

-- Q21. One-time vs repeat customers.
SELECT CASE WHEN order_cnt = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
       COUNT(*) AS customers
FROM (
    SELECT customer_id, COUNT(DISTINCT order_id) AS order_cnt
    FROM orders WHERE order_status = 'Completed'
    GROUP BY customer_id
) t
GROUP BY customer_type;

-- Q22. Share of revenue from the top 20% of customers (Pareto / 80-20 check).
WITH cust_rev AS (
    SELECT o.customer_id, SUM(oi.net_amount) AS rev
    FROM orders o JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id
),
ranked AS (
    SELECT rev, NTILE(5) OVER (ORDER BY rev DESC) AS quintile FROM cust_rev
)
SELECT ROUND(100.0 * SUM(rev) FILTER (WHERE quintile = 1) / SUM(rev), 2) AS pct_rev_from_top20
FROM ranked;


-- ############################################################################
-- SECTION D — REGIONAL & EMPLOYEE PERFORMANCE
-- ############################################################################

-- Q23. Revenue by region with rank.
SELECT c.region,
       ROUND(SUM(oi.net_amount), 2) AS revenue,
       RANK() OVER (ORDER BY SUM(oi.net_amount) DESC) AS region_rank
FROM order_items oi
JOIN orders o    ON o.order_id    = oi.order_id
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'Completed'
GROUP BY c.region;

-- Q24. Top sales employee per region (window + filter).
WITH emp_rev AS (
    SELECT e.region, e.employee_name,
           SUM(oi.net_amount) AS revenue,
           ROW_NUMBER() OVER (PARTITION BY e.region ORDER BY SUM(oi.net_amount) DESC) AS rn
    FROM order_items oi
    JOIN orders o    ON o.order_id    = oi.order_id
    JOIN employees e ON e.employee_id = o.employee_id
    WHERE o.order_status = 'Completed'
    GROUP BY e.region, e.employee_name
)
SELECT region, employee_name, ROUND(revenue, 2) AS revenue
FROM emp_rev WHERE rn = 1
ORDER BY revenue DESC;

-- Q25. Employee leaderboard (top 10 by revenue handled).
SELECT e.employee_name, e.role, e.region,
       COUNT(DISTINCT o.order_id)   AS orders_handled,
       ROUND(SUM(oi.net_amount), 2) AS revenue
FROM order_items oi
JOIN orders o    ON o.order_id    = oi.order_id
JOIN employees e ON e.employee_id = o.employee_id
WHERE o.order_status = 'Completed'
GROUP BY e.employee_name, e.role, e.region
ORDER BY revenue DESC
LIMIT 10;

-- Q26. Region x Category revenue matrix (pivot with FILTER).
SELECT c.region,
       ROUND(SUM(oi.net_amount) FILTER (WHERE p.category = 'Electronics'), 2) AS electronics,
       ROUND(SUM(oi.net_amount) FILTER (WHERE p.category = 'Furniture'), 2)   AS furniture,
       ROUND(SUM(oi.net_amount) FILTER (WHERE p.category = 'Grocery'), 2)     AS grocery,
       ROUND(SUM(oi.net_amount) FILTER (WHERE p.category = 'Apparel'), 2)     AS apparel
FROM order_items oi
JOIN orders o    ON o.order_id    = oi.order_id
JOIN customers c ON c.customer_id = o.customer_id
JOIN products p  ON p.product_id  = oi.product_id
WHERE o.order_status = 'Completed'
GROUP BY c.region
ORDER BY c.region;

-- Q27. Average revenue per employee by region.
SELECT e.region,
       COUNT(DISTINCT e.employee_id) AS employees,
       ROUND(SUM(oi.net_amount) / COUNT(DISTINCT e.employee_id), 2) AS revenue_per_employee
FROM employees e
LEFT JOIN orders o     ON o.employee_id = e.employee_id AND o.order_status = 'Completed'
LEFT JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY e.region
ORDER BY revenue_per_employee DESC NULLS LAST;

-- Q28. Employee tenure in years (date arithmetic).
SELECT employee_name, role, hire_date,
       ROUND((DATE '2025-06-30' - hire_date) / 365.0, 1) AS tenure_years
FROM employees
ORDER BY tenure_years DESC;


-- ############################################################################
-- SECTION E — TIME TRENDS & WINDOW FUNCTIONS
-- ############################################################################

-- Q29. Monthly revenue trend.
SELECT DATE_TRUNC('month', o.order_date)::DATE AS month,
       ROUND(SUM(oi.net_amount), 2) AS revenue
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY 1
ORDER BY 1;

-- Q30-Q32. Monthly window analytics on a complete calendar spine.
WITH months AS (
    SELECT generate_series(DATE '2023-01-01',DATE '2025-06-01',INTERVAL '1 month')::date AS month
), sold AS (
    SELECT DATE_TRUNC('month', o.order_date)::date AS month, SUM(oi.net_amount) AS revenue
    FROM orders o JOIN order_items oi USING(order_id)
    WHERE o.order_status='Completed' GROUP BY 1
), monthly AS (
    SELECT m.month, COALESCE(s.revenue,0) AS revenue FROM months m LEFT JOIN sold s USING(month)
)
SELECT month, ROUND(revenue,2) AS revenue,
    ROUND(LAG(revenue) OVER (ORDER BY month),2) AS prev_month,
    ROUND(100.0*(revenue-LAG(revenue) OVER (ORDER BY month))/NULLIF(LAG(revenue) OVER (ORDER BY month),0),2) AS mom_growth_pct,
    ROUND(SUM(revenue) OVER (ORDER BY month ROWS UNBOUNDED PRECEDING),2) AS running_total,
    CASE WHEN COUNT(*) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)=3 THEN ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),2) END AS moving_avg_3m
FROM monthly ORDER BY month;

-- Q33. Year-over-year revenue by month (seasonality; SUM..FILTER pivot).
SELECT EXTRACT(MONTH FROM o.order_date)::INT AS month_num,
       ROUND(SUM(oi.net_amount) FILTER (WHERE EXTRACT(YEAR FROM o.order_date) = 2023), 2) AS rev_2023,
       ROUND(SUM(oi.net_amount) FILTER (WHERE EXTRACT(YEAR FROM o.order_date) = 2024), 2) AS rev_2024
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY month_num
ORDER BY month_num;

-- Q34. Best revenue month per year (window RANK partitioned by year).
WITH monthly AS (
    SELECT EXTRACT(YEAR FROM o.order_date)::INT AS yr,
           DATE_TRUNC('month', o.order_date)::DATE AS month,
           SUM(oi.net_amount) AS revenue
    FROM order_items oi JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY yr, month
)
SELECT yr, month, ROUND(revenue, 2) AS revenue
FROM (
    SELECT *, RANK() OVER (PARTITION BY yr ORDER BY revenue DESC) AS rnk FROM monthly
) t
WHERE rnk = 1
ORDER BY yr;

-- Q35. Revenue by day-of-week (which weekdays sell best).
SELECT TRIM(TO_CHAR(o.order_date, 'Day')) AS weekday,
       ROUND(SUM(oi.net_amount), 2) AS revenue
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY weekday, EXTRACT(DOW FROM o.order_date)
ORDER BY EXTRACT(DOW FROM o.order_date);


-- ############################################################################
-- SECTION F — INVENTORY ANALYSIS
-- ############################################################################

-- Q36. Items at or below reorder level (need replenishment).
SELECT i.product_id, p.product_name, i.warehouse_id,
       i.stock_on_hand, i.reorder_level
FROM inventory i
JOIN products p ON p.product_id = i.product_id
WHERE i.stock_on_hand <= i.reorder_level
ORDER BY (i.reorder_level - i.stock_on_hand) DESC;

-- Q37. Stockout risk: below safety stock.
SELECT p.product_name, i.warehouse_id, i.stock_on_hand, i.safety_stock
FROM inventory i
JOIN products p ON p.product_id = i.product_id
WHERE i.stock_on_hand < i.safety_stock
ORDER BY i.stock_on_hand;

-- Q38. Total stock value on hand per warehouse (stock x unit_cost).
SELECT w.warehouse_name,
       SUM(i.stock_on_hand) AS units,
       ROUND(SUM(i.stock_on_hand * p.unit_cost), 2) AS stock_value_inr
FROM inventory i
JOIN products p   ON p.product_id  = i.product_id
JOIN warehouses w ON w.warehouse_id = i.warehouse_id
GROUP BY w.warehouse_name
ORDER BY stock_value_inr DESC;

-- Q39. Inventory-to-sales ratio: on-hand units vs units sold per product.
WITH sold AS (
    SELECT oi.product_id, SUM(oi.quantity) AS units_sold FROM order_items oi JOIN orders o USING(order_id) WHERE o.order_status='Completed' GROUP BY oi.product_id
),
onhand AS (
    SELECT product_id, SUM(stock_on_hand) AS units_on_hand FROM inventory GROUP BY product_id
)
SELECT p.product_name,
       oh.units_on_hand,
       COALESCE(s.units_sold, 0) AS units_sold,
       ROUND(oh.units_on_hand::NUMERIC / NULLIF(s.units_sold, 0), 2) AS stock_to_sales_ratio
FROM onhand oh
JOIN products p ON p.product_id = oh.product_id
LEFT JOIN sold s ON s.product_id = oh.product_id
ORDER BY stock_to_sales_ratio DESC NULLS LAST;

-- Q40. Overstocked products (on hand > 3x reorder level).
SELECT p.product_name, i.warehouse_id, i.stock_on_hand, i.reorder_level
FROM inventory i
JOIN products p ON p.product_id = i.product_id
WHERE i.stock_on_hand > 3 * i.reorder_level
ORDER BY i.stock_on_hand DESC;

-- Q41. Warehouse utilization: stock units vs capacity.
SELECT w.warehouse_name, w.capacity_units,
       SUM(i.stock_on_hand) AS units_stored,
       ROUND(100.0 * SUM(i.stock_on_hand) / w.capacity_units, 2) AS utilization_pct
FROM warehouses w
JOIN inventory i ON i.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_name, w.capacity_units
ORDER BY utilization_pct DESC;


-- ############################################################################
-- SECTION G — SUPPLIER ANALYSIS
-- ############################################################################

-- Q42. Supplier scorecard: products supplied, revenue driven, avg rating.
SELECT s.supplier_name, s.rating, s.lead_time_days,
       COUNT(DISTINCT p.product_id) AS products_supplied,
       ROUND(COALESCE(SUM(oi.net_amount) FILTER (WHERE o.order_id IS NOT NULL), 0), 2) AS revenue_driven
FROM suppliers s
JOIN products p    ON p.supplier_id = s.supplier_id
LEFT JOIN order_items oi ON oi.product_id = p.product_id
LEFT JOIN orders o ON o.order_id = oi.order_id AND o.order_status = 'Completed'
GROUP BY s.supplier_name, s.rating, s.lead_time_days
ORDER BY revenue_driven DESC;

-- Q43. Suppliers with long lead times (>10 days) — supply-risk watchlist.
SELECT supplier_name, region, lead_time_days, rating
FROM suppliers
WHERE lead_time_days > 10
ORDER BY lead_time_days DESC;

-- Q44. Revenue dependency: share of total revenue by supplier (concentration risk).
SELECT s.supplier_name,
       ROUND(SUM(oi.net_amount), 2) AS revenue,
       ROUND(100.0 * SUM(oi.net_amount) / SUM(SUM(oi.net_amount)) OVER (), 2) AS pct_of_total
FROM suppliers s
JOIN products p    ON p.supplier_id = s.supplier_id
JOIN order_items oi ON oi.product_id = p.product_id
JOIN orders o      ON o.order_id = oi.order_id AND o.order_status = 'Completed'
GROUP BY s.supplier_name
ORDER BY revenue DESC;

-- Q45. Highest-rated suppliers with above-average revenue (subquery threshold).
SELECT s.supplier_name, s.rating,
       ROUND(SUM(oi.net_amount), 2) AS revenue
FROM suppliers s
JOIN products p    ON p.supplier_id = s.supplier_id
JOIN order_items oi ON oi.product_id = p.product_id
JOIN orders o      ON o.order_id = oi.order_id AND o.order_status = 'Completed'
WHERE s.rating >= 4.0
GROUP BY s.supplier_name, s.rating
HAVING SUM(oi.net_amount) > (
    SELECT AVG(sup_rev) FROM (
        SELECT SUM(oi2.net_amount) AS sup_rev
        FROM products p2
        JOIN order_items oi2 ON oi2.product_id = p2.product_id
        JOIN orders o2 ON o2.order_id = oi2.order_id AND o2.order_status = 'Completed'
        GROUP BY p2.supplier_id
    ) x
)
ORDER BY revenue DESC;


-- ############################################################################
-- SECTION H — SHIPPING PERFORMANCE
-- ############################################################################

-- Q46. On-time delivery rate overall.
SELECT COUNT(*) FILTER (WHERE on_time) AS on_time_deliveries,
       COUNT(*) FILTER (WHERE on_time IS NOT NULL) AS total_delivered,
       ROUND(100.0 * COUNT(*) FILTER (WHERE on_time)
                 / NULLIF(COUNT(*) FILTER (WHERE on_time IS NOT NULL), 0), 2) AS on_time_pct
FROM shipping;

-- Q47. On-time rate and avg delay by carrier.
SELECT carrier,
       COUNT(*) AS shipments,
       ROUND(100.0 * COUNT(*) FILTER (WHERE on_time) / NULLIF(COUNT(*) FILTER (WHERE on_time IS NOT NULL),0), 2) AS on_time_pct,
       ROUND(AVG(actual_days - promised_days), 2) AS avg_delay_days
FROM shipping
WHERE ship_status = 'Delivered'
GROUP BY carrier
ORDER BY on_time_pct DESC;

-- Q48. Ship-mode performance (Standard vs Express vs Same-Day).
SELECT ship_mode,
       COUNT(*) AS shipments,
       ROUND(AVG(actual_days), 2) AS avg_actual_days,
       ROUND(AVG(shipping_cost), 2) AS avg_cost,
       ROUND(100.0 * COUNT(*) FILTER (WHERE on_time) / NULLIF(COUNT(*) FILTER (WHERE on_time IS NOT NULL),0), 2) AS on_time_pct
FROM shipping
WHERE ship_status = 'Delivered'
GROUP BY ship_mode
ORDER BY avg_actual_days;

-- Q49. Total shipping spend by month.
SELECT DATE_TRUNC('month', ship_date)::DATE AS month,
       ROUND(SUM(shipping_cost), 2) AS shipping_spend
FROM shipping
WHERE ship_date IS NOT NULL
GROUP BY 1
ORDER BY 1;

-- Q50. Slowest deliveries (worst 15 by delay).
SELECT order_id, carrier, ship_mode, promised_days, actual_days,
       (actual_days - promised_days) AS delay_days
FROM shipping
WHERE actual_days IS NOT NULL
ORDER BY delay_days DESC
LIMIT 15;


-- ############################################################################
-- SECTION I — RETURNS ANALYSIS
-- ############################################################################

-- Q51. Return reasons breakdown with share.
SELECT reason,
       COUNT(*) AS returns,
       ROUND(SUM(refund_amount), 2) AS refund_value,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_returns
FROM returns
GROUP BY reason
ORDER BY returns DESC;

-- Q52. Return rate by product category.
WITH sold AS (
    SELECT p.category, COUNT(*) AS lines_sold
    FROM order_items oi JOIN products p ON p.product_id = oi.product_id
    JOIN orders o ON o.order_id = oi.order_id AND o.order_status = 'Completed'
    GROUP BY p.category
),
ret AS (
    SELECT p.category, COUNT(DISTINCT r.order_line_id) AS lines_returned
    FROM returns r JOIN products p ON p.product_id = r.product_id
    GROUP BY p.category
)
SELECT s.category, s.lines_sold, COALESCE(r.lines_returned, 0) AS lines_returned,
       ROUND(100.0 * COALESCE(r.lines_returned, 0) / s.lines_sold, 2) AS return_rate_pct
FROM sold s LEFT JOIN ret r ON r.category = s.category
ORDER BY return_rate_pct DESC;

-- Q53. Products with the most returns (quality watchlist).
SELECT p.product_name, COUNT(*) AS returns, ROUND(SUM(r.refund_amount), 2) AS refund_value
FROM returns r JOIN products p ON p.product_id = r.product_id
GROUP BY p.product_name
ORDER BY returns DESC
LIMIT 10;

-- Q54. Total refund value as % of net revenue (returns leakage).
SELECT ROUND(
         100.0 * (SELECT SUM(refund_amount) FROM returns)
             / (SELECT SUM(oi.net_amount) FROM order_items oi
                JOIN orders o ON o.order_id = oi.order_id
                WHERE o.order_status = 'Completed'), 2) AS refund_pct_of_revenue;


-- ############################################################################
-- SECTION J — ABC ANALYSIS (Pareto classification via window functions)
-- ############################################################################

-- Q55. Classify products into A/B/C by cumulative revenue contribution.
--      A = top ~70% of revenue, B = next ~20%, C = last ~10%.
WITH prod_rev AS (
    SELECT p.product_id, p.product_name, SUM(oi.net_amount) AS revenue
    FROM order_items oi
    JOIN orders o   ON o.order_id  = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.order_status = 'Completed'
    GROUP BY p.product_id, p.product_name
),
cumulative AS (
    SELECT product_name, revenue,
           SUM(revenue) OVER (ORDER BY revenue DESC, product_id ROWS UNBOUNDED PRECEDING) AS running_rev,
           SUM(revenue) OVER () AS total_rev
    FROM prod_rev
)
SELECT product_name,
       ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * running_rev / total_rev, 2) AS cumulative_pct,
       CASE WHEN 100.0 * (running_rev-revenue) / NULLIF(total_rev,0) < 70 THEN 'A'
            WHEN 100.0 * (running_rev-revenue) / NULLIF(total_rev,0) < 90 THEN 'B'
            ELSE 'C' END AS abc_class
FROM cumulative
ORDER BY revenue DESC, product_name;

-- Q56. Count of products in each ABC class.
WITH prod_rev AS (
    SELECT p.product_id, SUM(oi.net_amount) AS revenue
    FROM order_items oi
    JOIN orders o   ON o.order_id  = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.order_status = 'Completed'
    GROUP BY p.product_id
),
cumulative AS (
    SELECT revenue,
           100.0 * (SUM(revenue) OVER (ORDER BY revenue DESC, product_id ROWS UNBOUNDED PRECEDING)-revenue) / NULLIF(SUM(revenue) OVER (),0) AS cum_pct
    FROM prod_rev
)
SELECT CASE WHEN cum_pct < 70 THEN 'A'
            WHEN cum_pct < 90 THEN 'B'
            ELSE 'C' END AS abc_class,
       COUNT(*) AS products
FROM cumulative
GROUP BY abc_class
ORDER BY abc_class;


-- ############################################################################
-- SECTION K — VIEWS  (reusable reporting layer)
-- ############################################################################

-- V1. Denormalized sales fact for BI tools (one row per order line, enriched).
CREATE OR REPLACE VIEW vw_sales AS
SELECT oi.order_line_id, o.order_id, o.order_date,
       EXTRACT(YEAR FROM o.order_date)::INT  AS order_year,
       EXTRACT(MONTH FROM o.order_date)::INT AS order_month,
       o.order_status,
       c.customer_id, c.customer_name, c.segment, c.region,
       e.employee_name,
       p.product_id, p.product_name, p.category, p.subcategory, s.supplier_name,
       oi.quantity, oi.unit_price, oi.discount,
       oi.net_amount,
       (oi.net_amount - oi.quantity * p.unit_cost) AS profit
FROM order_items oi
JOIN orders o     ON o.order_id     = oi.order_id
JOIN customers c  ON c.customer_id  = o.customer_id
JOIN employees e  ON e.employee_id  = o.employee_id
JOIN products p   ON p.product_id   = oi.product_id
JOIN suppliers s  ON s.supplier_id  = p.supplier_id;

-- Q57. Use the view: revenue & profit by category (much simpler now).
SELECT category,
       ROUND(SUM(net_amount), 2) AS revenue,
       ROUND(SUM(profit), 2)     AS profit
FROM vw_sales
WHERE order_status = 'Completed'
GROUP BY category
ORDER BY revenue DESC;

-- V2. Monthly KPI summary view.
CREATE OR REPLACE VIEW vw_monthly_kpis AS
SELECT DATE_TRUNC('month', order_date)::DATE AS month,
       COUNT(DISTINCT order_id)  AS orders,
       ROUND(SUM(net_amount), 2) AS revenue,
       ROUND(SUM(profit), 2)     AS profit
FROM vw_sales
WHERE order_status = 'Completed'
GROUP BY 1;

-- Q58. Use the monthly view.
SELECT * FROM vw_monthly_kpis ORDER BY month;


-- ############################################################################
-- SECTION L — STORED FUNCTIONS & PROCEDURES  (PostgreSQL PL/pgSQL)
-- ############################################################################

-- F1. Function: total lifetime revenue for a given customer.
CREATE OR REPLACE FUNCTION fn_customer_revenue(p_customer_id VARCHAR)
RETURNS NUMERIC AS $$
    SELECT COALESCE(SUM(oi.net_amount), 0)
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.customer_id = p_customer_id
      AND o.order_status = 'Completed';
$$ LANGUAGE sql;

-- Q59. Call the function.
SELECT fn_customer_revenue('CUST5000') AS revenue_cust5000;

-- F2. Table-returning function: top N products by revenue.
CREATE OR REPLACE FUNCTION fn_top_products(p_limit INT)
RETURNS TABLE(product_name VARCHAR, revenue NUMERIC) AS $$
    SELECT p.product_name, ROUND(SUM(oi.net_amount), 2)
    FROM order_items oi
    JOIN orders o   ON o.order_id  = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.order_status = 'Completed'
    GROUP BY p.product_name
    ORDER BY 2 DESC
    LIMIT p_limit;
$$ LANGUAGE sql;

-- Q60. Call the table function.
SELECT * FROM fn_top_products(5);

-- P1. Procedure: replenish stock for a product in a warehouse to a target level.
-- Demonstration only: no live stock ledger or authorization. Use a disposable database and ROLLBACK.
CREATE OR REPLACE PROCEDURE sp_restock(
    p_product_id   VARCHAR,
    p_warehouse_id VARCHAR,
    p_target_level INT
) LANGUAGE plpgsql AS $$
BEGIN
    IF p_target_level < 0 THEN RAISE EXCEPTION 'Negative target'; END IF;
    PERFORM 1 FROM warehouses WHERE warehouse_id=p_warehouse_id FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Unknown warehouse'; END IF;
    IF (SELECT SUM(CASE WHEN product_id=p_product_id THEN GREATEST(stock_on_hand,p_target_level) ELSE stock_on_hand END) FROM inventory WHERE warehouse_id=p_warehouse_id)
       > (SELECT capacity_units FROM warehouses WHERE warehouse_id=p_warehouse_id)
    THEN RAISE EXCEPTION 'Capacity exceeded'; END IF;
    UPDATE inventory
    SET stock_on_hand = GREATEST(stock_on_hand, p_target_level),
        last_restock_date = CURRENT_DATE
    WHERE product_id = p_product_id
      AND warehouse_id = p_warehouse_id;

    IF NOT FOUND THEN
        RAISE NOTICE 'No inventory row for product % in warehouse %', p_product_id, p_warehouse_id;
    END IF;
END;
$$;

-- Q61. Call the procedure (example).
--   CALL sp_restock('PRD1001', 'WH10', 300);

-- F3. Function: month-over-month growth table (packaged analytics).
CREATE OR REPLACE FUNCTION fn_mom_growth()
RETURNS TABLE(month DATE, revenue NUMERIC, mom_growth_pct NUMERIC) AS $$
    WITH months AS (
        SELECT generate_series(DATE '2023-01-01',DATE '2025-06-01',INTERVAL '1 month')::date AS m
    ), sold AS (
        SELECT DATE_TRUNC('month', order_date)::DATE AS m, SUM(net_amount) AS rev
        FROM vw_sales WHERE order_status = 'Completed' GROUP BY 1
    ), monthly AS (
        SELECT months.m, COALESCE(sold.rev,0) AS rev FROM months LEFT JOIN sold USING(m)
    )
    SELECT m,
           ROUND(rev, 2),
           ROUND(100.0 * (rev - LAG(rev) OVER (ORDER BY m)) / NULLIF(LAG(rev) OVER (ORDER BY m), 0), 2)
    FROM monthly ORDER BY m;
$$ LANGUAGE sql;

-- Q62. Call it.
SELECT * FROM fn_mom_growth();

-- ============================================================================
-- End of queries.sql  (62 queries / objects)
-- ============================================================================
