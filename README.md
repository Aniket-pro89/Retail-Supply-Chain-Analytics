# Retail Supply Chain Analytics | BharatMart

A synthetic Indian retail case study for understanding data integrity, sales, fulfillment, inventory and customer analytics. No real customer or business data is used.

## What is implemented

- PostgreSQL normalized relational model and SQL practice/analysis queries.
- Deterministic synthetic generator, validated source pipeline and reproducible business report.
- Streamlit interactive analytics: ten views, filters, drill-downs, CSV export, light/dark mode, explicit sensitivity scenarios, and source checks.
- Power BI **design and DAX guidance only**; native PBIX and public deployment are not delivered or claimed.

## Run

Requires Python 3.12. From repository root:

```bash
python -m pip install -r dashboard/requirements.txt
python python/generate_data.py
python python/build_pipeline.py
python -m streamlit run dashboard/app.py
```

The dashboard reads clean CSVs. The build validates raw dates, keys, statuses, refund links, monetary arithmetic and shipment SLA. [Metric contract](docs/metric_contract.md) defines the populations, grain and time logic. [Business report](reports/business_report.md) and [manifest](data/processed/manifest.json) contain recalculated synthetic values.

## PostgreSQL and analytical learning

Run only against a disposable database: `psql -v ON_ERROR_STOP=1 -f sql/schema.sql`, then `sql/insert_data.sql` and `sql/queries.sql`. The schema setup drops existing sample tables. See [database setup](docs/setup_postgres.md). The notebooks explain the data pipeline, enrichment and EDA. Native Power BI build requires separate testing.

## Validation and limitations

The application is a retrospective order cohort with a dated illustrative inventory snapshot, not an operational system. The seeded relationships and festive effect are simulation assumptions. No proven savings, forecast, causal conclusion or real company results are claimed.

Run `python -m unittest discover -s dashboard/tests -v` and `python dashboard/bi_contract.py`. CI also exercises PostgreSQL and Chromium; inspect the actual workflow results before claiming acceptance. Old preview images and wide sales exports were retired because they represented a superseded dataset and could misstate freight.

## Development provenance

Repository history is retained. Reproduce these calculations and examine the limitations before relying on the analysis.
