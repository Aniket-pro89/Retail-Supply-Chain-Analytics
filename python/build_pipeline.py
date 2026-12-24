"""Validate raw exports and materialize clean facts, manifest and reproducible report."""
from pathlib import Path
import hashlib, json, shutil
import pandas as pd
from validate_data import KEYS, SNAPSHOT_DATE, assert_valid

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data/raw"
CLEAN=ROOT/"data/processed"

def build():
    CLEAN.mkdir(exist_ok=True,parents=True)
    t={k:pd.read_csv(RAW/f"{k}.csv") for k in KEYS}
    rules=assert_valid(t)
    for k in KEYS:
        # All source files already satisfy the contract; preserve exact source bytes.
        shutil.copyfile(RAW/f"{k}.csv", CLEAN/f"{k}_clean.csv")
    o=t["orders"]; c=o.loc[o.order_status.eq("Completed")].copy()
    c["cost_amount"]=c.quantity*c.product_id.map(t["products"].set_index("product_id").unit_cost)
    c["gross_profit"]=c.net_amount-c.cost_amount
    s=t["shipping"].loc[t["shipping"].ship_status.eq("Delivered")]
    r=t["returns"]; i=t["inventory"]
    sales=c.net_amount.sum(); gross=c.gross_amount.sum()
    year=pd.to_datetime(c.order_date)
    annual=c[year.dt.year.isin([2023,2024])]
    q4=annual.loc[pd.to_datetime(annual.order_date).dt.quarter.eq(4),"net_amount"].sum()/annual.net_amount.sum()
    lines=len(c); orders=c.order_id.nunique(); profit=c.gross_profit.sum()
    stock=(i.stock_on_hand*i.product_id.map(t["products"].set_index("product_id").unit_cost)).sum()
    metrics={"completed_lines":lines,"completed_orders":int(orders),"completed_sales_inr":round(float(sales),2),
      "merchandise_profit_inr":round(float(profit),2),"merchandise_margin_pct":round(float(profit/sales*100),4),
      "discounts_inr":round(float(gross-sales),2),"discount_pct_of_gross":round(float((gross-sales)/gross*100),4),
      "refunds_inr":round(float(r.refund_amount.sum()),2),"return_rate_pct":round(float(r.order_line_id.nunique()/lines*100),4),
      "delivered_on_time_pct":round(float(s.on_time.mean()*100),4),"delivered_freight_inr":round(float(s.shipping_cost.sum()),2),
      "inventory_at_cost_inr":round(float(stock),2),"unit_utilization_pct":round(float(i.stock_on_hand.sum()/t["warehouses"].capacity_units.sum()*100),4),
      "full_years_2023_2024_q4_revenue_pct":round(float(q4*100),4)}
    manifest={"synthetic":True,"order_period":["2023-01-01","2025-06-30"],
      "outcomes":"Retrospective eventual recorded outcomes, not an as-of June 30 report",
      "latest_delivery":str(s.delivery_date.max()),"latest_return":str(r.return_date.max()),
      "inventory_snapshot":SNAPSHOT_DATE,"source_sha256":{k:hashlib.sha256((RAW/f"{k}.csv").read_bytes()).hexdigest() for k in KEYS},
      "business_checks":len(rules),"metrics":metrics}
    (CLEAN/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    report=["# BharatMart — synthetic retail analysis","",
      "All amounts and relationships are simulated. Order cohort: Jan 2023–Jun 2025; shipment and return outcomes are retrospectively observed through their recorded dates. Inventory is an illustrative June 30 2025 snapshot.","",
      "## Recomputed descriptive results","","| Metric | Value |","|---|---:|"]
    report += [f"| {k.replace('_',' ')} | {v:,.4f} |" if isinstance(v,float) else f"| {k.replace('_',' ')} | {v:,} |" for k,v in metrics.items()]
    report += ["","## Decisions to investigate","","- Compare freight and on-time rates within comparable routes and service modes; run a controlled pilot before estimating savings.",
     "- Investigate refund reasons at order-line grain and distinguish recovered sales from profit.",
     "- Compare stock with demand and reorder targets; this single snapshot cannot establish realized savings, historical turnover or stockouts.",
     "- Use complete calendar years for seasonality. Q4 uplift is intentionally seeded, not evidence of market behavior.",
     "- All unit costs are static synthetic assumptions; returns represent full-line refunds. No causal or annual ROI claim is supported.","",
     f"Validation: {len(rules)} business invariant checks passed. Detailed definitions: docs/metric_contract.md. Numbers generated from raw facts; no native Power BI report is claimed."]
    (ROOT/"reports/business_report.md").write_text("\n".join(report)+"\n")
    print(json.dumps(manifest,indent=2))

if __name__=="__main__": build()
