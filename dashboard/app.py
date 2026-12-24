"""Six-page interactive retail analytics dashboard. Run: streamlit run dashboard/app.py"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from analytics import load_model, filtered, headline, abc_products, customer_metrics, safe_div
from insights import executive_insights, quality_audit
from comparisons import comparison, monthly_growth, percent_delta, pp_delta
from scenarios import logistics_scenario, inventory_scenario
from reconciliation import reconcile
from theme import theme_css, style_figure, hero_html, palette

ROOT=Path(__file__).resolve().parents[1]
st.set_page_config(page_title="BharatMart | Retail Intelligence", page_icon="📦", layout="wide", initial_sidebar_state="expanded")
# Streamlit-native per-session toggle; CSS/Plotly both use the same selected palette.
if "bm_dark" not in st.session_state:
    st.session_state["bm_dark"] = False
st.markdown(theme_css(st.session_state["bm_dark"]), unsafe_allow_html=True)
BLUE,TEAL,ORANGE,RED="#456FE8","#009C97","#E9A23B","#D95C68"
COLORS=[BLUE,TEAL,ORANGE,RED,"#8271CD","#54A685"]
def money(x):
    if pd.isna(x):return "—"
    v=abs(float(x));sign="−" if x<0 else ""
    return sign+(f"₹{v/1e7:,.2f} Cr" if v>=1e7 else f"₹{v/1e5:,.2f} L" if v>=1e5 else f"₹{v:,.0f}")
def percent(x): return "—" if pd.isna(x) else f"{x:.1%}"
def chart(fig):
    style_figure(fig, st.session_state.get("bm_dark",False))
    st.plotly_chart(fig,use_container_width=True,config={"displaylogo":False})
def cards(*pairs):
    for c,(label,val) in zip(st.columns(len(pairs)),pairs):
        with c:
            st.metric(label,val)
def bar(data,x,y,title,color=BLUE):
    chart(px.bar(data,x=x,y=y,orientation="h",title=title,color_discrete_sequence=[color]))
@st.cache_data
def get_data():return load_model(ROOT/"data"/"processed")
try: model=get_data()
except (FileNotFoundError, ValueError, pd.errors.ParserError) as e:
    st.error(f"Source data cannot be loaded safely: {e}")
    st.stop()
st.sidebar.title("📦 BharatMart")
dark_mode = st.sidebar.toggle("🌙 Dark mode", key="bm_dark", help="Switch all dashboard surfaces and charts between accessible light and dark palettes.")
st.markdown(theme_css(dark_mode), unsafe_allow_html=True)
page=st.sidebar.radio("Analytics view",["Executive","Inventory","Warehouse","Supplier","Shipping","Customer","Product Explorer","Carrier Explorer","Scenario Lab","Data Quality"])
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
st.sidebar.caption("Empty filter = All. Historical dates/customer segments do not filter static stock. Region represents transaction region for sales and facility region for inventory.")
st.sidebar.caption("Dashboard mode: " + ("Dark" if dark_mode else "Light") + " · Synthetic data")
st.markdown(hero_html(), unsafe_allow_html=True)
st.caption(f"Simulated Indian retailer · ₹ INR · Retrospective completed-order cohort {start} to {end} · {k['orders']:,} matched orders")
st.divider()

if page=="Executive":
    st.header("Executive overview")
    cards(("Net sales",money(k["revenue"])),("Merchandise gross profit",money(k["profit"])),
          ("Gross margin",percent(k["margin"])),("Completed orders",f"{k['orders']:,}"),
          ("Average order value",money(k["aov"])))
    st.caption("Completed sales are after discounts but before refunds. Gross profit excludes shipping, returns and overhead.")
    # A comparable window has exactly the same number of calendar days.
    selected_filters = dict(regions=regions, categories=categories, segments=segments,
                            suppliers=suppliers, warehouses=[warehouse_labels[w] for w in selected_wh])
    compare = comparison(model, start=start, end=end, filters=selected_filters)
    st.subheader("Performance vs previous equal-length period")
    st.caption(compare["note"] + f" Reference window: {compare['reference_start']} to {compare['reference_end']}.")
    if compare["qualified"]:
        growth = compare["growth"]
        cards(("Sales movement", percent_delta(growth["revenue"])),
              ("Profit movement", percent_delta(growth["profit"])),
              ("Order movement", percent_delta(growth["orders"])),
              ("Margin movement", pp_delta(growth["margin_pp"])))
    else:
        st.info("Previous-period comparison is not available for this selected window because an equally long preceding period falls outside the dataset. Narrow the date range to enable it.")

    if s.empty:st.info("No completed orders match these filters.")
    else:
        trend=monthly_growth(s,start,end).rename(columns={"revenue":"net_amount"})
        trend["order_date"]=pd.to_datetime(trend["month"]+"-01")
        trend["3-month mean"]=trend["net_amount"].where(trend["full_month"]).rolling(3,min_periods=3).mean()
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
    if not s.empty:
        st.subheader("Commercial performance detail")
        detail=monthly_growth(s,start,end)
        with st.expander("Month-by-month revenue and month-on-month change"):
            st.caption("The first month has no comparison. Missing sales in a covered month are zero; partial-month and zero-base comparisons are blank.")
            st.dataframe(detail,hide_index=True,use_container_width=True)
            st.download_button("Export monthly comparison",detail.to_csv(index=False),
                               file_name="bharatmart_monthly_comparison.csv",mime="text/csv")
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
    st.caption("Inventory is a single snapshot dated 30 Jun 2025. Date and segment filters do not apply. Reorder alerts count product × warehouse combinations, not distinct SKUs.")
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

elif page=="Product Explorer":
    st.header("SKU & category investigation")
    st.caption("Filter context comes from the sidebar. Select any SKU with completed sales to inspect drivers of gross merchandise margin.")
    if s.empty:
        st.info("No completed sales in the selected cohort.")
    else:
        grouped=s.groupby(["product_id","product_name","category"],as_index=False).agg(
           net_sales=("net_amount","sum"),cost=("cost_amount","sum"),gross_profit=("gross_profit","sum"),
           units=("quantity","sum"),order_count=("order_id","nunique"),discounted_gross=("gross_amount","sum"))
        grouped["gross_margin_pct"]=grouped["gross_profit"]/grouped["net_sales"].replace(0,float("nan"))*100
        grouped["discount_pct"]=(grouped["discounted_gross"]-grouped["net_sales"])/grouped["discounted_gross"].replace(0,float("nan"))*100
        labels={f"{row.product_name} · {row.product_id}":row.product_id for row in grouped.itertuples()}
        choice=st.selectbox("Select a product",["Choose product"]+list(labels))
        if choice!="Choose product":
            pid=labels[choice]
            current=grouped[grouped["product_id"].eq(pid)].iloc[0]
            subset=s[s["product_id"].eq(pid)]
            cards(("Product sales",money(current["net_sales"])),("Gross profit",money(current["gross_profit"])),
                  ("Gross margin",f"{current['gross_margin_pct']:.1f}%"),
                  ("Completed orders",f"{current['order_count']:,}"))
            a,b=st.columns(2)
            with a:
                trend=subset.groupby(subset["order_date"].dt.to_period("M"))["net_amount"].sum().reset_index()
                trend["order_date"]=trend["order_date"].astype(str)
                chart(px.line(trend,x="order_date",y="net_amount",markers=True,
                    title="Product sales by order month",color_discrete_sequence=[BLUE]))
            with b:
                region=subset.groupby("region",as_index=False)["net_amount"].sum().sort_values("net_amount")
                bar(region,"net_amount","region","Product sales by region",TEAL)
            st.caption("Cost is quantity × product master unit cost; no accounting for historic cost changes. Discount % is sales-weighted using the available gross amounts.")
        st.subheader("SKU ranking · inspect margin and discount together")
        st.dataframe(grouped.sort_values("net_sales",ascending=False).round(2),
                     hide_index=True,use_container_width=True)
        st.download_button("Export SKU analysis",grouped.to_csv(index=False),
                           file_name="bharatmart_sku_analysis.csv",mime="text/csv")

elif page=="Carrier Explorer":
    st.header("Delivery failure investigation")
    st.caption("Carrier comparison considers only delivered shipments for completed orders matching sidebar filters.")
    if d.empty: st.info("No delivered shipment data for the selected cohort.")
    else:
        carrier=st.selectbox("Carrier",["All carriers"]+sorted(d["carrier"].dropna().unique().tolist()))
        scoped=d if carrier=="All carriers" else d[d["carrier"].eq(carrier)]
        ontime=scoped["on_time"].dropna()
        cards(("Delivered orders",f"{len(scoped):,}"),
              ("On-time / known",percent(safe_div(ontime.sum(),len(ontime)))),
              ("Mean days",f"{scoped['actual_days'].mean():.1f}" if len(scoped) else "—"),
              ("Delivered freight",money(scoped["shipping_cost"].sum())))
        scored=scoped.copy()
        scored["days_late"]=(scored["actual_days"]-scored["promised_days"]).clip(lower=0)
        scored["delay_band"]=pd.cut(scored["days_late"],[-.01,0,2,5,float("inf")],
                                    labels=["On time","1–2 days","3–5 days","6+ days"])
        a,b=st.columns(2)
        with a:
            freq=scored.groupby("delay_band",observed=True).size().reset_index(name="shipments")
            chart(px.bar(freq,x="delay_band",y="shipments",title="Delay severity",
                         color_discrete_sequence=[TEAL]))
        with b:
            modes=scored.groupby("ship_mode",as_index=False).agg(
                deliveries=("order_id","count"),ontime=("on_time","mean"))
            modes["on_time_pct"]=100*modes["ontime"]
            chart(px.bar(modes,x="ship_mode",y="on_time_pct",title="On-time rate by service mode",
                         color_discrete_sequence=[BLUE]))
        st.subheader("Drill-down: deliveries exceeding promised days")
        st.dataframe(scored[scored["days_late"].gt(0)][["order_id","carrier","ship_mode","order_date",
                     "promised_days","actual_days","days_late","shipping_cost"]]
                     .sort_values("days_late",ascending=False),hide_index=True,use_container_width=True)
        st.caption("Outcomes do not establish the cause of delay. Carrier mix, geography and service classes may confound comparisons.")

elif page=="Scenario Lab":
    st.header("What-if scenario lab")
    st.warning("All scenario outputs are hypothetical arithmetic, not forecasts or validated achievable savings. Changing assumptions does not alter underlying project records.")
    tab_log,tab_stock=st.tabs(["Freight savings sensitivity","Inventory working-capital sensitivity"])
    with tab_log:
        freight=float(d["shipping_cost"].sum())
        st.caption("Baseline is freight spend on delivered orders from the selected completed-order cohort.")
        rate=st.slider("Hypothetical freight saving (%)",min_value=0.0,max_value=40.0,value=5.0,step=.5,key="freight_rate")
        cost=st.number_input("One-time implementation expense (₹)",min_value=0.0,value=0.0,step=1000.0,key="freight_cost")
        out=logistics_scenario(len(d),freight,freight_saving_pct=rate,implementation_cost=cost)
        cards(("Selected delivered freight",money(out["baseline_freight"])),
              ("Hypothetical gross saving",money(out["gross_saving"])),
              ("After one-time expense",money(out["net_saving"])))
        st.caption(f"Break-even saving rate on this cohort: {out['break_even_pct']:.2f}%." if pd.notna(out["break_even_pct"]) else "Break-even is not defined without qualifying freight spend.")
        st.info("What would substantiate this scenario? Carrier proposals, shipment volume guarantees, actual freight invoices, service levels, and pilot results.")
    with tab_stock:
        stock=float(inv["stock_value"].sum())
        st.caption("Baseline is 30 Jun 2025 inventory-at-cost snapshot under selected facility/product filters. No historical turns, stockouts or demand forecasts are modeled.")
        release=st.slider("Illustrative inventory value reduction (%)",0.0,35.0,5.0,.5,key="inventory_release")
        carry=st.slider("Assumed annual cost of carrying inventory (%)",0.0,50.0,15.0,.5,key="inventory_carry")
        out=inventory_scenario(stock,working_capital_release_pct=release,unit_holding_cost_pct_annual=carry)
        cards(("Snapshot stock value",money(out["stock_value"])),
              ("Illustrative capital release",money(out["illustrative_capital_release"])),
              ("Annual carrying-cost arithmetic",money(out["illustrative_annual_carry_reduction"])))
        st.info("Check stockout service levels, supplier lead times, minimum-order quantities and demand volatility before claiming actual realizable release.")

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
    st.subheader("Processed-source calculation reconciliation")
    st.caption("All completed orders across the full source period; compare calculations directly from normalized processed CSVs with joined dashboard facts.")
    rec=reconcile(model)
    cards(("Reconciled measures",f"{int(rec['Matched'].sum())} / {len(rec)}"),
          ("Unreconciled measures",f"{len(rec)-int(rec['Matched'].sum())}"))
    st.dataframe(rec,hide_index=True,use_container_width=True)
    if not rec["Matched"].all(): st.error("Reconciliation differences detected. Do not publish KPIs before investigating.")
    else: st.success("All available completed-order facts reconcile within declared tolerances.")
    st.subheader("Business-metric definitions")
    definitions=pd.DataFrame([
        ["Completed sales","Sum of completed order-line net_amount","After discounts, before refunds"],
        ["Merchandise gross profit","Completed sales minus quantity × product unit_cost","Excludes freight, refunds and operating overhead"],
        ["Completed orders","Distinct completed order_id","Order line ≠ order"],
        ["On-time delivery","On-time delivered shipments ÷ delivered with known outcome","Shipment one row per order"],
        ["Return rate","Distinct returned completed order lines ÷ selected completed lines","Cohort filtered by original order date"],
        ["Inventory value","Stock on hand × product unit cost","30 Jun 2025 inventory snapshot"],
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
