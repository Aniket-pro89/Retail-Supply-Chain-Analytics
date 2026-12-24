> Design only; not built or tested in Power BI Desktop. The authoritative definitions and retrospective cohort/snapshot conventions are in docs/metric_contract.md.

# Power BI

This folder provides a **Power BI Desktop build kit**; a native `RetailSupplyChain.pbix` file has **not** been created or validated. The runnable interactive app is in [`../dashboard/`](../dashboard/). See [`BUILD_KIT.md`](BUILD_KIT.md) for the model, measures, reconciliation caveats and acceptance steps.

The `.pbix` is authored in **Power BI Desktop** (Windows). Build it from the
specifications in the repo:

- **Model, pages, KPIs, slicers:** [`../docs/powerbi_design.md`](../docs/powerbi_design.md)
- **DAX design reference (validate measures against build kit):** [`../docs/dax_measures.md`](../docs/dax_measures.md)
- **Data source:** the cleaned tables in [`../data/processed/`](../data/processed/)

Rendered previews of every page are in
[`../dashboard_images/`](../dashboard_images/).

### Build steps
1. Power BI Desktop → **Get Data → Text/CSV** → load the 9 cleaned tables.
2. Create the star-schema relationships and the `Dim_Date` table.
3. Add the measures from `dax_measures.md` into a `_Measures` table.
4. Build the six pages per `powerbi_design.md`.
5. Save as `RetailSupplyChain.pbix` here, then export page screenshots to
   `../dashboard_images/` (overwrite the previews, same filenames).

> Note: `.pbix` files can be large. If yours exceeds ~50 MB, uncomment the
> `powerbi/*.pbix` line in `.gitignore` and share it via a release asset or link.
