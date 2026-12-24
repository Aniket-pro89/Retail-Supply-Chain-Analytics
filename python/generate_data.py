"""
generate_data.py
================================================================
Synthetic data generator for the Retail Supply Chain Analytics project.

Creates 9 referentially-consistent CSV tables in ../data/raw/ that
resemble the operational export of a mid-sized Indian retail company
("BharatMart Retail Pvt. Ltd."). Currency is INR (Rupees).

Design goals
------------
* Reproducible  -> fixed random seed, deterministic output.
* Realistic     -> festive-season demand spikes, discounts, delays,
                   returns, profit margins, reorder logic.
* Referential   -> every foreign key resolves to a real parent row.

Run:
    python generate_data.py
================================================================
"""

from pathlib import Path
from datetime import date, timedelta

import numpy as np
import pandas as pd

# ----------------------------------------------------------------
# 0. Configuration
# ----------------------------------------------------------------
SEED = 42
rng = np.random.default_rng(SEED)

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

START_DATE = date(2023, 1, 1)
END_DATE = date(2025, 6, 30)          # ~2.5 years of history
N_CUSTOMERS = 300
N_ORDERS = 3200                        # order headers (lines will be more)
RETURN_RATE = 0.07                     # ~7% of order lines returned

# Geography: Indian cities mapped to sales regions
CITY_REGION = {
    "Mumbai": "West", "Pune": "West", "Ahmedabad": "West", "Surat": "West",
    "Delhi": "North", "Jaipur": "North", "Lucknow": "North", "Chandigarh": "North",
    "Bangalore": "South", "Chennai": "South", "Hyderabad": "South", "Kochi": "South",
    "Kolkata": "East", "Patna": "East", "Bhubaneswar": "East", "Guwahati": "East",
    "Nagpur": "Central", "Bhopal": "Central", "Raipur": "Central", "Indore": "Central",
}
CITIES = list(CITY_REGION.keys())


def pick(seq, size=None, p=None):
    """Thin wrapper around rng.choice for readability."""
    return rng.choice(seq, size=size, p=p)


def rand_dates(start, end, size, festive=False):
    """Random dates in [start, end], weighted to spike in Oct-Dec (festive)."""
    span = (end - start).days
    # Base uniform draw
    offsets = rng.integers(0, span + 1, size=size)
    dates = [start + timedelta(days=int(o)) for o in offsets]
    # Festive boost: duplicate a share of records into Oct-Dec of each year
    boost_idx = rng.random(size) < 0.18 if festive else np.zeros(size, dtype=bool)
    for i in np.where(boost_idx)[0]:
        candidates = [start + timedelta(days=j) for j in range(span+1) if (start + timedelta(days=j)).month >= 10]
        if candidates:
            dates[i] = pick(candidates)
    return dates


# ----------------------------------------------------------------
# 1. Suppliers  (parent of Products)
# ----------------------------------------------------------------
supplier_names = [
    "Aster Demo Supply", "Birch Demo Trading", "Cedar Demo Wholesale",
    "Dune Demo Logistics", "Elm Demo Sourcing", "Fern Demo Merchants",
    "Grove Demo Trade", "Harbor Demo Supply",
]
suppliers = pd.DataFrame({
    "supplier_id": [f"SUP{100+i}" for i in range(len(supplier_names))],
    "supplier_name": supplier_names,
    "contact_email": [n.lower().replace(" ", ".") + "@example.invalid" for n in supplier_names],
    "city": pick(CITIES, len(supplier_names)),
    "rating": np.round(rng.uniform(3.0, 5.0, len(supplier_names)), 1),
    "lead_time_days": rng.integers(2, 15, len(supplier_names)),
})
suppliers["region"] = suppliers["city"].map(CITY_REGION)

# ----------------------------------------------------------------
# 2. Products  (child of Suppliers)
# ----------------------------------------------------------------
catalog = {
    "Electronics": ["Smartphone", "Laptop", "Headphones", "Smartwatch", "Tablet", "Power Bank", "Bluetooth Speaker"],
    "Furniture":   ["Office Chair", "Study Table", "Bookshelf", "Sofa", "Bed Frame"],
    "Office Supplies": ["Printer Paper", "Ballpoint Pens", "Stapler", "Notebook", "Whiteboard"],
    "Apparel":     ["T-Shirt", "Jeans", "Formal Shirt", "Kurta", "Sneakers"],
    "Home & Kitchen": ["Mixer Grinder", "Cookware Set", "Water Bottle", "Bedsheet", "LED Bulb"],
    "Grocery":     ["Basmati Rice 5kg", "Cooking Oil 1L", "Tea Powder 500g", "Wheat Flour 10kg", "Sugar 5kg"],
}
# Illustrative wholesale cost bands in INR per listed pack/item; not market quotes.
cost_bands = {
 "Smartphone": (7000, 24000), "Laptop": (24000, 52000), "Headphones": (350, 1800),
 "Smartwatch": (800, 3500), "Tablet": (7000, 18000), "Power Bank": (350, 1200),
 "Bluetooth Speaker": (400, 2000), "Office Chair": (1500, 4500),
 "Study Table": (1800, 5000), "Bookshelf": (1200, 3500), "Sofa": (8000, 22000),
 "Bed Frame": (5000, 15000), "Printer Paper": (150, 300), "Ballpoint Pens": (20, 100),
 "Stapler": (50, 160), "Notebook": (30, 100), "Whiteboard": (300, 1000),
 "T-Shirt": (140, 450), "Jeans": (400, 1100), "Formal Shirt": (300, 800),
 "Kurta": (250, 700), "Sneakers": (450, 1600), "Mixer Grinder": (1200, 3200),
 "Cookware Set": (600, 1800), "Water Bottle": (80, 400), "Bedsheet": (250, 700),
 "LED Bulb": (45, 130), "Basmati Rice 5kg": (230, 460), "Cooking Oil 1L": (85, 155),
 "Tea Powder 500g": (120, 280), "Wheat Flour 10kg": (260, 450), "Sugar 5kg": (160, 240)
}
prod_rows = []
pid = 0
for category, items in catalog.items():
    for name in items:
        pid += 1
        cost = float(np.round(rng.uniform(*cost_bands[name]), 2))
        margin = rng.uniform(0.12, 0.45)           # 12%-45% markup
        price = float(np.round(cost * (1 + margin), 2))
        prod_rows.append({
            "product_id": f"PRD{1000+pid}",
            "product_name": name,
            "category": category,
            "subcategory": name.split()[0],
            "supplier_id": pick(suppliers["supplier_id"]),
            "unit_cost": cost,
            "unit_price": price,
        })
products = pd.DataFrame(prod_rows)

# ----------------------------------------------------------------
# 3. Warehouses
# ----------------------------------------------------------------
wh_cities = ["Mumbai", "Delhi", "Bangalore", "Kolkata", "Hyderabad", "Nagpur"]
warehouses = pd.DataFrame({
    "warehouse_id": [f"WH{10+i}" for i in range(len(wh_cities))],
    "warehouse_name": [f"{c} Fulfillment Center" for c in wh_cities],
    "city": wh_cities,
    "region": [CITY_REGION[c] for c in wh_cities],
    "capacity_units": rng.integers(1800, 3500, len(wh_cities)),
})

# ----------------------------------------------------------------
# 4. Employees
# ----------------------------------------------------------------
first = ["Amit", "Priya", "Rahul", "Sneha", "Vikram", "Anjali", "Rohan", "Kavya",
         "Arjun", "Meera", "Karan", "Divya", "Suresh", "Neha", "Manish", "Pooja",
         "Deepak", "Ritu", "Sanjay", "Isha", "Nikhil", "Tara", "Gaurav", "Simran", "Aditya"]
last = ["Sharma", "Verma", "Iyer", "Nair", "Gupta", "Reddy", "Patel", "Singh",
        "Rao", "Das", "Menon", "Joshi", "Kulkarni", "Bose", "Malhotra"]
roles = ["Sales Executive", "Sales Manager", "Warehouse Manager", "Logistics Coordinator"]
employees = pd.DataFrame({
    "employee_id": [f"EMP{200+i}" for i in range(len(first))],
    "employee_name": [f"{f} {pick(last)}" for f in first],
    "role": pick(roles, len(first), p=[0.5, 0.2, 0.15, 0.15]),
    "region": pick(sorted(set(CITY_REGION.values())), len(first)),
    "hire_date": rand_dates(date(2019, 1, 1), date(2024, 6, 1), len(first)),
})

# ----------------------------------------------------------------
# 5. Customers
# ----------------------------------------------------------------
segments = ["Consumer", "Corporate", "Small Business"]
cust_city = pick(CITIES, N_CUSTOMERS)
customers = pd.DataFrame({
    "customer_id": [f"CUST{5000+i}" for i in range(N_CUSTOMERS)],
    "customer_name": [f"{pick(first)} {pick(last)}" for _ in range(N_CUSTOMERS)],
    "segment": pick(segments, N_CUSTOMERS, p=[0.6, 0.25, 0.15]),
    "city": cust_city,
    "region": [CITY_REGION[c] for c in cust_city],
    "signup_date": rand_dates(date(2021, 1, 1), date(2025, 1, 1), N_CUSTOMERS),
})

# ----------------------------------------------------------------
# 6. Inventory  (product x warehouse grid)
# ----------------------------------------------------------------
# ----------------------------------------------------------------
# 7. Orders  (line-item grain: one row per product per order)
# ----------------------------------------------------------------
order_dates = rand_dates(START_DATE, END_DATE, N_ORDERS, festive=True)
statuses = ["Completed", "Cancelled", "Pending"]
order_rows = []
line_counter = 0
# Fixed synthetic customer propensity, not learned from actual consumers.
propensity = pd.Series(rng.lognormal(0, .55, len(customers)), index=customers.index)
category_weights = {
 "Consumer": {"Grocery": 3, "Apparel": 2, "Home & Kitchen": 2},
 "Corporate": {"Electronics": 2, "Office Supplies": 4, "Furniture": 3},
 "Small Business": {"Office Supplies": 3, "Grocery": 2, "Electronics": 2}
}
for i in range(N_ORDERS):
    order_id = f"ORD{100000+i}"
    o_date = order_dates[i]
    eligible = customers[customers.signup_date <= o_date]
    weights = propensity.loc[eligible.index]
    cust = eligible.loc[pick(eligible.index, p=weights / weights.sum())]
    staff = employees[(employees.hire_date <= o_date) & employees.role.str.startswith("Sales")]
    local_staff = staff[staff.region == cust.region]
    emp = pick((local_staff if not local_staff.empty else staff).employee_id)
    wh_weights = np.where(warehouses.region == cust.region, 8., 1.)
    wh = pick(warehouses.warehouse_id, p=wh_weights / wh_weights.sum())
    status = pick(statuses, p=[0.88, 0.07, 0.05]) if o_date >= END_DATE-timedelta(days=7) else pick(statuses[:2], p=[.93,.07])
    n_lines = int(rng.integers(1, 5))                 # 1-4 products per order
    weights = products.category.map(category_weights[cust.segment]).fillna(1.).to_numpy()
    line_products = products.loc[rng.choice(products.index, size=n_lines, replace=False, p=weights/weights.sum())]
    for _, pr in line_products.iterrows():
        line_counter += 1
        qty = int(rng.integers(1, 3 if cust.segment == "Consumer" else 7))
        discount = float(pick([0, 0, 0, 0.05, 0.10, 0.15, 0.20]))
        order_rows.append({
            "order_line_id": f"OL{500000+line_counter}",
            "order_id": order_id,
            "customer_id": cust["customer_id"],
            "employee_id": emp,
            "product_id": pr["product_id"],
            "warehouse_id": wh,
            "order_date": o_date,
            "quantity": qty,
            "unit_price": pr["unit_price"],
            "discount": discount,
            "region": cust["region"],
            "order_status": status,
        })
orders = pd.DataFrame(order_rows)
# Derived money columns (kept in raw as a real ERP export would)
# Integer paise arithmetic, positive half-up rounding matches PostgreSQL NUMERIC.
gross_paise = orders.quantity * (orders.unit_price * 100).round().astype("int64")
discount_pct = (orders.discount * 100).round().astype("int64")
orders["gross_amount"] = gross_paise / 100
orders["net_amount"] = ((gross_paise * (100-discount_pct) + 50) // 100) / 100
# Dated illustrative stock snapshot: demand-derived reorder target, not real stock history.
recent = orders[(orders.order_status == "Completed") & (orders.order_date >= END_DATE-timedelta(days=29))]
demand = recent.groupby(["product_id","warehouse_id"]).quantity.sum()
inv_rows = []
for pr in products.itertuples():
    for w in warehouses.itertuples():
        reorder = max(3, int(demand.get((pr.product_id,w.warehouse_id),0)/2)+3)
        inv_rows.append(dict(product_id=pr.product_id, warehouse_id=w.warehouse_id,
            stock_on_hand=int(rng.integers(0, max(5, reorder*5))),
            reorder_level=reorder, safety_stock=max(1,reorder//2),
            last_restock_date=END_DATE-timedelta(days=int(rng.integers(0,60)))))
inventory = pd.DataFrame(inv_rows)
# Capacity uses stock units, not floor area, weight or cubic space.
for w in warehouses.itertuples():
    stock = inventory.loc[inventory.warehouse_id == w.warehouse_id,"stock_on_hand"].sum()
    warehouses.loc[warehouses.warehouse_id == w.warehouse_id,"capacity_units"] = int(max(w.capacity_units, stock*1.3))

# ----------------------------------------------------------------
# 8. Shipping  (one row per ORDER header)
# ----------------------------------------------------------------
order_headers = orders.drop_duplicates("order_id")[["order_id", "order_date", "order_status", "region", "warehouse_id"]]
carriers = ["Carrier A (simulated)", "Carrier B (simulated)", "Carrier C (simulated)", "Carrier D (simulated)", "Carrier E (simulated)"]
ship_modes = ["Standard", "Express", "Same-Day"]
ship_rows = []
for _, o in order_headers.iterrows():
    mode = pick(ship_modes, p=[0.6, 0.32, 0.08])
    promised = {"Standard": 6, "Express": 3, "Same-Day": 1}[mode]
    # Actual delivery days vary around the promise (delays happen)
    carrier = pick(carriers)
    route_local = warehouses.set_index("warehouse_id").loc[o.warehouse_id,"region"] == o.region
    actual = max(1, int(rng.normal(promised + (.1 if route_local else 1.2) + carriers.index(carrier)*.15, 1.8)))
    ship_date = o["order_date"] + timedelta(days=int(rng.integers(0, 3)))
    delivered = ship_date + timedelta(days=actual)
    if o["order_status"] == "Cancelled":
        ship_status = "Cancelled"
    elif o["order_status"] == "Pending":
        ship_status = "In Transit"
    else:
        ship_status = "Delivered"
    ship_rows.append({
        "shipping_id": f"SHP{700000 + len(ship_rows)}",
        "order_id": o["order_id"],
        "carrier": carrier,
        "ship_mode": mode,
        "ship_date": ship_date if ship_status != "Cancelled" else pd.NaT,
        "delivery_date": delivered if ship_status == "Delivered" else pd.NaT,
        "promised_days": promised,
        "actual_days": actual if ship_status == "Delivered" else np.nan,
        "on_time": (actual <= promised) if ship_status == "Delivered" else np.nan,
        "shipping_cost": round(float({"Standard": 40, "Express": 90, "Same-Day": 160}[mode]
                                     + rng.uniform(-10, 25)), 2) if ship_status != "Cancelled" else 0,
        "ship_status": ship_status,
    })
shipping = pd.DataFrame(ship_rows)
shipping["actual_days"] = shipping["actual_days"].astype("Int64")

# ----------------------------------------------------------------
# 9. Returns  (subset of completed order lines)
# ----------------------------------------------------------------
completed = orders[orders["order_status"] == "Completed"]
n_returns = int(len(completed) * RETURN_RATE)
shipment_by_order = shipping.set_index("order_id")
# Late shipments are deliberately given higher sampling weight; this is seeded
# behavior, NOT an empirical causal result.
return_weights = completed.order_id.map(shipment_by_order.on_time).map({True: 1., False: 1.6})
returned = completed.loc[rng.choice(completed.index, n_returns, replace=False, p=return_weights/return_weights.sum())]
def return_reason(order_id):
    options = reasons if not shipment_by_order.loc[order_id,"on_time"] else [r for r in reasons if r != "Late Delivery"]
    return pick(options)
reasons = ["Damaged", "Wrong Item", "Late Delivery", "Changed Mind", "Defective", "Size Issue"]
returns = pd.DataFrame({
    "return_id": [f"RET{800000+i}" for i in range(n_returns)],
    "order_line_id": returned["order_line_id"].values,
    "order_id": returned["order_id"].values,
    "product_id": returned["product_id"].values,
    "return_date": [shipment_by_order.loc[oid,"delivery_date"] + timedelta(days=int(rng.integers(1, 20)))
                    for oid in returned.order_id],
    "reason": [return_reason(oid) for oid in returned.order_id],
    "refund_amount": returned["net_amount"].values,
})

# ----------------------------------------------------------------
# 10. Write everything to CSV
# ----------------------------------------------------------------
# Public demo labels are not person names and cannot identify actual people.
customers["customer_name"] = [f"Demo Customer {i+1:03d}" for i in range(len(customers))]
employees["employee_name"] = [f"Demo Employee {i+1:02d}" for i in range(len(employees))]
tables = {
    "customers": customers, "products": products, "suppliers": suppliers,
    "warehouses": warehouses, "employees": employees, "inventory": inventory,
    "orders": orders, "shipping": shipping, "returns": returns,
}
for name, df in tables.items():
    out = RAW_DIR / f"{name}.csv"
    df.to_csv(out, index=False)
    print(f"  {name:12s} -> {len(df):6,d} rows  ({out.name})")

print(f"\nAll raw tables written to: {RAW_DIR}")
