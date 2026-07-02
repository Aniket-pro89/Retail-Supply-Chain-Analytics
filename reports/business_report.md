# Retail Supply Chain Analytics — Business Insights Report

**Company:** BharatMart Retail Pvt. Ltd. (illustrative)
**Period analysed:** Jan 2023 – Jun 2025 (30 months)
**Prepared by:** Data Analytics Team
**Currency:** INR (₹)

---

## Executive Summary

Over the analysed period, completed sales generated **₹100.08 Cr in revenue** and
**₹16.49 Cr in gross profit** (a **16.5% margin**) across **2,813 orders**
(average order value **₹3.56 L**). The business is fundamentally healthy but
leaves money on the table in four areas: **discounting discipline, delivery
reliability, product returns, and supplier concentration**. Acting on the
recommendations below could protect an estimated **₹4–6 Cr of annual margin** and
free significant working capital tied up in inventory.

| KPI | Value |
|-----|-------|
| Net Revenue (Completed) | **₹100.08 Cr** |
| Gross Profit | **₹16.49 Cr** |
| Profit Margin | **16.5%** |
| Orders | **2,813** |
| Avg Order Value | **₹3.56 L** |
| Discounts Given | **₹7.64 Cr** |
| On-time Delivery | **58.2%** |
| Return Rate (refund value) | **7.17% of revenue (₹7.18 Cr)** |
| Inventory at Cost | **₹104.4 Cr** |

---

## 1. Revenue & Profitability
*(see `reports/figures/02_revenue_by_category.png`, `03_revenue_profit_by_category.png`)*

- **Electronics (26.7%)** and **Furniture (20.5%)** together drive **~47%** of
  revenue, thanks to high unit prices.
- **Margin quality is inverted from revenue.** The highest-revenue categories are
  among the *lowest* margin: Electronics **14.7%** and Grocery **14.3%**, versus
  **Home & Kitchen 20.6%** and **Furniture 18.2%**.
- **₹7.64 Cr (≈7.6% of gross sales) was given away in discounts.**

**Problem:** growth is concentrated in thin-margin categories, and discounting is
not targeted.

**Recommendation:** shift promotional spend toward higher-margin categories
(Home & Kitchen, Furniture); tighten discount approval on Electronics where
discounts do little to lift volume. *Even a 20% reduction in low-impact discounts
≈ **₹1.5 Cr** back to margin.*

## 2. Seasonality & Demand Planning
*(see `01_monthly_revenue_trend.png`, `05_seasonality_by_year.png`)*

- The **Oct–Dec festive quarter accounts for 34.8% of annual revenue** and the
  pattern **repeats every year** — it is structural, not noise.
- Q1 shows a consistent post-festive slump.

**Recommendation:** build demand forecasts around the festive peak — pre-position
inventory and temporary staff in Sep, and use Q1 for planned clearance of Class-C
stock rather than reactive discounting.

## 3. Product Portfolio — ABC Analysis
*(see `11_abc_pareto.png`)*

- **15 "Class A" products (≈47% of SKUs) generate ~70% of revenue.**
- **10 "Class C" products** contribute the tail.

**Recommendation:** apply tiered inventory policy — tight availability targets and
priority replenishment for Class A; leaner, review-based stocking for Class C to
release working capital.

## 4. Customer Concentration
*(see `07_segment_revenue.png`)*

- The **top 20% of customers drive 31.6% of revenue** — meaningful concentration
  risk and a clear target for retention investment.
- The **Consumer** segment leads revenue share.

**Recommendation:** launch a tiered loyalty programme for the top quintile
(dedicated account support, early festive access); losing a few top accounts
would materially dent revenue.

## 5. Regional Performance
*(see `04_revenue_by_region.png`)*

- Revenue is relatively balanced but led by **Central (23.5%)** and **West
  (22.0%)**; **North lags at 16.2%**.

**Recommendation:** treat North as an expansion opportunity — targeted sales
coverage and localized assortment — while defending the Central/West base.

## 6. Inventory & Warehouse Utilization
*(see `09_warehouse_utilization.png`)*

- **₹104.4 Cr** is tied up in inventory at cost.
- **26 product-warehouse positions are at/below reorder level** and **13 are below
  safety stock** — active stockout risk.
- Warehouse utilization is **highly uneven — Nagpur (14.4%) runs ~4× Bangalore
  (3.8%)** — indicating imbalanced stock distribution and excess network capacity.

**Problem:** simultaneous **stockout risk in some SKUs** and **overcapacity across
the network** — a distribution problem, not a volume problem.

**Recommendation:** rebalance stock toward demand centres and consolidate
underused capacity. *Releasing even 10% of inventory value = **~₹10 Cr** of
working capital freed.* Automate reorder alerts for the 26 flagged positions.

## 7. Supplier Performance & Risk
*(see supplier scorecard, Step 6 Q42–Q45)*

- **Supplier concentration is high: the top supplier (Tata Supply Co) alone
  accounts for 21.9% of revenue-linked product, and the top 3 for 53%.**
- Average supplier rating **4.14/5**, average lead time **8.5 days**.
- **Watchlist:** *Reliance Distributors* (12-day lead, rating 3.2) and *Adani
  Logistics Traders* (12-day lead) exceed the 10-day lead-time threshold.

**Problem:** revenue depends heavily on a few vendors; a disruption at one would
cascade.

**Recommendation:** dual-source Class-A products currently single-sourced from the
top 3; put the low-rated / long-lead suppliers on a performance improvement plan.

## 8. Shipping & Delivery Reliability
*(see `08_shipping_carrier_ontime.png`)*

- **On-time delivery is only 58.2%** — nearly 4 in 10 deliveries miss their
  promised window. Average delivery time is **4.9 days**.
- Carrier performance varies: **Ekart (60.2%) and India Post (59.7%)** lead;
  **DTDC (54.5%)** lags.
- Ship-mode economics: Standard 6.2 days @ ₹47; Express 3.2 days @ ₹98;
  Same-Day 1.7 days @ ₹168. Total logistics spend was modest (**≈₹2.1 L**).

**Problem:** poor delivery reliability directly feeds returns (see §9) and hurts
retention.

**Recommendation:** shift volume toward the best-performing carriers, set
contractual on-time SLAs with penalties, and target **80% on-time** within two
quarters.

## 9. Returns & Quality Leakage
*(see `10_returns_by_reason.png`)*

- **491 returns worth ₹7.18 Cr (7.17% of revenue)** were processed.
- Leading reasons: **Changed Mind (110), Defective (104), Damaged (92)** —
  *Defective + Damaged (≈40% of returns) are preventable* quality/packaging issues,
  and *Late Delivery* returns tie directly to §8.

**Recommendation:** attack the preventable ~40% — improve packaging for fragile
Electronics/Furniture and tighten inbound quality checks. *Halving
Damaged+Defective returns ≈ **₹1.4 Cr** recovered.*

---

## Consolidated Recommendations & Estimated Impact

| # | Area | Action | Est. annual impact | Priority |
|---|------|--------|--------------------|----------|
| 1 | Discounting | Target discounts to high-margin categories; cap on Electronics | +₹1.5 Cr margin | High |
| 2 | Returns | Fix packaging/QC for Damaged & Defective | +₹1.4 Cr | High |
| 3 | Inventory | Rebalance network, automate reorder alerts | ~₹10 Cr working capital freed | High |
| 4 | Shipping | Carrier SLAs; move volume to top performers; 80% on-time | Higher retention, fewer returns | High |
| 5 | Supplier | Dual-source Class-A; PIP for laggards | Reduced supply risk | Medium |
| 6 | Customers | Loyalty programme for top 20% | Protect 31.6% of revenue | Medium |
| 7 | Seasonality | Forecast-driven festive pre-stocking | Fewer stockouts in peak | Medium |
| 8 | Regional | North-region expansion | Incremental revenue | Low |

**Indicative margin protection/opportunity: ₹4–6 Cr per year**, plus a one-time
working-capital release of the order of **₹10 Cr**, excluding retention upside.

*Estimates are directional, based on the analysed dataset and stated assumptions;
they should be validated with a controlled pilot before full rollout.*

---

## How the Power BI Dashboard Supports This

The six-page dashboard (Executive, Inventory, Warehouse, Supplier, Shipping,
Customer) turns this one-time analysis into **continuous monitoring**: reorder and
on-time KPIs update on refresh, so operations can act on the flagged positions and
carriers in real time rather than quarterly.

## Assumptions & Limitations
- Dataset is synthetic but modelled on realistic retail patterns.
- Revenue counts **Completed** orders only.
- Impact figures are directional estimates, not guarantees.
- Repeat-purchase rate is high due to dataset density (many orders per customer);
  customer-retention conclusions focus on **revenue concentration**, which is robust.
