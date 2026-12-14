"""Six-page interactive retail analytics dashboard. Run: streamlit run dashboard/app.py"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from analytics import load_model, filtered, headline, abc_products, customer_metrics, safe_div
from insights import executive_insights, quality_audit

ROOT=Path(__file__).resolve().parents[1]
st.set_page_config(page_title="BharatMart | Retail Intelligence", page_icon="📦", layout="wide", initial_sidebar_state="expanded")
st.markdown("""<style>
:root { color-scheme: light; }
.stApp {background:#F5F8FC !important;color:#172B46 !important}
.block-container {padding-top:1.25rem; padding-bottom:3rem; max-width:1450px}
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li, [data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2, [data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4, [data-testid="stWidgetLabel"] p {
  color:#172B46 !important;
}
h1,h2,h3,h4 {letter-spacing:-0.025em}
div[data-testid="stMetric"] {background:#FFFFFF !important;padding:16px 18px;
  border:1px solid #DCE6F1;border-top:3px solid #087C88;
  border-radius:13px;min-height:116px;box-shadow:0 3px 14px rgba(30,50,90,.06)}
div[data-testid="stMetricLabel"],div[data-testid="stMetricLabel"] p
  {color:#506682 !important;font-weight:650;font-size:.88rem}
div[data-testid="stMetricValue"],div[data-testid="stMetricValue"] *
  {color:#14243D !important;font-weight:760}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p
  {color:#536984 !important}
section[data-testid="stSidebar"] {background:#EAF1F8 !important;border-right:1px solid #D8E4F1}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] *
  {color:#14243D !important}
.hero-panel{padding:1.5rem 1.7rem;background:linear-gradient(115deg,#14243D,#20486A);
  border-radius:16px;box-shadow:0 10px 26px rgba(20,36,61,.16);margin:0 0 1rem}
.hero-panel .eyebrow{font-size:.72rem;text-transform:uppercase;letter-spacing:.14em;
  font-weight:760;color:#93E4DC}
.hero-panel .hero-title{font-size:clamp(1.45rem,2.5vw,2.35rem);font-weight:780;
  letter-spacing:-.03em;color:white !important;margin:.3rem 0 .35rem}
.hero-panel .hero-subtitle{font-size:.96rem;color:#D6E6F2 !important}
</style>""",unsafe_allow_html=True)
BLUE,TEAL,ORANGE,RED="#456FE8","#009C97","#E9A23B","#D95C68"
COLORS=[BLUE,TEAL,ORANGE,RED,"#8271CD","#54A685"]
def money(x):
    if pd.isna(x):return "—"
    v=abs(float(x));sign="−" if x<0 else ""
    return sign+(f"₹{v/1e7:,.2f} Cr" if v>=1e7 else f"₹{v/1e5:,.2f} L" if v>=1e5 else f"₹{v:,.0f}")
def percent(x): return "—" if pd.isna(x) else f"{x:.1%}"
def chart(fig):
    fig.update_layout(height=350,margin=dict(l=10,r=10,t=55,b=20),
        paper_bgcolor="white",plot_bgcolor="white",font=dict(color="#172642"),title_font_size=16)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#EEF1F6")
    st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
def cards(*pairs):
    for c,(label,val) in zip(st.columns(len(pairs)),pairs):c.metric(label,val)
def bar(data,x,y,title,color=BLUE):
    chart(px.bar(data,x=x,y=y,orientation="h",title=title,color_discrete_sequence=[color]))
@st.cache_data
def get_data():return load_model(ROOT/"data"/"processed")
try: model=get_data()
except (FileNotFoundError, ValueError, pd.errors.ParserError) as e:
    st.error(f"Source data cannot be loaded safely: {e}")
    st.stop()
st.sidebar.title("📦 BharatMart")
page=st.sidebar.radio("Analytics view",["Executive","Inventory","Warehouse","Supplier","Shipping","Customer","Data Quality"])
st.sidebar.divider()
st.sidebar.subheader("Global filters")
if st.sidebar.button("↺ Reset filters",use_container_width=True):
    for key in ("date","regions","categories","segments","suppliers","warehouses"):st.session_state.pop(key,None)
    st.rerun()
start_date=model["sales"]["order_date"].min().date()
end_date=model["sales"]["order_date"].max().date()
dates=st.sidebar.date_input("Completed order date",(start_date,end_date),min_value=start_date,max_value=end_date,key="date")
if len(dates)!=2:
    st.info("Select both start and end dates.")
    st.stop()
start,end=dates
if start>end:st.error("Start date must be before end date.");st.stop()
regions=st.sidebar.multiselect("Region",sorted(set(model["sales"]["region"].dropna())|set(model["warehouses"]["region"].dropna())),key="regions")
categories=st.sidebar.multiselect("Category",sorted(model["products"]["category"].dropna().unique()),key="categories")
segments=st.sidebar.multiselect("Segment",sorted(model["customers"]["segment"].dropna().unique()),key="segments")
suppliers=st.sidebar.multiselect("Supplier",sorted(model["suppliers"]["supplier_name"].dropna().unique()),key="suppliers")
warehouse_labels={f"{r.warehouse_name} ({r.warehouse_id})":r.warehouse_id for r in model["warehouses"].itertuples()}
selected_wh=st.sidebar.multiselect("Warehouse",list(warehouse_labels),key="warehouses")
f=filtered(model,start=start,end=end,regions=regions,categories=categories,
    segments=segments,suppliers=suppliers,warehouses=[warehouse_labels[w] for w in selected_wh])
s,inv,fac,d,ret=(f[k] for k in ["sales","inventory","facility","delivered","returns"])
k=headline(f)
st.sidebar.caption("Blank selection means All. Dates and customer segments do not filter static inventory. Region refers to sales region for transactions, facility region for inventory.")
st.markdown("""<div class="hero-panel">
  <div class="eyebrow">BharatMart · Retail Intelligence Studio</div>
  <div class="hero-title">Retail Supply Chain Intelligence</div>
  <div class="hero-subtitle">From transactions to decisions · Sales · Inventory · Fulfillment · Customers</div>
</div>""",unsafe_allow_html=True)
st.caption(f"Simulated Indian retailer · ₹ INR · Completed-order cohort {start} to {end} · {k['orders']:,} matched orders")
st.divider()

if page=="Executive":
    st.header("Executive overview")
    cards(("Net sales",money(k["revenue"])),("Merchandise gross profit",money(k["profit"])),
          ("Gross margin",percent(k["margin"])),("Completed orders",f"{k['orders']:,}"),
          ("Average order value",money(k["aov"])))
    st.caption("Completed sales are after discounts but before refunds. Gross profit excludes shipping, returns and overhead.")
    if s.empty:st.info("No completed orders match these filters.")
    else:
        trend=s.set_index("order_date")["net_amount"].resample("MS").sum().reset_index()
        trend["3-month mean"]=trend["net_amount"].rolling(3,min_periods=1).mean()
        fig=go.Figure()
        fig.add_scatter(x=trend["order_date"],y=trend["net_amount"],mode="lines+markers",name="Net sales",line_color=BLUE)
        fig.add_scatter(x=trend["order_date"],y=trend["3-month mean"],mode="lines",name="3-month mean",line=dict(color=TEAL,dash="dash"))
        fig.update_layout(title="Monthly completed sales",yaxis_title="₹")
        left,right=st.columns([1.3,1])
        with left:chart(fig)
        with right:
            cat=s.groupby("category",as_index=False).agg(revenue=("net_amount","sum"),profit=("gross_profit","sum"))
            long=cat.melt(id_vars="category",value_vars=["revenue","profit"],var_name="Metric",value_name="INR")
            chart(px.bar(long,x="INR",y="category",color="Metric",barmode="group",orientation="h",title="Sales vs. gross profit by category",color_discrete_sequence=COLORS))
        a,b,c=st.columns(3)
        with a:bar(s.groupby("region",as_index=False)["net_amount"].sum().sort_values("net_amount"),"net_amount","region","Sales by region",TEAL)
        with b:
            top=s.groupby("product_name",as_index=False)["net_amount"].sum().nlargest(10,"net_amount").sort_values("net_amount")
            bar(top,"net_amount","product_name","Top ten products")
        with c:
            seg=s.groupby("segment",as_index=False)["net_amount"].sum()
            chart(px.pie(seg,values="net_amount",names="segment",hole=.60,title="Sales by customer segment",color_discrete_sequence=COLORS))
    if not s.empty:
        st.subheader("Analyst briefing · evidence-backed signals")
        st.caption("Dynamic observations from the selected cohort. Investigate before making causal claims or savings projections.")
        for item in executive_insights(s,d,ret):
            with st.container(border=True):
                st.markdown(f"**{item['title']}**")
                st.write(item["finding"])
                st.caption("Suggested investigation: "+item["action"])
                st.caption("Evidence & limitation: "+item["basis"])
    st.subheader("Returns and discount exposure")
    cards(("Gross discounts",money(k["discounts"])),("Refunds recorded",money(k["refunds"])),
          ("Refunds / completed sales",percent(k["refund_share"])),("Returned-line rate",percent(k["return_rate"])))
    st.caption("Refunds are matched to selected completed order lines by original order date, not return date; refunds are not silently subtracted from merchandise margin.")
    if not ret.empty:
        a,b=st.columns(2)
        with a:bar(ret.groupby("reason",as_index=False)["refund_amount"].sum().sort_values("refund_amount"),"refund_amount","reason","Refunds by reason",RED)
        with b:bar(ret.groupby("category",as_index=False)["refund_amount"].sum().sort_values("refund_amount"),"refund_amount","category","Refunds by category",ORANGE)

elif page=="Inventory":
    st.header("Inventory and replenishment")
    cards(("Stock value · at cost",money(inv["stock_value"].sum())),
          ("Units on hand",f"{inv['stock_on_hand'].sum():,}"),
          ("Product–warehouse rows to reorder",f"{inv['needs_reorder'].sum():,}"),
          ("Rows below safety stock",f"{inv['below_safety'].sum():,}"))
    st.caption("Inventory is a single undated snapshot. Date and segment filters do not apply. Reorder alerts count product × warehouse combinations, not distinct SKUs.")
    if inv.empty:st.info("No matching inventory rows.")
    else:
        a,b=st.columns(2)
        with a:bar(inv.groupby("warehouse_name",as_index=False)["stock_value"].sum().sort_values("stock_value"),"stock_value","warehouse_name","Stock value by facility")
        with b:
            abc=abc_products(s)
            p=inv.groupby(["product_id","product_name"],as_index=False)["stock_on_hand"].sum().merge(abc[["product_id","abc"]],on="product_id",how="left")
            p["abc"]=p["abc"].fillna("No sales")
            tally=p.groupby("abc",as_index=False)["product_id"].nunique()
            chart(px.bar(tally,x="abc",y="product_id",color="abc",title="Distinct SKUs by sales ABC class",color_discrete_sequence=COLORS))
        st.caption("ABC classification is derived from filtered completed-order revenue, using cumulative 70% / 90% share boundaries.")
        st.subheader("Replenishment priority queue")
        alerts=inv[inv["needs_reorder"]][["product_id","product_name","warehouse_name","stock_on_hand","reorder_level","safety_stock"]].copy()
        alerts["units_to_reorder_level"]=(alerts["reorder_level"]-alerts["stock_on_hand"]).clip(lower=0)
        st.dataframe(alerts.sort_values("units_to_reorder_level",ascending=False),hide_index=True,use_container_width=True)
        sold=s.groupby("product_id",as_index=False)["quantity"].sum().rename(columns={"quantity":"period_units_sold"})
        p=p.merge(sold,on="product_id",how="left").fillna({"period_units_sold":0})
        chart(px.scatter(p,x="period_units_sold",y="stock_on_hand",hover_name="product_name",color="abc",
                         title="Snapshot on-hand vs. selected-period units sold",color_discrete_sequence=COLORS))
        st.caption("This is a point-in-time vs. period-flow comparison, not inventory turnover.")

elif page=="Warehouse":
    st.header("Warehouse operations")
    facilities=fac.groupby(["warehouse_id","warehouse_name","capacity_units"],as_index=False)["stock_on_hand"].sum()
    facilities["utilization_pct"]=100*facilities["stock_on_hand"]/facilities["capacity_units"]
    facilities["completed_orders"]=facilities["warehouse_id"].map(s.groupby("warehouse_id")["order_id"].nunique()).fillna(0).astype(int)
    capacity=facilities["capacity_units"].sum()
    cards(("Facilities",f"{len(facilities)}"),("Storage capacity",f"{capacity:,.0f} units"),
          ("Stored units",f"{facilities['stock_on_hand'].sum():,.0f}"),
          ("Capacity-weighted utilization",percent(safe_div(facilities["stock_on_hand"].sum(),capacity))))
    st.caption("Facility-wide utilization ignores category/supplier/segment/date filters; order fulfillment respects all order filters.")
    if not facilities.empty:
        a,b=st.columns(2)
        with a:
            fig=px.bar(facilities.sort_values("utilization_pct"),x="utilization_pct",y="warehouse_name",orientation="h",title="Capacity utilization · %",color_discrete_sequence=[TEAL])
            fig.add_vline(x=85,line_dash="dash",line_color=ORANGE);chart(fig)
            st.caption("85% reference line is illustrative, not a verified SLA.")
        with b:bar(facilities.sort_values("completed_orders"),"completed_orders","warehouse_name","Completed orders by warehouse")
        st.dataframe(facilities.round(2),hide_index=True,use_container_width=True)

elif page=="Supplier":
    st.header("Supplier risk and performance")
    if s.empty:st.info("No matching completed sales.")
    else:
        score=s.groupby(["supplier_id","supplier_name"],as_index=False).agg(revenue=("net_amount","sum"),gross_profit=("gross_profit","sum"),products=("product_id","nunique"),orders=("order_id","nunique"))
        score=score.merge(model["suppliers"][["supplier_id","rating","lead_time_days"]],on="supplier_id",validate="one_to_one")
        score["revenue_share"]=score["revenue"]/score["revenue"].sum()
        cards(("Suppliers with sales",f"{len(score)}"),("Average vendor rating",f"{score['rating'].mean():.2f} / 5"),
              ("Average stated lead time",f"{score['lead_time_days'].mean():.1f} days"),
              ("Largest revenue exposure",percent(score["revenue_share"].max())))
        a,b=st.columns(2)
        with a:bar(score.sort_values("revenue"),"revenue","supplier_name","Sales attributable to supplier products")
        with b:chart(px.scatter(score,x="lead_time_days",y="rating",size="revenue",color="supplier_name",size_max=44,
                                title="Rating vs. lead time (bubble = revenue)",color_discrete_sequence=COLORS))
        st.caption("Supplier sales exposure is attributed via product master data, not purchase spend. Rating and lead time are static supplier attributes.")
        st.dataframe(score.sort_values("revenue",ascending=False).round(3),hide_index=True,use_container_width=True)

elif page=="Shipping":
    st.header("Shipping and delivery reliability")
    known=d.dropna(subset=["on_time"])
    cards(("Delivered on-time",percent(safe_div(known["on_time"].sum(),len(known)))),
          ("Delivered orders",f"{len(d):,}"),
          ("Mean delivery time",f"{d['actual_days'].mean():.1f} days" if len(d) else "—"),
          ("Delivered freight spend",money(d["shipping_cost"].sum())))
    st.caption("Shipping counts distinct selected completed orders. Only delivered shipments enter KPIs; unknown on-time outcomes are excluded from the rate. Shipment costs are not deducted from merchandise profit.")
    if d.empty:st.info("No matching delivered shipments.")
    else:
        bycarrier=d.groupby("carrier",as_index=False).agg(deliveries=("order_id","count"),on_time=("on_time","mean"),days=("actual_days","mean"))
        bycarrier["on_time_pct"]=100*bycarrier["on_time"]
        modes=d.groupby("ship_mode",as_index=False).agg(avg_days=("actual_days","mean"),avg_cost=("shipping_cost","mean"))
        a,b=st.columns(2)
        with a:bar(bycarrier.sort_values("on_time_pct"),"on_time_pct","carrier","On-time rate by carrier · %",TEAL)
        with b:chart(px.bar(modes,x="ship_mode",y="avg_days",title="Mean delivery days by mode",color_discrete_sequence=[BLUE]))
        month=d.set_index("order_date")["shipping_cost"].resample("MS").sum().reset_index()
        chart(px.line(month,x="order_date",y="shipping_cost",markers=True,title="Delivered shipping spend by order month",color_discrete_sequence=[TEAL]))
        st.dataframe(modes.round(2),hide_index=True,use_container_width=True)
        delayed=d.copy()
        delayed["days_late"]=delayed["actual_days"]-delayed["promised_days"]
        st.subheader("Most delayed orders")
        st.dataframe(delayed[delayed["days_late"]>0][["order_id","carrier","ship_mode","promised_days","actual_days","days_late"]].nlargest(20,"days_late"),hide_index=True,use_container_width=True)

elif page=="Customer":
    st.header("Customer intelligence")
    customers,metrics=customer_metrics(s)
    cards(("Active customers",f"{metrics['active']:,}"),
          ("Repeat customer rate",percent(metrics["repeat_rate"])),
          ("Top 20% revenue share",percent(metrics["top20_share"])),
          ("Mean realized revenue/customer",money(metrics["avg_value"])))
    st.caption("Repeat = two or more distinct completed orders within chosen period. Top 20% uses ceil(20% of active customers). Realized revenue is not forecast lifetime value.")
    if customers.empty:st.info("No matching completed sales.")
    else:
        a,b=st.columns(2)
        with a:
            segment=customers.groupby("segment",as_index=False)["revenue"].sum()
            chart(px.pie(segment,values="revenue",names="segment",hole=.6,title="Customer segment revenue",color_discrete_sequence=COLORS))
        with b:bar(customers.groupby("region",as_index=False)["customer_id"].nunique().sort_values("customer_id"),"customer_id","region","Active customers by region",TEAL)
        st.subheader("Top customers")
        st.dataframe(customers.head(30),hide_index=True,use_container_width=True)

elif page=="Data Quality":
    st.header("Data quality & metric governance")
    st.caption("Visible source-integrity checks, calculation definitions and dataset limitations.")
    audit=quality_audit(model)
    a,b,c=st.columns(3)
    a.metric("Checks passed",f"{int(audit['Passed'].sum())} / {len(audit)}")
    b.metric("Unmet checks",f"{len(audit)-int(audit['Passed'].sum())}")
    c.metric("Source order lines",f"{len(model['orders']):,}")
    st.dataframe(audit.assign(Status=audit["Passed"].map({True:"PASS",False:"REVIEW"}))
        [["Validation rule","Status","Records checked"]],hide_index=True,use_container_width=True)
    if not audit["Passed"].all():
        st.error("Some source checks failed. Investigate before relying on reported KPIs.")
    st.subheader("Business-metric definitions")
    definitions=pd.DataFrame([
        ["Completed sales","Sum of completed order-line net_amount","After discounts, before refunds"],
        ["Merchandise gross profit","Completed sales minus quantity × product unit_cost","Excludes freight, refunds and operating overhead"],
        ["Completed orders","Distinct completed order_id","Order line ≠ order"],
        ["On-time delivery","On-time delivered shipments ÷ delivered with known outcome","Shipment one row per order"],
        ["Return rate","Distinct returned completed order lines ÷ selected completed lines","Cohort filtered by original order date"],
        ["Inventory value","Stock on hand × product unit cost","Single undated inventory snapshot"],
        ["Supplier revenue exposure","Sales of products assigned to each supplier","Not vendor procurement spend"],
        ["Repeat customer rate","Selected active customers with ≥2 completed orders ÷ active customers","Depends on selected period"]
    ],columns=["Metric","Definition","Interpretation limit"])
    st.dataframe(definitions,hide_index=True,use_container_width=True)
    st.info("Portfolio dataset is synthetic. Observed associations are not proof of causation; savings opportunities have not been independently verified. Static inventory cannot support historical stock turnover or aging claims.")
st.divider()
st.subheader("Export the current selection")
columns=["order_line_id","order_id","order_date","customer_id","product_id","product_name","category",
         "region","segment","supplier_name","warehouse_id","quantity","gross_amount","net_amount","cost_amount","gross_profit"]
st.download_button("⬇ Download filtered completed order lines (.csv)",
                   data=s[columns].to_csv(index=False).encode("utf-8"),
                   file_name="bharatmart_filtered_order_lines.csv",mime="text/csv")
st.caption("Source: repository data/processed CSVs · Synthetic data · Read-only, not a live operational system.")
