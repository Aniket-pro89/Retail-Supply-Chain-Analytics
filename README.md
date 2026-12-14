# 🛒 Retail Supply Chain Analytics

![SQL](https://img.shields.io/badge/SQL-PostgreSQL-336791?logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

> An end-to-end analytics project on a simulated Indian retail company
> (**BharatMart Retail Pvt. Ltd.**) — from a normalized **PostgreSQL** database and
> **Python** data pipeline to **60+ SQL business queries**, an **EDA notebook**, and a
> six-page **Power BI** dashboard blueprint, a runnable **10-view Streamlit app**, and a stakeholder **business report**.

---

## 📌 Project Overview

This project simulates how a data analyst supports a retail supply-chain
operation: designing the database, cleaning and modelling the data, answering
business questions in SQL, exploring trends in Python, visualising KPIs in Streamlit and Plotly, and translating findings into **quantified recommendations** for leadership.

**Analysis window:** Jan 2023 – Jun 2025 (30 months) · **Currency:** ₹ INR

## 🎯 Business Problem

Retail supply chains lose margin to four recurring problems: **untargeted
discounting, unreliable delivery, preventable returns, and supplier/customer
concentration risk**. Leadership needed a single source of truth to answer:

- Where does revenue and *profit* actually come from (by category, region, product)?
- How healthy is inventory, and where are we over/under-stocked?
- Which suppliers and carriers are we too dependent on — and who underperforms?
- How much revenue leaks through discounts and returns, and how do we stop it?

## 🗃️ Dataset

Synthetic but realistic data generated with a seeded Python script
(`python/generate_data.py`) — **10 related tables, ~12K+ rows**, with festive
seasonality, discounts, delivery delays, and returns baked in.

| Table | Rows | Grain |
|-------|-----:|-------|
| orders → `orders` + `order_items` | 3,200 / 7,991 | order header / order line |
| customers | 300 | one customer |
| products | 32 | one SKU |
| suppliers | 8 | one vendor |
| warehouses | 6 | one facility |
| employees | 25 | one staff member |
| inventory | 192 | product × warehouse |
| shipping | 3,200 | one order |
| returns | 491 | one return |

## 🧰 Tech Stack

| Layer | Tools |
|-------|-------|
| **Database** | PostgreSQL 14+ (3NF schema, keys, constraints, indexes, views, stored procedures) |
| **Data pipeline** | Python · pandas · NumPy (cleaning, feature engineering, encoding) |
| **Analysis / EDA** | Jupyter · Matplotlib · Seaborn |
| **Dashboard** | Streamlit · Plotly (10 interactive views, light/dark modes, diagnostics) |
| **BI specification** | Power BI star-schema/DAX/Power Query design kit (native .pbix pending) |
| **Tooling** | Git · GitHub · VS Code · Excel |

## 🏛️ Architecture

```mermaid
flowchart LR
    A[generate_data.py] --> B[(data/raw CSVs)]
    B --> C[PostgreSQL<br/>schema + load]
    B --> D[Python cleaning<br/>+ feature engineering]
    C --> E[60+ SQL business queries]
    D --> F[(data/processed)]
    F --> G[EDA notebook<br/>Matplotlib charts]
    F --> H[Streamlit<br/>interactive analytics]
    F --> J[Power BI<br/>design/build kit]
    E --> I[Business Report]
    G --> I
    H --> I
```

Raw data flows into **both** a normalized SQL database (for querying) and a Python
pipeline (for cleaning → an analytics-ready table). That table powers the EDA and
the Power BI star schema; all three feed the final business report.

## 🧠 Skills Demonstrated

<details><summary><b>SQL (click to expand)</b></summary>

- 3NF schema design: PKs, FKs, `CHECK` constraints, generated columns, indexes
- Normalizing a line-item export into `orders` (header) + `order_items` (lines)
- Bulk load via `\copy` + staging-table transform (ETL pattern)
- **60+ business queries**: revenue, profit, cohort, RFM, regional, seasonal
- **Window functions**: `ROW_NUMBER`, `RANK`, `NTILE`, `LAG`, running totals, moving averages
- **CTEs**, correlated subqueries, `FILTER` pivots, anti-joins
- **ABC (Pareto) analysis**, Views, PL/pgSQL **functions & stored procedures**
</details>

<details><summary><b>Python</b></summary>

- Reproducible synthetic-data generation (seeded, referential integrity)
- Missing-value strategy (impute vs. keep-as-NaN by root cause)
- Duplicates, dtype optimization (`category`, `datetime`), text standardization
- Outlier detection (IQR) with a documented business decision
- Feature engineering: profit, margin, date parts, delivery/return flags, bins
- Encoding (one-hot + ordinal) and an analytics-ready export
</details>

<details><summary><b>Power BI</b></summary>

- **Star schema** (4 facts, 6 dimensions, dedicated Date table)
- **~35 DAX measures**: time-intelligence (YoY, MoM, YTD, moving avg), ratios via `DIVIDE`
- Power Query shaping, drill-through, sync slicers, conditional formatting
- Six audience-specific pages (Executive, Inventory, Warehouse, Supplier, Shipping, Customer)
</details>

## 📊 Key KPIs

| KPI | Value |
|-----|------:|
| Net Revenue (Completed) | **₹100.08 Cr** |
| Gross Profit / Margin | **₹16.49 Cr / 16.5%** |
| Orders / Avg Order Value | **2,813 / ₹3.56 L** |
| On-time Delivery | **58.2%** |
| Return Leakage | **7.17% of revenue** |
| Top-20% Customer Revenue Share | **31.6%** |
| Inventory at Cost | **₹104.4 Cr** |

## 🖥️ Interactive analytics (runnable)\n\nThe **10-view Streamlit app** is implemented in [`dashboard/app.py`](dashboard/app.py):\nExecutive, Inventory, Warehouse, Supplier, Shipping, Customer, Product Explorer,\nCarrier Explorer, Scenario Lab and Data Quality. Includes per-session light/dark\ntoggle, previous-period comparisons, deep dives, explicit what-if assumptions,\nread-only source reconciliation and CSV export.\n\n```powershell\npython -m pip install -r dashboard/requirements.txt\npython -m streamlit run dashboard/app.py\n```\n\n- [Interactive app setup and validation](dashboard/README.md)\n- [Portfolio story and interviewer walkthrough](dashboard/PORTFOLIO_CASE_STUDY.md)\n- [Native Power BI Desktop build kit](powerbi/BUILD_KIT.md) (not a .pbix file)\n\n## 🖼️ Static preview images

> Previews generated from the real project data (see
> [`dashboard_images/`](dashboard_images/)). Build the interactive `.pbix` from
> [`docs/powerbi_design.md`](docs/powerbi_design.md) + [`docs/dax_measures.md`](docs/dax_measures.md).

**Executive**
![Executive Dashboard](dashboard_images/01_executive_dashboard.png)

| Inventory | Warehouse |
|---|---|
| ![Inventory](dashboard_images/02_inventory_dashboard.png) | ![Warehouse](dashboard_images/03_warehouse_dashboard.png) |
| **Supplier** | **Shipping** |
| ![Supplier](dashboard_images/04_supplier_dashboard.png) | ![Shipping](dashboard_images/05_shipping_dashboard.png) |

## 💡 Business Insights (highlights)

- **Margin is inverted from revenue** — Electronics leads revenue (26.7%) but at a
  thin 14.7% margin, while Home & Kitchen earns 20.6%. → *retarget discounts.*
- **Festive Q4 drives 34.8% of annual revenue** every year → *forecast-led pre-stocking.*
- **15 Class-A SKUs (≈47%) generate ~70% of revenue** → *tiered inventory policy.*
- **On-time delivery is only 58.2%** in recorded delivered shipments; this warrants investigation but **does not prove** that delays caused returns → *audit carrier SLAs and refund cases.*
- **Top-3 suppliers = 53% of revenue-linked product** → *dual-source Class-A items.*

Illustrative opportunities (**₹4–6 Cr/yr margin + ~₹10 Cr working capital**) are **unvalidated scenario estimates, not achieved savings**; see assumptions in: [`reports/business_report.md`](reports/business_report.md).

## 📁 Folder Structure

```
Retail-Supply-Chain-Analytics/
├── data/
│   ├── raw/                  # generated source CSVs (immutable)
│   └── processed/            # cleaned + analytics-ready data
├── sql/
│   ├── schema.sql            # 3NF DDL: keys, constraints, indexes
│   ├── insert_data.sql       # \copy loader + staging transform
│   └── queries.sql           # 60+ business/interview queries
├── python/
│   ├── generate_data.py      # seeded dataset generator
│   ├── data_cleaning.ipynb   # cleaning pipeline (executed)
│   ├── feature_engineering.ipynb
│   ├── eda.ipynb             # 11 charts + insights (executed)
│   └── build_dashboards.py   # dashboard mockup generator
├── powerbi/                  # RetailSupplyChain.pbix (build from docs/)
├── dashboard_images/         # dashboard previews (PNG)
├── reports/
│   ├── business_report.md    # stakeholder report
│   └── figures/              # EDA chart PNGs
├── docs/
│   ├── ER_diagram.md         # Mermaid ER diagram
│   ├── data_dictionary.md
│   ├── powerbi_design.md     # dashboard build spec
│   ├── dax_measures.md       # all DAX formulas
│   └── setup_postgres.md
├── requirements.txt · .gitignore · LICENSE · README.md
```

## ⚙️ Installation & Usage

```bash
# 1. Clone
git clone https://github.com/Aniket-pro89/Retail-Supply-Chain-Analytics.git
cd Retail-Supply-Chain-Analytics

# 2. Python environment
python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash  (or .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt

# 3. (Re)generate data and run notebooks
python python/generate_data.py
jupyter notebook                   # run data_cleaning → feature_engineering → eda

# 4. Build & query the database  (see docs/setup_postgres.md)
createdb -U postgres retail_supply_chain
psql -U postgres -d retail_supply_chain -f sql/schema.sql
psql -U postgres -d retail_supply_chain -f sql/insert_data.sql
psql -U postgres -d retail_supply_chain -f sql/queries.sql
```

## 🖥️ Live Interactive Dashboard (Streamlit)

The repository now includes an **actual six-page interactive dashboard** built
with Streamlit + Plotly, using the same tracked cleaned CSV datasets as this
analysis. It is separate from the static PNG mockups and the planned Power BI
`.pbix` (not yet built).

- **Pages:** Executive · Inventory · Warehouse · Supplier · Shipping · Customer.
- **Interactivity:** order-date, region, product category, customer segment,
  supplier and warehouse filters; interactive hover; CSV export; filter reset.
- **Accuracy:** distinct-order counting, completed-only revenue, validated joins,
  shipping de-duplication, explicit snapshot inventory and refund semantics.
- **Full setup, screenshots/deployment guidance, metric definitions and tests:**
  [`dashboard/README.md`](dashboard/README.md).

Start it from the repository root with:

```bash
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/app.py
```

> **Portfolio transparency:** The existing dashboard images are generated
> static previews. The Streamlit app is interactive; it does **not** claim
> to demonstrate a completed Power BI `.pbix` build.

## 🚀 Future Improvements

- Automate the pipeline with an orchestrator (Airflow / Prefect)
- Add a demand-forecasting model (Prophet / ARIMA) for festive planning
- CI with GitHub Actions (lint notebooks, validate SQL)
- Publish the Power BI report to the Power BI Service with scheduled refresh
- Regenerate with a larger customer base for richer retention analysis

## 📄 License

Released under the [MIT License](LICENSE).

## 👤 Author

**Aniket Roy** — Data Analyst
[LinkedIn](https://www.linkedin.com/in/aniket-roy-04aa79250) ·
[GitHub](https://github.com/Aniket-pro89) ·
aniketroybln6@gmail.com

---

### 📝 Resume bullet points

- Built an **end-to-end retail supply-chain analytics** solution (PostgreSQL →
  Python → Power BI) on a 10-table, 12K-row model, surfacing **₹4–6 Cr/yr** in
  margin opportunities and **~₹10 Cr** of releasable working capital.
- Designed a **normalized 3NF PostgreSQL** database and authored **60+ SQL
  business queries** using window functions, CTEs, ABC analysis, views, and
  stored procedures.
- Engineered a reproducible **pandas/NumPy** pipeline (cleaning, outlier handling,
  feature engineering, encoding) producing an analytics-ready dataset.
- Documented a **six-page Power BI dashboard design** with a star schema and **~35 DAX
  measures** (YoY, MoM, on-time %, ABC, LTV), plus a stakeholder business report.
- Identified that **58% on-time delivery** and **7% return leakage** were driving
  margin loss, and recommended carrier-SLA and packaging fixes to recover it.
