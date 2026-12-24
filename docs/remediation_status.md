# Audit remediation status — 24 December 2026

Baseline: main ccdd3a24 and feature/interactive-retail-dashboard d66dbd3b. The previous data, reports, and previews remain in Git history. This branch changes synthetic assumptions and therefore all headline values.

| Finding | Remediation | Status |
|---|---|---|
| DA-01–04 | Eligibility and event chronology; late-delivery reason conditional on SLA; domain assertions | Locally exercised |
| DA-05–06 | Item-specific illustrative cost bands, customer propensity/segment, warehouse preference, route and carrier delay, return propensity | Simulator improvement; assumptions are not real-world evidence |
| DA-07–08 | Retrospective cohort, outcome cutoff in manifest, dated demand-influenced static inventory, unit capacity | Locally exercised; no movement ledger |
| DA-09 | Sorted categories, pinned NumPy/pandas, regenerated hash comparison | Locally exercised; CI repeat pending |
| DA-10 | Static cost and full-line refund limitation explicit; unique returned line | Scope limitation retained |
| DA-11–15 | Completed supplier population, numeric percentages, return denominator, preceding-share ABC, separate shipment fact | SQL code corrected; database parity pending |
| DA-16 | Full calendar spine and partial-month/zero-base rules | Regression test passed |
| DA-17 | DAX design updated for cohort filtering, active customers, month and ABC semantics | Native PBIX execution pending |
| DA-18–19 | Business validation and source/processed/report hashes; SQL parity in CI; header consistency | Local CSV checks passed; SQL execution pending |
| DA-20 | Demo restock capacity check and explicit disposable-only guidance | No live inventory workflow claimed |
| DA-21–24 | Recomputation and withdrawal of unsupported financial/causal statements | Report regenerated |
| DA-25 | README, report, case study and preview disclosures updated | Edited; review pending |
| DA-26 | KPI wrapping and existing browser tests | Responsive/accessibility acceptance pending |
| DA-27 | Deployment and native PBIX clearly not delivered | Open |
| DA-28 | Deterministic pipeline, PostgreSQL service and parity commands in CI | Local pipeline tested; CI pending |
| DA-29 | Fictitious supplier/carrier/person labels | Locally exercised |

Locally executed: 35 domain assertions, ten CSV calculation parity checks, four domain/edge regression tests, four analytics tests and three insight tests; compile check. Streamlit/Plotly and PostgreSQL binaries are not installed in the editing environment. CI and real browser tests must finish before release. Native Power BI, public hosting, and formal accessibility tests are outside this branch's completed evidence.

No merge or deployment is authorized by this document.
