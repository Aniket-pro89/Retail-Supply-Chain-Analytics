# BharatMart — synthetic retail analysis

All amounts and relationships are simulated. Order cohort: Jan 2023–Jun 2025; shipment and return outcomes are retrospectively observed through their recorded dates. Inventory is an illustrative June 30 2025 snapshot.

## Recomputed descriptive results

| Metric | Value |
|---|---:|
| completed lines | 7,421 |
| completed orders | 2,996 |
| completed sales inr | 73,334,280.6000 |
| merchandise profit inr | 12,337,772.4300 |
| merchandise margin pct | 16.8240 |
| discounts inr | 5,309,580.8300 |
| discount pct of gross | 6.7514 |
| refunds inr | 4,280,044.7300 |
| return rate pct | 6.9937 |
| delivered on time pct | 55.3071 |
| delivered freight inr | 221,382.5600 |
| inventory at cost inr | 7,867,458.7300 |
| unit utilization pct | 12.6724 |
| full years 2023 2024 q4 revenue pct | 43.0693 |

## Decisions to investigate

- Compare freight and on-time rates within comparable routes and service modes; run a controlled pilot before estimating savings.
- Investigate refund reasons at order-line grain and distinguish recovered sales from profit.
- Compare stock with demand and reorder targets; this single snapshot cannot establish realized savings, historical turnover or stockouts.
- Use complete calendar years for seasonality. Q4 uplift is intentionally seeded, not evidence of market behavior.
- All unit costs are static synthetic assumptions; returns represent full-line refunds. No causal or annual ROI claim is supported.

Validation: 35 business invariant checks passed. Detailed definitions: docs/metric_contract.md. Numbers generated from raw facts; no native Power BI report is claimed.
