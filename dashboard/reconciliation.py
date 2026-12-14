"""Reconciliation against project raw facts and processed CSVs.

The model is intentionally independent of the rendered Streamlit dashboard.
It recomputes completed revenue, gross profit, distinct orders, refund value and
freight from processed tables, then asserts no join multiplication.
"""
from dataclasses import dataclass
from pathlib import Path
import math
import pandas as pd
from analytics import load_model, filtered, headline, safe_div


@dataclass(frozen=True)
class Result:
    name: str
    expected: float
    observed: float
    tolerance: float = 0.01

    @property
    def matched(self):
        return math.isclose(float(self.expected), float(self.observed),
                            rel_tol=1e-9, abs_tol=self.tolerance)


def reconcile(model, start=None, end=None):
    """Return independent source-vs-dashboard audit for the whole cohort."""
    base = model["orders"]
    products = model["products"]
    shipping = model["shipping"]
    refunds = model["returns"]
    dates = pd.to_datetime(base["order_date"])
    start = pd.Timestamp(start or dates.min()).normalize()
    end = pd.Timestamp(end or dates.max()).normalize()
    raw = base[(base["order_status"] == "Completed") &
               pd.to_datetime(base["order_date"]).between(start, end)]
    p = products[["product_id", "unit_cost"]].set_index("product_id")
    if not raw["product_id"].isin(p.index).all():
        raise ValueError("Unmapped products in completed sales")
    cost = raw["quantity"] * raw["product_id"].map(p["unit_cost"])
    source_order_ids = raw["order_id"].unique()
    source_line_ids = raw["order_line_id"].unique()
    ship = shipping[shipping["order_id"].isin(source_order_ids)]
    delivered = ship[ship["ship_status"] == "Delivered"]
    refund = refunds[refunds["order_line_id"].isin(source_line_ids)]
    f = filtered(model, start=start, end=end)
    h = headline(f)
    records = [
        Result("Completed order lines",len(raw),len(f["sales"]),0),
        Result("Completed unique orders",raw["order_id"].nunique(),h["orders"],0),
        Result("Completed revenue (INR)",raw["net_amount"].sum(),h["revenue"]),
        Result("Completed gross merchandise profit (INR)",raw["net_amount"].sum()-cost.sum(),h["profit"]),
        Result("Completed discounts (INR)",(raw["gross_amount"]-raw["net_amount"]).sum(),h["discounts"]),
        Result("Delivered shipments",len(delivered),len(f["delivered"]),0),
        Result("Delivered freight spend (INR)",delivered["shipping_cost"].sum(),f["delivered"]["shipping_cost"].sum()),
        Result("Recorded cohort refunds (INR)",refund["refund_amount"].sum(),h["refunds"]),
        Result("Unique returned completed order lines",refund["order_line_id"].nunique(),h["returned_lines"],0),
        Result("Inventory value at product unit cost (INR)",
               (model["inventory"]["stock_on_hand"] * model["inventory"]["product_id"].map(p["unit_cost"])).sum(),
               f["inventory"]["stock_value"].sum()),
    ]
    return pd.DataFrame([{
        "Metric":x.name,"Source":float(x.expected),"Dashboard":float(x.observed),
        "Absolute gap":abs(x.expected-x.observed),"Matched":x.matched
    } for x in records])


def assert_reconciled(model):
    checks = reconcile(model)
    failing = checks[~checks["Matched"]]
    if not failing.empty:
        raise AssertionError("Reconciliation failed:\n"+failing.to_string(index=False))
    return checks
