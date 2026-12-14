# Portfolio dashboard — stakeholder narrative & analytical method

## Problem statement

BharatMart Retail Pvt. Ltd. is an **entirely simulated** Indian retailer.
Its leadership needs a consistent way to examine completed merchandise sales,
inventory snapshot exposure, delivery reliability, supplier concentration,
returns and customer retention. The dashboard is for **investigation**, not
automatic business decisions or real-time operations.

**Who benefits:** merchandising manager (margin), operations manager
(delivery), procurement manager (supplier dependence), fulfillment manager
(stock), and a hiring reviewer evaluating business reasoning.

**Business questions:**
1. Which categories dominate revenue and which create higher **merchandise
   gross margins**? Are discounts concentrated where margins are thin?
2. How does this completed-order cohort compare with the **previous equal-length
   calendar-day period**? Is the entire comparison window within data coverage?
3. Which product–warehouse combinations have crossed reorder or safety-stock
   thresholds, and which facilities have unusual capacity use?
4. Which carriers and shipping modes show delayed deliveries? Would service mix
   explain differences?
5. How concentrated are sales across suppliers and active customers?
6. Where do recorded refunds appear, and what evidence would be needed to
   attribute causes?
7. How sensitive are hypothetical freight or working-capital outcomes to
   explicitly selected assumptions?

## Pages and actions

| Page | Principal decision supported | Follow-up |
|---|---|---|
| Executive | Understand merchandise economics and trend | Check margin-leading vs sales-leading categories; inspect partial boundary months |
| Inventory | Prioritize stock review | Inspect SKU–warehouse reorder queue, verify snapshot freshness and lead times |
| Warehouse | Compare facilities | Check facility-wide capacity before reallocation decisions |
| Supplier | Identify vendor concentration | Validate contracts, purchase spend and alternate sources |
| Shipping | Inspect delivery reliability | Check service mix, promises and delayed orders |
| Customer | Understand active cohort and repeat ordering | Investigate segments and repeat purchase patterns |
| Product Explorer | SKU diagnosis | Compare discounts, revenue, profit, period trend and region |
| Carrier Explorer | Shipment diagnosis | Compare delay severity, service modes and order-level exceptions |
| Scenario Lab | Explicit sensitivity arithmetic | Document assumptions, validate with operational evidence before use |
| Data Quality | Defend metric trust | Reconcile independent facts, review violations and definitions |

## Example stakeholder narrative

**Observation:** The current full-date dataset reports approximately ₹100.08 Cr
in completed-order merchandise revenue and ₹16.49 Cr in gross merchandise
profit, a 16.5% gross margin. These are **simulated dataset results**, not
actual corporate results or independently validated financials.

**Diagnostic interpretation:** The profit result excludes shipping, refunds
and overhead. The on-time rate, product/category mix, and returned-line rate
must be investigated **independently** before claiming any causal mechanism.

**Investigation:** First use Executive category margins, then inspect individual
SKUs in Product Explorer; check carrier delay bands and order-level records in
Carrier Explorer. Record relevant promotions, route constraints and cost
assumptions before recommending margin or delivery changes.

**Decision proposal:** Run a time-bounded pilot of a narrow, measurable
merchandising or shipping change. Specify baseline, confidence intervals when
appropriate, decision owner, and adverse-outcome stop criteria.

**Success measures:** Completed-order gross margin, net merchandise revenue,
delivered on-time rate, realized freight spend and return/refund measures.
Realized benefit must be observed after implementation: **the scenario lab
does not calculate causal savings**.

## Data lineage and analytical design

```text
Synthetic raw CSVs
    ├── PostgreSQL normalization and business SQL
    └── Python cleaning → processed CSVs (read-only in the dashboard)
          ├── dashboard/analytics.py (validated grain-aware joins)
          ├── dashboard/reconciliation.py (independent checks)
          ├── dashboard/comparisons.py (adjacent equal-day periods)
          ├── dashboard/insights.py (qualified descriptive signals)
          ├── dashboard/scenarios.py (explicit what-if assumptions)
          └── Streamlit 10-view UI
```

Sales grain = **one order line**; shipping grain = **one shipment/order**;
returns grain = **one return**; inventory grain = **SKU × warehouse undated
snapshot**. Aggregate or deduplicate at native grain before joining one-to-many
facts. Customer cohort metrics use distinct customer and distinct order IDs.

**Currency:** INR. **Analysis window:** January 2023 to June 2025.
**Synthetic data:** no actual individuals, suppliers or business operations
should be inferred. **Time intelligence:** previous adjacent period uses equal
calendar days; it is not automatically the previous month. Selected partial
months are labelled as such. The inventory snapshot is not filterable by
historical order dates.

## Interview-ready project walkthrough

1. Define the problem and stakeholder decisions (90 seconds).
2. Demonstrate a normalized order model and explain line vs header grain.
3. Open Data Quality and show independent KPI reconciliation.
4. Filter a date and region, explain how and why the numbers move.
5. Contrast a high-sales SKU and a high-margin SKU, including discount cost.
6. Explain selection bias in carrier on-time comparisons, unknown outcomes
   and missing arrival measurements.
7. Demonstrate a what-if sensitivity and explicitly identify **unsupported
   assumptions**; avoid claiming fictitious savings.
8. Explain the test hierarchy (pure metrics, integrity, Streamlit AppTest,
   manual browser contrast/responsiveness checks).
9. Discuss how to deploy on synthetic data and guard future real-source
   privacy/security.

## What must *not* appear as an unqualified résumé claim

- "Developed and shipped a Power BI .pbix" (native report is not supplied).
- "Saved ₹4–6 Cr annually" (not an experimentally proven realized saving).
- "Built real-time production supply-chain monitoring" (static synthetic data).
- "AI predicts delivery failures accurately" (no validated predictive model).
- "An automated solution performs actions on live supplier systems."

**Defensible résumé example (once tests and deployment pass):**

> Built a 10-view interactive retail supply-chain intelligence application
> using Streamlit, Plotly, PostgreSQL-oriented data modelling and pandas,
> with filterable completed-order KPIs, SKU/carrier drilldowns, data-quality
> checks, source reconciliation, and explicitly qualified scenario analysis
> on a reproducible synthetic dataset.

Claim the deployment and test pass rate only after checking the actual CI
results and live service.
