"""Business invariants for the synthetic retail dataset (not a real-world certification)."""
from pathlib import Path
import pandas as pd

SNAPSHOT_DATE = "2025-06-30"
KEYS = {"customers":["customer_id"], "employees":["employee_id"], "products":["product_id"],
        "suppliers":["supplier_id"], "warehouses":["warehouse_id"], "orders":["order_line_id"],
        "shipping":["shipping_id"], "returns":["return_id"], "inventory":["product_id","warehouse_id"]}

def checks(t):
    out = []
    def check(name, bad, count):
        out.append((name, not bool(bad), int(count)))
    for name, cols in KEYS.items():
        d=t[name]
        check(f"{name}: key unique and non-null", d[cols].isna().any().any() or d.duplicated(cols).any(),len(d))
    o,s,r,i = (t[k] for k in ["orders","shipping","returns","inventory"])
    for child,col,parent in [("orders","customer_id","customers"),("orders","employee_id","employees"),
        ("orders","product_id","products"),("orders","warehouse_id","warehouses"),("products","supplier_id","suppliers"),
        ("inventory","warehouse_id","warehouses"),("inventory","product_id","products"),
        ("shipping","order_id","orders"),("returns","order_line_id","orders")]:
        check(f"{child}.{col}: foreign key",~t[child][col].isin(t[parent][col]).all(),len(t[child]))
    h=o.drop_duplicates("order_id").set_index("order_id")
    check("Order header attributes consistent",o.groupby("order_id")[["order_date","customer_id","employee_id","warehouse_id","region","order_status"]].nunique(dropna=False).gt(1).any().any(),len(o))
    check("Exactly one shipment per order",s.order_id.duplicated().any() or set(s.order_id)!=set(h.index),len(s))
    def date(col): return pd.to_datetime(col,errors="raise")
    customer=o.customer_id.map(t["customers"].set_index("customer_id").signup_date)
    staff=o.employee_id.map(t["employees"].set_index("employee_id").hire_date)
    check("Orders not before customer signup", (~date(o.order_date).ge(date(customer))).any(),len(o))
    check("Orders not before employee hire", (~date(o.order_date).ge(date(staff))).any(),len(o))
    order_date=s.order_id.map(h.order_date)
    status=s.order_id.map(h.order_status)
    ship=date(s.ship_date); delivery=date(s.delivery_date)
    delivered=s.ship_status.eq("Delivered"); cancelled=s.ship_status.eq("Cancelled")
    check("Shipping status matches order",~s.ship_status.eq(status.map({"Completed":"Delivered","Pending":"In Transit","Cancelled":"Cancelled"})).all(),len(s))
    check("Shipping chronology", (~ship[~cancelled].ge(date(order_date)[~cancelled])).any() or ship[cancelled].notna().any() or (~delivery[delivered].ge(ship[delivered])).any(),len(s))
    actual=(delivery-ship).dt.days
    known=s.on_time.astype("string").str.lower().map({"true":True,"false":False,"1":True,"0":False})
    check("Delivered dates, transit duration and SLA agree", (actual[delivered].ne(s.actual_days[delivered]).any() or known[delivered].isna().any() or known[delivered].ne(actual[delivered].le(s.promised_days[delivered])).any()),len(s))
    check("Undelivered rows have no outcome",s.loc[~delivered,["delivery_date","actual_days","on_time"]].notna().any().any(),len(s))
    ol=o.set_index("order_line_id"); ships=s.set_index("order_id")
    check("Return links match original completed line",~(r.order_id.eq(r.order_line_id.map(ol.order_id)) & r.product_id.eq(r.order_line_id.map(ol.product_id)) & r.order_line_id.map(ol.order_status).eq("Completed")).all(),len(r))
    check("Returns occur after delivery",~date(r.return_date).gt(date(r.order_id.map(ships.delivery_date))).all(),len(r))
    late=r.reason.eq("Late Delivery")
    check("Late-delivery returns correspond to late shipments",~r.loc[late,"order_id"].map(ships.on_time).astype("string").str.lower().eq("false").all(),int(late.sum()))
    check("At most one full-line refund; refund equals net line value",r.order_line_id.duplicated().any() or ~r.refund_amount.round(2).eq(r.order_line_id.map(ol.net_amount).round(2)).all(),len(r))
    price=t["products"]
    check("Positive costs/prices; grocery prices within simulated pack range", (price.unit_cost.le(0)|price.unit_price.lt(price.unit_cost)).any() or price.loc[price.category.eq("Grocery"),"unit_price"].gt(1000).any(),len(price))
    check("Quantity positive; discount bounded",o.quantity.le(0).any() or ~o.discount.between(0,1).all(),len(o))
    cents=o.quantity*(o.unit_price*100).round().astype("int64")
    expected=(cents*(100-(o.discount*100).round().astype("int64"))+50)//100
    check("Order amounts reconcile to integer paise",~((o.gross_amount*100).round().eq(cents)&(o.net_amount*100).round().eq(expected)).all(),len(o))
    capacity=t["warehouses"].set_index("warehouse_id").capacity_units
    check("Snapshot stock within facility capacity",i.groupby("warehouse_id").stock_on_hand.sum().gt(capacity).any() or i.stock_on_hand.lt(0).any(),len(i))
    check("Restock dates precede or equal snapshot",~date(i.last_restock_date).le(pd.Timestamp(SNAPSHOT_DATE)).all(),len(i))
    return pd.DataFrame(out,columns=["Validation rule","Passed","Records checked"])

def assert_valid(t):
    result=checks(t)
    if not result.Passed.all():
        raise ValueError(result.loc[~result.Passed].to_string(index=False))
    return result

if __name__=="__main__":
    root=Path(__file__).resolve().parents[1]
    print(assert_valid({name:pd.read_csv(root/"data"/"raw"/f"{name}.csv") for name in KEYS}).to_string(index=False))
