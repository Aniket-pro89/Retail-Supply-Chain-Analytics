"""Validated, grain-aware calculations for the BharatMart interactive dashboard.

The source CSVs stay read-only. Sales are order-line-grained, shipments are
order-grained, and inventory is a product/warehouse *snapshot* (not history).
"""
from pathlib import Path
import math
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'python'))
from validate_data import assert_valid
import pandas as pd

FILES = {
    "employees": "employees_clean.csv", "orders": "orders_clean.csv", "products": "products_clean.csv",
    "suppliers": "suppliers_clean.csv", "customers": "customers_clean.csv",
    "warehouses": "warehouses_clean.csv", "inventory": "inventory_clean.csv",
    "shipping": "shipping_clean.csv", "returns": "returns_clean.csv",
}
REQUIRED = {
    "employees": {"employee_id", "hire_date"},
    "orders": {"employee_id", "unit_price", "discount", "order_line_id", "order_id", "order_date", "customer_id", "product_id", "warehouse_id", "region", "quantity", "net_amount", "gross_amount", "order_status"},
    "products": {"product_id", "product_name", "category", "supplier_id", "unit_cost", "unit_price"},
    "suppliers": {"supplier_id", "supplier_name", "rating", "lead_time_days"},
    "customers": {"customer_id", "customer_name", "segment", "signup_date"},
    "warehouses": {"warehouse_id", "warehouse_name", "region", "capacity_units"},
    "inventory": {"product_id", "warehouse_id", "stock_on_hand", "reorder_level", "safety_stock", "last_restock_date"},
    "shipping": {"shipping_id", "ship_date", "delivery_date", "order_id", "carrier", "ship_mode", "ship_status", "on_time", "actual_days", "promised_days", "shipping_cost"},
    "returns": {"return_id", "return_date", "product_id", "order_id", "order_line_id", "reason", "refund_amount"},
}


def _unique(frame, cols, name):
    if frame.duplicated(cols).any():
        raise ValueError(f"{name} has duplicated key(s): {', '.join(cols)}")


def load_model(folder: Path) -> dict[str, pd.DataFrame]:
    """Load and validate committed processed data; never synthesize KPI inputs."""
    folder = Path(folder)
    raw = {}
    for name, filename in FILES.items():
        path = folder / filename
        if not path.is_file():
            raise FileNotFoundError(f"Missing {path}; run the cleaning pipeline first.")
        frame = pd.read_csv(path)
        missing = REQUIRED[name] - set(frame.columns)
        if missing:
            raise ValueError(f"{filename}: missing columns {sorted(missing)}")
        raw[name] = frame

    for name, col in (("employees", "employee_id"), ("orders", "order_line_id"), ("products", "product_id"),
                      ("suppliers", "supplier_id"), ("customers", "customer_id"),
                      ("warehouses", "warehouse_id"), ("shipping", "order_id"),
                      ("returns", "return_id")):
        _unique(raw[name], [col], name)
    _unique(raw["inventory"], ["product_id", "warehouse_id"], "inventory")
    if (raw["orders"].groupby("order_id")["order_status"].nunique() > 1).any():
        raise ValueError("Conflicting order statuses within the same order_id")

    raw["business_checks"] = assert_valid(raw)

    for name, cols in {
        "orders": ["quantity", "net_amount", "gross_amount"],
        "products": ["unit_cost"],
        "inventory": ["stock_on_hand", "reorder_level", "safety_stock"],
        "warehouses": ["capacity_units"],
        "shipping": ["actual_days", "promised_days", "shipping_cost"],
        "returns": ["refund_amount"],
        "suppliers": ["rating", "lead_time_days"],
    }.items():
        for col in cols:
            raw[name][col] = pd.to_numeric(raw[name][col], errors="raise")
    raw["orders"]["order_date"] = pd.to_datetime(raw["orders"]["order_date"], errors="raise")
    raw["shipping"]["on_time"] = (raw["shipping"]["on_time"].astype("string")
                                     .str.lower().map({"true": True, "false": False, "1": True, "0": False}))
    if "delivery_date" in raw["shipping"]:
        raw["shipping"]["delivery_date"] = pd.to_datetime(raw["shipping"]["delivery_date"], errors="coerce")

    products = raw["products"].merge(
        raw["suppliers"][["supplier_id", "supplier_name", "rating", "lead_time_days"]],
        on="supplier_id", how="left", validate="many_to_one")
    sales = (raw["orders"]
             .merge(products[["product_id", "product_name", "category", "supplier_id", "supplier_name", "unit_cost"]],
                    on="product_id", how="left", validate="many_to_one")
             .merge(raw["customers"][["customer_id", "customer_name", "segment"]],
                    on="customer_id", how="left", validate="many_to_one")
             .merge(raw["warehouses"][["warehouse_id", "warehouse_name"]],
                    on="warehouse_id", how="left", validate="many_to_one"))
    if sales[["product_name", "customer_name", "warehouse_name", "supplier_name", "unit_cost"]].isna().any().any():
        raise ValueError("Orders contain orphan product/customer/warehouse/supplier IDs")
    sales["cost_amount"] = sales["quantity"] * sales["unit_cost"]
    sales["gross_profit"] = sales["net_amount"] - sales["cost_amount"]

    inventory = (raw["inventory"]
                 .merge(products[["product_id", "product_name", "category", "supplier_name", "unit_cost"]],
                        on="product_id", how="left", validate="many_to_one")
                 .merge(raw["warehouses"][["warehouse_id", "warehouse_name", "region", "capacity_units"]]
                        .rename(columns={"region": "warehouse_region"}),
                        on="warehouse_id", how="left", validate="many_to_one"))
    if inventory[["product_name", "warehouse_name", "supplier_name", "unit_cost"]].isna().any().any():
        raise ValueError("Inventory contains orphan product/warehouse/supplier IDs")
    inventory["stock_value"] = inventory["stock_on_hand"] * inventory["unit_cost"]
    inventory["needs_reorder"] = inventory["stock_on_hand"] <= inventory["reorder_level"]
    inventory["below_safety"] = inventory["stock_on_hand"] < inventory["safety_stock"]
    return {**raw, "sales": sales, "inventory_model": inventory}


def filtered(model: dict, *, start, end, regions=(), categories=(), segments=(),
             suppliers=(), warehouses=()) -> dict:
    """Apply order-date cohort filters without multiplying one-row-per-order facts."""
    s = model["sales"]
    s = s.loc[(s["order_status"] == "Completed") &
              (s["order_date"].between(pd.Timestamp(start), pd.Timestamp(end)))].copy()
    if regions: s = s[s["region"].isin(regions)]
    if categories: s = s[s["category"].isin(categories)]
    if segments: s = s[s["segment"].isin(segments)]
    if suppliers: s = s[s["supplier_name"].isin(suppliers)]
    if warehouses: s = s[s["warehouse_id"].isin(warehouses)]

    inventory = model["inventory_model"]
    if regions: inventory = inventory[inventory["warehouse_region"].isin(regions)]
    if warehouses: inventory = inventory[inventory["warehouse_id"].isin(warehouses)]
    # Facility utilization is all-product stock / full facility capacity: it must
    # not change when a product category or supplier is selected.
    facility = inventory.copy()
    if categories: inventory = inventory[inventory["category"].isin(categories)]
    if suppliers: inventory = inventory[inventory["supplier_name"].isin(suppliers)]

    orders = s[["order_id", "order_date", "warehouse_id"]].drop_duplicates("order_id")
    shipping = model["shipping"].merge(orders, on="order_id", how="inner", validate="one_to_one")
    delivered = shipping[shipping["ship_status"] == "Delivered"].copy()
    returns = model["returns"].merge(
        s[["order_line_id", "order_id", "order_date", "category", "product_name", "net_amount"]],
        on="order_line_id", how="inner", validate="many_to_one", suffixes=("", "_sale"))
    return {"sales": s, "inventory": inventory, "facility": facility,
            "shipping": shipping, "delivered": delivered, "returns": returns}


def headline(f: dict) -> dict:
    sales, delivered, returns = f["sales"], f["delivered"], f["returns"]
    revenue = float(sales["net_amount"].sum())
    profit = float(sales["gross_profit"].sum())
    orders = int(sales["order_id"].nunique())
    delivery_known = delivered["on_time"].dropna()
    return {
        "revenue": revenue, "profit": profit, "margin": safe_div(profit, revenue),
        "orders": orders, "aov": safe_div(revenue, orders),
        "discounts": float(sales["gross_amount"].sum() - revenue),
        "refunds": float(returns["refund_amount"].sum()),
        "refund_share": safe_div(float(returns["refund_amount"].sum()), revenue),
        "returned_lines": int(returns["order_line_id"].nunique()),
        "return_rate": safe_div(returns["order_line_id"].nunique(), len(sales)),
        "on_time": safe_div(int(delivery_known.sum()), len(delivery_known)),
        "delivered": len(delivered),
    }


def safe_div(num, den):
    return float(num / den) if den and not pd.isna(den) else float("nan")


def abc_products(sales: pd.DataFrame) -> pd.DataFrame:
    """Context-dependent ABC using *preceding* cumulative share (no lost top SKU)."""
    if sales.empty:
        return pd.DataFrame(columns=["product_id", "revenue", "share", "cum_share", "abc"])
    product = (sales.groupby("product_id", as_index=False)["net_amount"].sum()
               .rename(columns={"net_amount": "revenue"})
               .sort_values(["revenue", "product_id"], ascending=[False, True]))
    total = product["revenue"].sum()
    product["share"] = product["revenue"] / total if total > 0 else 0.0
    product["cum_share"] = product["share"].cumsum()
    cents = (product["revenue"] * 100).round().astype("int64")
    previous = cents.cumsum() - cents
    total_cents = int(cents.sum())
    product["abc"] = previous.map(lambda x: "A" if 100*x < 70*total_cents else ("B" if 100*x < 90*total_cents else "C"))
    return product


def customer_metrics(sales: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    if sales.empty:
        return pd.DataFrame(), {"active": 0, "repeat_rate": float("nan"),
                                "top20_share": float("nan"), "avg_value": float("nan")}
    c = (sales.groupby("customer_id", as_index=False)
         .agg(customer_name=("customer_name", "first"), segment=("segment", "first"),
              region=("region", "first"), revenue=("net_amount", "sum"),
              orders=("order_id", "nunique"), last_order=("order_date", "max"))
         .sort_values("revenue", ascending=False))
    top = math.ceil(.2 * len(c))
    return c, {"active": len(c), "repeat_rate": (c["orders"] > 1).mean(),
               "top20_share": safe_div(c.head(top)["revenue"].sum(), c["revenue"].sum()),
               "avg_value": c["revenue"].mean()}
