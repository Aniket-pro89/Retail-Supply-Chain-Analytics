# Canonical metrics and scope

All data is synthetic. Order dates are 2023-01-01 to 2025-06-30; outcomes are retrospectively observed after the order, including some in July. This is not an as-of June 30 performance report. Inventory is a static, illustrative snapshot dated 2025-06-30, with capacity measured in units, not volume.

| Metric | Population and calculation |
|---|---|
| Completed sales | Sum of completed line net amounts; quantity × unit price × (1 − discount), rounded half-up to paise |
| Gross sales | Sum completed line gross amounts, before discount |
| Discounts / gross sales | Difference of gross and net / gross; net sales is a different denominator |
| Merchandise gross profit | Completed sales minus quantity × static product cost; excludes refunds, shipping, overhead |
| Gross margin | Merchandise profit / completed sales |
| AOV | Completed sales / distinct completed order IDs |
| Return rate | Distinct returned completed line IDs / completed line IDs; full-line refunds only |
| Refund share | Recorded cohort refund amount / completed net sales; not recovered profit |
| On-time delivery | Delivered orders with actual days ≤ promised days / delivered orders with known outcomes |
| Freight | Sum delivered shipment costs, one per qualifying distinct order |
| Stock value | Stock on hand × static master cost by product and warehouse |
| Facility utilization | Total units on hand / sum of unique facility capacity units; all categories within selected facilities |
| ABC | Selected completed revenue by SKU, sort descending revenue then ascending product ID; preceding cumulative share <70% A, <90% B, else C; crossing SKU stays in preceding class |
| Month comparison | Calendar months; full coverage required, blank for partial months or zero prior revenue |
| Repeat rate | Active customers with ≥2 completed orders / active customers in selected cohort |

Dimension filters apply to completed sales lines. Shipping uses the distinct eligible order IDs; returns use eligible line IDs. Inventory ignores historical date and customer segment filters; region means facility region for stock, customer region for sales. An order can appear under multiple product categories, so category-specific order counts and freight are not additive. Monetary amounts are INR. Blank denominator means unavailable, not zero.

Seeded simulator assumptions: segment/product propensity, local warehouse preference, route/carrier delay variation, late delivery return weighting and festive dates. Prices are illustrative item-specific ranges rather than market data. Supplier names and person labels are fictitious. Supplier rating and lead time remain simulated, not validated supplier outcomes. No stock movement ledger, historical cost history, partial returns, experiment, or real business impact exists. Use results to propose investigations, not causal or annual savings claims.

The generated manifest in data/processed/manifest.json carries raw hashes, event cutoff, snapshot date, and report metrics. The clean facts are separate; never sum freight copied to order-line rows. The SQL demo restock procedure is for disposable DB training only.
