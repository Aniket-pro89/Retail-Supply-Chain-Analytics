# BharatMart — Interactive Retail Supply Chain Dashboard

> **Accessibility update:** Version 2 uses a fixed, high-contrast light theme (`.streamlit/config.toml`) to prevent washed-out labels when Windows/browser dark mode is active. The UI also includes a dynamic executive analyst briefing and a **Data Quality** page with source validation rules and KPI definitions. Restart Streamlit from the repository root after pulling the branch.

A seven-page **Streamlit + Plotly** app that uses the project's committed, synthetic,
processed CSV files. It is distinct from the static PNG previews and the proposed
Power BI `.pbix` (which is **not** present in the repository).

## Run locally

From the repository root with Python 3.10+:

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/app.py
```

Use the local URL printed by Streamlit, usually `http://localhost:8501`.
No PostgreSQL, cloud credentials, Power BI Desktop, or AI API is required.
The dashboard reads the tracked `data/processed/*_clean.csv` files.

For a public portfolio demo, you can deploy it using Streamlit Community Cloud:
connect this GitHub repository, set app entrypoint to `dashboard/app.py`, and
choose `dashboard/requirements.txt` for dependencies (or ensure Streamlit
detects it). These files are intentionally synthetic; do not expose real
customer records on a public deployment.

## Update an existing local checkout

From the repository folder in PowerShell:

```powershell
git switch feature/interactive-retail-dashboard
git pull --ff-only
# Stop any running Streamlit instance first (Ctrl+C).
.\.venv\Scripts\python.exe -m streamlit run dashboard\app.py
```

**Important:** Start the app from the repository root (not the `dashboard` folder) so Streamlit reads `.streamlit/config.toml`. Use a hard browser refresh (`Ctrl+Shift+R`) after restarting if cached styles persist. If you change theme from the Streamlit menu, reset it to the application's light theme.

## Interactive sections

| View | Highlights |
|---|---|
| Executive | KPI cards, monthly sales + trailing mean, product/region/segment, discount/returns |
| Inventory | Snapshot cost, replenishment queue, ABC classes, sales vs. on-hand |
| Warehouse | Capacity-weighted utilization, individual facilities, fulfilled orders |
| Supplier | Revenue exposure, rating, lead time, concentration |
| Shipping | Delivered on-time rate, carrier comparison, shipping cost, delays |
| Customer | Repeat rate, customer value concentration, customer ranking |
| Data Quality | Integrity checks, metric definitions, and transparent limitations |

Sidebar filters: completed order date, region, product category, customer segment,
supplier, and warehouse. Charts support hover and standard Plotly actions.
Download filtered completed order-line data using the export button. Reset all
filters from the sidebar.

## Analytical conventions (important)

- **Revenue:** completed order-line `net_amount` (post-discount, pre-refund).
- **Gross merchandise profit:** completed order-line revenue minus quantity ×
  product master `unit_cost`. This is **not** net income; shipping, refunds and
  overhead are excluded and shown separately as appropriate.
- **Order count:** distinct `order_id`, not order-line rows.
- **Shipping:** only distinct selected completed order IDs are joined, so shipment
  metrics cannot multiply when an order contains several products. On-time rate
  uses Delivered orders with known outcomes.
- **Returns:** match by original `order_line_id`, within the selected original
  completed **order-date cohort**. Returns are not filtered by return date.
- **Inventory:** static, undated product × warehouse snapshot. Date and customer
  segment filters do not alter snapshot metrics. Reorder alerts count
  product–warehouse rows, not globally unique product IDs.
- **Warehouse utilization:** complete facility inventory divided by complete
  facility capacity. Category and supplier slicers cannot change the
  utilization numerator without changing its meaning.
- **Region:** transaction sales region for order analytics; facility region for
  inventory, explicitly different semantics.
- **ABC:** computed dynamically over selected completed sales. The previous
  cumulative share establishes 70% (A), 90% (B), remaining (C) thresholds.
- **Repeat rate:** active customers with ≥2 distinct selected completed orders /
  all active customers in the selected cohort. Top 20% customer revenue share
  uses ceiling(20% × selected active customers).
- Blank and zero-denominator ratios are displayed as an em dash instead of 0%.

The dashboard is a reproducible demonstration on **synthetic** transactions,
not a live business feed. No production inventory history, forecast accuracy,
real vendor spend or realized return on investment is claimed.

## Validate the calculation layer

```bash
python -m unittest discover -s dashboard/tests -v
python -m py_compile dashboard/app.py dashboard/analytics.py dashboard/insights.py
```

Tests cover distinct-order vs. line grain, cancellation exclusions, revenue,
COGS, refunds, shipment deduplication, filter scope, blank periods, ABC behavior,
and invalid duplicate primary keys. This Streamlit app complements the
Power BI blueprint in `docs/powerbi_design.md`.
