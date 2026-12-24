"""Evidence-first derived observations for a filtered completed-sales cohort."""
import pandas as pd


def executive_insights(sales, delivered, returns):
    """Return descriptive signals only: never infer causality or claimed savings."""
    if sales.empty:
        return []
    notes = []
    by_category = sales.groupby("category").agg(
        revenue=("net_amount", "sum"), gross_profit=("gross_profit", "sum")
    )
    if len(by_category) >= 2 and by_category["revenue"].sum() > 0:
        leader = by_category["revenue"].idxmax()
        margin = by_category["gross_profit"] / by_category["revenue"].replace(0, float("nan"))
        viable = margin.dropna()
        if not viable.empty:
            notes.append({
                "title": "Revenue leader vs margin leader",
                "finding": f"{leader} generates the most completed sales; {viable.idxmax()} has the highest merchandise gross margin among categories with sales.",
                "action": "Compare discounting, unit economics and product mix before setting category targets.",
                "basis": f"{len(by_category)} categories; merchandise margin excludes refunds, freight and overhead.",
            })
    by_month = sales.assign(month=sales["order_date"].dt.to_period("M")).groupby("month")["net_amount"].sum()
    if len(by_month) >= 3:
        highest = by_month.idxmax()
        notes.append({
            "title": "Highest recorded sales month",
            "finding": f"{highest.strftime('%b %Y')} had the highest selected completed-order revenue across {len(by_month)} observed months.",
            "action": "Check seasonal drivers and order volume; do not extrapolate a forecast from this peak.",
            "basis": "Based on order date; partial boundary months and cancellations can affect monthly rankings.",
        })
    valid_delivery = delivered["on_time"].dropna()
    if len(valid_delivery):
        rate = valid_delivery.astype(bool).mean()
        notes.append({
            "title": "Delivered shipment reliability",
            "finding": f"{rate:.1%} of {len(valid_delivery):,} delivered shipments with recorded outcomes were on time.",
            "action": "Investigate carrier and shipping-mode differences, controlling for route and service mix.",
            "basis": "One shipment per selected completed order; excludes undelivered and unknown on-time outcomes.",
        })
    if len(returns):
        ranked = returns.groupby("reason")["refund_amount"].sum().sort_values(ascending=False)
        notes.append({
            "title": "Largest recorded refund reason",
            "finding": f"{ranked.index[0]} accounts for the largest recorded refund value in this order cohort.",
            "action": "Audit underlying cases and validate root causes before recommending an operational change.",
            "basis": f"{len(returns):,} return records linked to selected completed order lines (filtered by original order date).",
        })
    return notes


def quality_audit(model):
    """Compute observable source-integrity checks rather than asserting correctness."""
    orders = model["orders"]
    sales = model["sales"]
    shipments = model["shipping"]
    returns = model["returns"]
    inventory = model["inventory"]
    checks = [
        ("Order-line primary key unique", not orders["order_line_id"].duplicated().any(), len(orders)),
        ("Completed order count does not exceed unique source orders",
         sales.loc[sales["order_status"].eq("Completed"), "order_id"].nunique() <= orders["order_id"].nunique(),
         orders["order_id"].nunique()),
        ("Shipping order key unique", not shipments["order_id"].duplicated().any(), len(shipments)),
        ("Every shipment maps to an order", shipments["order_id"].isin(orders["order_id"]).all(), len(shipments)),
        ("Every return maps to a valid order line", returns["order_line_id"].isin(orders["order_line_id"]).all(), len(returns)),
        ("Product/warehouse stock grain unique", not inventory.duplicated(["product_id", "warehouse_id"]).any(), len(inventory)),
        ("All ordered quantities positive", orders["quantity"].notna().all() and orders["quantity"].gt(0).all(), len(orders)),
        ("All inventory stock nonnegative", inventory["stock_on_hand"].notna().all() and inventory["stock_on_hand"].ge(0).all(), len(inventory)),
    ]
    basic = pd.DataFrame(checks, columns=["Validation rule", "Passed", "Records checked"])
    return pd.concat([basic,model["business_checks"]],ignore_index=True) if "business_checks" in model else basic
