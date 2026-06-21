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


def rand_dates(start, end, size):
    """Random dates in [start, end], weighted to spike in Oct-Dec (festive)."""
    span = (end - start).days
    # Base uniform draw
    offsets = rng.integers(0, span + 1, size=size)
    dates = [start + timedelta(days=int(o)) for o in offsets]
    # Festive boost: duplicate a share of records into Oct-Dec of each year
    boost_idx = rng.random(size) < 0.18
    for i in np.where(boost_idx)[0]:
        yr = pick([2023, 2024])
        dates[i] = date(int(yr), int(pick([10, 11, 12])), int(rng.integers(1, 28)))
    return dates


# ----------------------------------------------------------------
# 1. Suppliers  (parent of Products)
# ----------------------------------------------------------------
supplier_names = [
    "Reliance Distributors", "Tata Supply Co", "Godrej Wholesale",
    "Adani Logistics Traders", "Bajaj Sourcing", "Mahindra Merchants",
    "Wipro Trade Links", "Havells Suppliers",
]
suppliers = pd.DataFrame({
    "supplier_id": [f"SUP{100+i}" for i in range(len(supplier_names))],
    "supplier_name": supplier_names,
    "contact_email": [n.lower().replace(" ", ".") + "@vendor.in" for n in supplier_names],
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
prod_rows = []
pid = 0
for category, items in catalog.items():
    for name in items:
        pid += 1
        cost = float(np.round(rng.uniform(50, 45000), 2))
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
    "capacity_units": rng.integers(50000, 200000, len(wh_cities)),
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
    "region": pick(list(set(CITY_REGION.values())), len(first)),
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
inv_rows = []
for _, p in products.iterrows():
    for _, w in warehouses.iterrows():
        reorder = int(rng.integers(20, 100))
        inv_rows.append({
            "product_id": p["product_id"],
            "warehouse_id": w["warehouse_id"],
            "stock_on_hand": int(rng.integers(0, 500)),
            "reorder_level": reorder,
            "safety_stock": int(reorder * 0.5),
            "last_restock_date": rand_dates(date(2025, 1, 1), date(2025, 6, 30), 1)[0],
        })
inventory = pd.DataFrame(inv_rows)

# ----------------------------------------------------------------
# 7. Orders  (line-item grain: one row per product per order)
# ----------------------------------------------------------------
order_dates = rand_dates(START_DATE, END_DATE, N_ORDERS)
statuses = ["Completed", "Cancelled", "Pending"]
order_rows = []
line_counter = 0
for i in range(N_ORDERS):
    order_id = f"ORD{100000+i}"
    cust = customers.sample(1, random_state=int(rng.integers(0, 1e9))).iloc[0]
    emp = pick(employees["employee_id"])
    wh = pick(warehouses["warehouse_id"])
    o_date = order_dates[i]
    status = pick(statuses, p=[0.88, 0.07, 0.05])
    n_lines = int(rng.integers(1, 5))                 # 1-4 products per order
    line_products = products.sample(n_lines, random_state=int(rng.integers(0, 1e9)))
    for _, pr in line_products.iterrows():
        line_counter += 1
        qty = int(rng.integers(1, 11))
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
orders["gross_amount"] = (orders["quantity"] * orders["unit_price"]).round(2)
orders["net_amount"] = (orders["gross_amount"] * (1 - orders["discount"])).round(2)

# ----------------------------------------------------------------
# 8. Shipping  (one row per ORDER header)
# ----------------------------------------------------------------
order_headers = orders.drop_duplicates("order_id")[["order_id", "order_date", "order_status"]]
carriers = ["BlueDart", "Delhivery", "DTDC", "Ekart", "India Post"]
ship_modes = ["Standard", "Express", "Same-Day"]
ship_rows = []
for _, o in order_headers.iterrows():
    mode = pick(ship_modes, p=[0.6, 0.32, 0.08])
    promised = {"Standard": 6, "Express": 3, "Same-Day": 1}[mode]
    # Actual delivery days vary around the promise (delays happen)
    actual = max(1, int(rng.normal(promised + 0.6, 1.8)))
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
        "carrier": pick(carriers),
        "ship_mode": mode,
        "ship_date": ship_date,
        "delivery_date": delivered if ship_status == "Delivered" else pd.NaT,
        "promised_days": promised,
        "actual_days": actual if ship_status == "Delivered" else np.nan,
        "on_time": (actual <= promised) if ship_status == "Delivered" else np.nan,
        "shipping_cost": round(float({"Standard": 40, "Express": 90, "Same-Day": 160}[mode]
                                     + rng.uniform(-10, 25)), 2),
        "ship_status": ship_status,
    })
shipping = pd.DataFrame(ship_rows)

# ----------------------------------------------------------------
# 9. Returns  (subset of completed order lines)
# ----------------------------------------------------------------
completed = orders[orders["order_status"] == "Completed"]
n_returns = int(len(completed) * RETURN_RATE)
returned = completed.sample(n_returns, random_state=SEED)
reasons = ["Damaged", "Wrong Item", "Late Delivery", "Changed Mind", "Defective", "Size Issue"]
returns = pd.DataFrame({
    "return_id": [f"RET{800000+i}" for i in range(n_returns)],
    "order_line_id": returned["order_line_id"].values,
    "order_id": returned["order_id"].values,
    "product_id": returned["product_id"].values,
    "return_date": [d + timedelta(days=int(rng.integers(1, 20)))
                    for d in returned["order_date"].values],
    "reason": pick(reasons, n_returns, p=[0.2, 0.15, 0.15, 0.2, 0.2, 0.1]),
    "refund_amount": returned["net_amount"].values,
})

# ----------------------------------------------------------------
# 10. Write everything to CSV
# ----------------------------------------------------------------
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
