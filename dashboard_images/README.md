# Dashboard Images

Preview images of the six-page Retail Supply Chain analytics dashboard, used in
the main project README and the business report.

| # | File | Page | Key KPIs shown |
|---|------|------|----------------|
| 1 | `01_executive_dashboard.png` | Executive | Revenue, Profit, Margin, Orders, AOV, Discounts |
| 2 | `02_inventory_dashboard.png` | Inventory | Stock Value, Reorder alerts, ABC Pareto |
| 3 | `03_warehouse_dashboard.png` | Warehouse | Utilization %, Orders fulfilled |
| 4 | `04_supplier_dashboard.png` | Supplier | Rating, Lead time, Revenue share, risk bubble |
| 5 | `05_shipping_dashboard.png` | Shipping | On-time %, Days/Cost by mode, Spend trend |
| 6 | `06_customer_dashboard.png` | Customer | Segment mix, Top customers, Top-20% share, LTV |

## About these images

These previews are **generated from the real project data** (`data/processed/`)
using `python/build_dashboards.py`, so every number matches the SQL queries, the
EDA notebook, and the business report. They mirror the exact layout, KPIs, and
visuals specified in [`docs/powerbi_design.md`](../docs/powerbi_design.md).

## Replacing with live Power BI screenshots

The interactive `.pbix` is built in **Power BI Desktop** (Windows GUI). Once you
build it from `docs/powerbi_design.md` + `docs/dax_measures.md`, capture real
screenshots and overwrite these files (keep the same names so the README links
keep working):

1. Open `powerbi/RetailSupplyChain.pbix` in Power BI Desktop.
2. For each page: **View → Page view → Fit to page**, then use
   **Win + Shift + S** (Snip) or **Export → PDF** and crop.
3. Save at ~1920×1080, overwrite the matching `0X_*.png` here.
4. Commit: `git add dashboard_images && git commit -m "docs: real Power BI screenshots"`.

> Tip: keep both — the generated previews prove the analysis is reproducible; the
> Power BI screenshots prove the BI-tool skill.
