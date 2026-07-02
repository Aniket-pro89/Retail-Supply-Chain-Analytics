"""Generate high-fidelity Power BI-style dashboard mockups (PNG) from real data."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent   # repo root (portable)
P = ROOT / "data" / "processed"
OUT = ROOT / "dashboard_images"; OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#1f2a44"; BLUE = "#2e6fdb"; TEAL = "#17a2a2"; ORANGE = "#f39c12"
GREEN = "#27ae60"; RED = "#e74c3c"; PURPLE = "#8e44ad"; GREY = "#eef1f6"
ACCENTS = [BLUE, TEAL, ORANGE, GREEN, PURPLE, RED]

df = pd.read_csv(P / "sales_analytics.csv", parse_dates=["order_date"])
comp = df[df.order_status == "Completed"].copy()
inv = pd.read_csv(P / "inventory_clean.csv"); prod = pd.read_csv(P / "products_clean.csv")
wh = pd.read_csv(P / "warehouses_clean.csv"); ship = pd.read_csv(P / "shipping_clean.csv")
ret = pd.read_csv(P / "returns_clean.csv"); sup = pd.read_csv(P / "suppliers_clean.csv")
cust = pd.read_csv(P / "customers_clean.csv")

def inr(x, _p=None):
    if abs(x) >= 1e7: return f"{x/1e7:.1f}Cr"
    if abs(x) >= 1e5: return f"{x/1e5:.1f}L"
    if abs(x) >= 1e3: return f"{x/1e3:.0f}K"
    return f"{x:.0f}"

def new_page(title, subtitle, page_tag):
    fig = plt.figure(figsize=(16, 9), dpi=110)
    fig.patch.set_facecolor("#f4f6fa")
    bg = fig.add_axes([0, 0, 1, 1]); bg.axis("off"); bg.set_xlim(0, 1); bg.set_ylim(0, 1)
    # header bar
    bg.add_patch(FancyBboxPatch((0, 0.92), 1, 0.08, boxstyle="square,pad=0",
                                fc=NAVY, ec="none", transform=bg.transData))
    bg.text(0.012, 0.955, "BharatMart  ·  Retail Supply Chain Analytics",
            color="white", fontsize=13, fontweight="bold", va="center")
    bg.text(0.012, 0.928, title, color="#c7d2e8", fontsize=10, va="center")
    bg.text(0.988, 0.95, page_tag, color="white", fontsize=10, va="center",
            ha="right", fontweight="bold")
    bg.text(0.988, 0.928, subtitle, color="#9fb0d0", fontsize=8, va="center", ha="right")
    return fig, bg

def kpi_row(bg, cards, y=0.80, h=0.09, x0=0.012, x1=0.988):
    n = len(cards); gap = 0.010
    w = (x1 - x0 - gap * (n - 1)) / n
    for i, (label, value, accent) in enumerate(cards):
        x = x0 + i * (w + gap)
        bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.008",
                                    fc="white", ec="#e2e7f0", lw=1))
        bg.add_patch(FancyBboxPatch((x, y + h - 0.012), w, 0.012,
                                    boxstyle="square,pad=0", fc=accent, ec="none"))
        bg.text(x + w/2, y + h*0.52, value, ha="center", va="center",
                fontsize=15, fontweight="bold", color=NAVY)
        bg.text(x + w/2, y + h*0.18, label, ha="center", va="center",
                fontsize=8.2, color="#6b7891")

def ax_at(fig, l, b, w, h, title):
    ax = fig.add_axes([l, b, w, h]); ax.set_title(title, fontsize=10,
                                                   fontweight="bold", color=NAVY, loc="left")
    ax.grid(axis="y", ls="--", alpha=0.35); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=8)
    return ax

def save(fig, name):
    fig.savefig(OUT / name, dpi=115, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("  wrote dashboard_images/" + name)

# ---------------- PAGE 1 — EXECUTIVE ----------------
rev = comp.net_amount.sum(); profit = comp.profit.sum(); orders = comp.order_id.nunique()
fig, bg = new_page("Executive Dashboard", "Company performance overview", "1 / 6")
kpi_row(bg, [
    ("Total Revenue", inr(rev), BLUE), ("Total Profit", inr(profit), GREEN),
    ("Profit Margin", f"{profit/rev*100:.1f}%", TEAL), ("Orders", f"{orders:,}", ORANGE),
    ("Avg Order Value", inr(rev/orders), PURPLE), ("Discounts", inr(comp.gross_amount.sum()-rev), RED)])
m = comp.set_index("order_date").net_amount.resample("ME").sum()
ax = ax_at(fig, 0.04, 0.44, 0.55, 0.30, "Monthly Revenue Trend")
ax.plot(m.index, m.values, color=BLUE, marker="o", ms=3); ax.yaxis.set_major_formatter(mticker.FuncFormatter(inr))
g = comp.groupby("category")[["net_amount", "profit"]].sum().sort_values("net_amount")
ax = ax_at(fig, 0.65, 0.44, 0.31, 0.30, "Revenue vs Profit by Category")
yv = np.arange(len(g)); ax.barh(yv-0.2, g.net_amount, 0.4, color=BLUE, label="Rev")
ax.barh(yv+0.2, g.profit, 0.4, color=ORANGE, label="Profit"); ax.set_yticks(yv)
ax.set_yticklabels(g.index, fontsize=7); ax.xaxis.set_major_formatter(mticker.FuncFormatter(inr))
ax.legend(fontsize=7)
reg = comp.groupby("region").net_amount.sum().sort_values()
ax = ax_at(fig, 0.04, 0.06, 0.28, 0.28, "Revenue by Region")
ax.bar(reg.index, reg.values, color=TEAL); ax.yaxis.set_major_formatter(mticker.FuncFormatter(inr))
ax.tick_params(axis="x", rotation=20)
top = comp.groupby("product_name").net_amount.sum().sort_values().tail(6)
ax = ax_at(fig, 0.37, 0.06, 0.30, 0.28, "Top Products")
ax.barh(top.index, top.values, color=BLUE); ax.set_yticklabels(top.index, fontsize=7)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(inr))
seg = comp.groupby("segment").net_amount.sum()
ax = fig.add_axes([0.70, 0.06, 0.26, 0.28]); ax.set_title("Revenue by Segment", fontsize=10, fontweight="bold", color=NAVY, loc="left")
ax.pie(seg.values, labels=seg.index, autopct="%1.0f%%", colors=[BLUE, ORANGE, TEAL], textprops={"fontsize": 8})
save(fig, "01_executive_dashboard.png")

# ---------------- PAGE 2 — INVENTORY ----------------
sv = inv.merge(prod[["product_id", "unit_cost"]], on="product_id")
stock_val = (sv.stock_on_hand * sv.unit_cost).sum()
fig, bg = new_page("Inventory Dashboard", "Stock health & replenishment", "2 / 6")
kpi_row(bg, [
    ("Stock Value", inr(stock_val), BLUE), ("Units On Hand", f"{inv.stock_on_hand.sum():,}", TEAL),
    ("SKUs Below Reorder", f"{(inv.stock_on_hand<=inv.reorder_level).sum()}", ORANGE),
    ("Stockout Risk", f"{(inv.stock_on_hand<inv.safety_stock).sum()}", RED)])
svw = sv.assign(val=sv.stock_on_hand*sv.unit_cost).merge(wh[["warehouse_id","warehouse_name"]],on="warehouse_id")\
        .groupby("warehouse_name").val.sum().sort_values()
ax = ax_at(fig, 0.04, 0.44, 0.44, 0.30, "Stock Value by Warehouse")
ax.barh(svw.index, svw.values, color=BLUE); ax.set_yticklabels(svw.index, fontsize=7)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(inr))
pr = comp.groupby("product_name").net_amount.sum().sort_values(ascending=False)
cum = pr.cumsum()/pr.sum()*100
ax = ax_at(fig, 0.54, 0.44, 0.42, 0.30, "ABC Pareto Curve")
ax.bar(range(len(pr)), pr.values, color=BLUE); ax2 = ax.twinx()
ax2.plot(range(len(pr)), cum.values, color=RED, marker="."); ax2.axhline(70, ls="--", color=GREEN)
ax2.axhline(90, ls="--", color=ORANGE); ax2.set_ylim(0, 105); ax.yaxis.set_major_formatter(mticker.FuncFormatter(inr))
low = inv[inv.stock_on_hand <= inv.reorder_level].merge(prod[["product_id","product_name"]],on="product_id")\
        .nsmallest(8, "stock_on_hand")[["product_name","warehouse_id","stock_on_hand","reorder_level"]]
ax = fig.add_axes([0.04, 0.05, 0.55, 0.30]); ax.axis("off")
ax.set_title("Products At/Below Reorder Level", fontsize=10, fontweight="bold", color=NAVY, loc="left")
t = ax.table(cellText=low.values, colLabels=["Product","WH","Stock","Reorder"], loc="center", cellLoc="center")
t.auto_set_font_size(False); t.set_fontsize(8); t.scale(1, 1.35)
for (r,c),cell in t.get_celld().items():
    cell.set_edgecolor("#d9dfea")
    if r == 0: cell.set_facecolor(NAVY); cell.set_text_props(color="white", fontweight="bold")
sold = comp.groupby("product_id").quantity.sum(); onh = inv.groupby("product_id").stock_on_hand.sum()
sc = pd.concat([onh.rename("onhand"), sold.rename("sold")], axis=1).fillna(0)
ax = ax_at(fig, 0.65, 0.05, 0.31, 0.30, "On-hand vs Units Sold")
ax.scatter(sc.sold, sc.onhand, color=TEAL, alpha=0.7); ax.set_xlabel("Sold", fontsize=8); ax.set_ylabel("On hand", fontsize=8)
save(fig, "02_inventory_dashboard.png")

# ---------------- PAGE 3 — WAREHOUSE ----------------
util = inv.groupby("warehouse_id").stock_on_hand.sum().to_frame("u").join(wh.set_index("warehouse_id")[["warehouse_name","capacity_units"]])
util["pct"] = util.u/util.capacity_units*100
ordwh = comp.merge(wh[["warehouse_id","warehouse_name"]], on="warehouse_id").groupby("warehouse_name").order_id.nunique()
fig, bg = new_page("Warehouse Dashboard", "Capacity utilization & fulfillment", "3 / 6")
kpi_row(bg, [
    ("Avg Utilization", f"{util.pct.mean():.1f}%", BLUE), ("Total Capacity", f"{util.capacity_units.sum()/1e6:.2f}M", TEAL),
    ("Units Stored", f"{util.u.sum():,}", ORANGE), ("Warehouses", f"{len(wh)}", PURPLE)])
u2 = util.sort_values("pct")
ax = ax_at(fig, 0.04, 0.10, 0.44, 0.62, "Utilization % by Warehouse")
bars = ax.barh(u2.warehouse_name, u2.pct, color=[RED if v<6 else ORANGE if v<10 else GREEN for v in u2.pct])
ax.set_yticklabels(u2.warehouse_name, fontsize=8); ax.axvline(util.pct.mean(), ls="--", color=NAVY)
ax = ax_at(fig, 0.54, 0.10, 0.42, 0.62, "Orders Fulfilled by Warehouse")
o2 = ordwh.sort_values(); ax.barh(o2.index, o2.values, color=BLUE); ax.set_yticklabels(o2.index, fontsize=8)
save(fig, "03_warehouse_dashboard.png")

# ---------------- PAGE 4 — SUPPLIER ----------------
suprev = comp.groupby("supplier_name").net_amount.sum().sort_values()
fig, bg = new_page("Supplier Dashboard", "Vendor performance & risk", "4 / 6")
kpi_row(bg, [
    ("Suppliers", f"{len(sup)}", BLUE), ("Avg Rating", f"{sup.rating.mean():.2f}", GREEN),
    ("Avg Lead Time", f"{sup.lead_time_days.mean():.1f}d", ORANGE),
    ("Top Supplier Share", f"{suprev.max()/suprev.sum()*100:.0f}%", RED)])
ax = ax_at(fig, 0.04, 0.10, 0.44, 0.62, "Revenue by Supplier")
ax.barh(suprev.index, suprev.values, color=BLUE); ax.set_yticklabels(suprev.index, fontsize=8)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(inr))
ax = ax_at(fig, 0.54, 0.10, 0.42, 0.62, "Lead Time vs Rating (bubble = revenue)")
srev = comp.groupby("supplier_name").net_amount.sum()
sp = sup.set_index("supplier_name")
ax.scatter(sp.lead_time_days, sp.rating, s=[srev.get(n,1)/2e5 for n in sp.index],
           color=TEAL, alpha=0.6, edgecolor=NAVY)
ax.axvline(10, ls="--", color=RED); ax.set_xlabel("Lead time (days)", fontsize=8); ax.set_ylabel("Rating", fontsize=8)
save(fig, "04_supplier_dashboard.png")

# ---------------- PAGE 5 — SHIPPING ----------------
d = ship[ship.ship_status == "Delivered"]
fig, bg = new_page("Shipping Dashboard", "Delivery reliability & logistics cost", "5 / 6")
kpi_row(bg, [
    ("On-time Delivery", f"{d.on_time.mean()*100:.1f}%", RED), ("Avg Delivery Days", f"{d.actual_days.mean():.1f}", BLUE),
    ("Avg Shipping Cost", f"Rs{d.shipping_cost.mean():.0f}", ORANGE), ("Total Spend", inr(ship.shipping_cost.sum()), TEAL)])
car = d.groupby("carrier").on_time.mean().mul(100).sort_values()
ax = ax_at(fig, 0.04, 0.44, 0.44, 0.30, "On-time % by Carrier")
ax.bar(car.index, car.values, color=[RED if v<57 else GREEN for v in car.values]); ax.axhline(car.mean(), ls="--", color=NAVY)
ax.tick_params(axis="x", rotation=15)
mode = d.groupby("ship_mode").agg(days=("actual_days","mean"), cost=("shipping_cost","mean"))
ax = ax_at(fig, 0.54, 0.44, 0.42, 0.30, "Avg Days & Cost by Ship Mode")
xv = np.arange(len(mode)); ax.bar(xv-0.2, mode.days, 0.4, color=BLUE, label="Days"); ax2=ax.twinx()
ax2.bar(xv+0.2, mode.cost, 0.4, color=ORANGE, label="Cost Rs"); ax.set_xticks(xv); ax.set_xticklabels(mode.index, fontsize=8)
ax.legend(fontsize=7, loc="upper left")
sp2 = ship.dropna(subset=["ship_date"]).assign(sd=pd.to_datetime(ship.dropna(subset=["ship_date"]).ship_date))\
        .set_index("sd").shipping_cost.resample("ME").sum()
ax = ax_at(fig, 0.04, 0.06, 0.92, 0.28, "Shipping Spend by Month")
ax.plot(sp2.index, sp2.values, color=TEAL, marker="o", ms=3); ax.set_ylabel("Rs", fontsize=8)
save(fig, "05_shipping_dashboard.png")

# ---------------- PAGE 6 — CUSTOMER ----------------
cr_ = comp.groupby("customer_id").net_amount.sum().sort_values(ascending=False)
cut = int(np.ceil(len(cr_)*0.2))
fig, bg = new_page("Customer Dashboard", "Customer value & concentration", "6 / 6")
kpi_row(bg, [
    ("Customers", f"{len(cust)}", BLUE), ("Active", f"{comp.customer_id.nunique()}", TEAL),
    ("Top 20% Rev Share", f"{cr_.head(cut).sum()/cr_.sum()*100:.1f}%", RED),
    ("Avg LTV", inr(rev/comp.customer_id.nunique()), ORANGE)])
seg = comp.groupby("segment").net_amount.sum()
ax = fig.add_axes([0.05, 0.10, 0.26, 0.60]); ax.set_title("Revenue by Segment", fontsize=10, fontweight="bold", color=NAVY, loc="left")
ax.pie(seg.values, labels=seg.index, autopct="%1.0f%%", colors=[BLUE, ORANGE, TEAL], textprops={"fontsize": 8})
topc = comp.groupby("customer_name").net_amount.sum().sort_values().tail(8)
ax = ax_at(fig, 0.37, 0.10, 0.28, 0.60, "Top Customers by Revenue")
ax.barh(topc.index, topc.values, color=BLUE); ax.set_yticklabels(topc.index, fontsize=7)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(inr))
cbyr = comp.groupby("region").customer_id.nunique().sort_values()
ax = ax_at(fig, 0.70, 0.10, 0.26, 0.60, "Active Customers by Region")
ax.bar(cbyr.index, cbyr.values, color=TEAL); ax.tick_params(axis="x", rotation=20)
save(fig, "06_customer_dashboard.png")

print("\nAll 6 dashboard mockups generated.")
