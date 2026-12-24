"""Optional PostgreSQL-to-dashboard KPI reconciliation.

Requires DATABASE_URL pointing to the locally loaded sample PostgreSQL schema,
with read-only database credentials. No DB credentials are committed to Git.
Runs on demand; offline CI checks processed CSVs separately.
"""
import os
from pathlib import Path
import sys
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parent))
from analytics import load_model, filtered, headline


SQL = """
WITH completed_lines AS (
 SELECT i.order_line_id, i.order_id, i.product_id, o.order_date, i.quantity,
        i.gross_amount, i.net_amount, p.unit_cost
 FROM order_items i
 JOIN orders o ON o.order_id=i.order_id
 JOIN products p ON p.product_id=i.product_id
 WHERE o.order_status='Completed'
), shipments AS (
 SELECT s.order_id, s.shipping_cost
 FROM shipping s JOIN (SELECT DISTINCT order_id FROM completed_lines) c USING(order_id)
 WHERE s.ship_status='Delivered'
), refunds AS (
 SELECT r.return_id,r.refund_amount
 FROM returns r JOIN completed_lines c ON c.order_line_id=r.order_line_id
)
SELECT
 (SELECT COUNT(*) FROM completed_lines) AS order_lines,
 (SELECT COUNT(DISTINCT order_id) FROM completed_lines) AS orders,
 (SELECT COALESCE(SUM(net_amount),0) FROM completed_lines) AS revenue,
 (SELECT COALESCE(SUM(net_amount-quantity*unit_cost),0) FROM completed_lines) AS merchandise_profit,
 (SELECT COALESCE(SUM(gross_amount-net_amount),0) FROM completed_lines) AS discount_value,
 (SELECT COUNT(*) FROM shipments) AS delivered,
 (SELECT COALESCE(SUM(shipping_cost),0) FROM shipments) AS freight,
 (SELECT COALESCE(SUM(refund_amount),0) FROM refunds) AS refunds
"""


def reconcile_postgres(conn, model, tolerance=0.10):
    """Return independent PostgreSQL-vs-CSV totals with explicit deltas."""
    with conn.cursor() as cursor:
        cursor.execute("SET TRANSACTION READ ONLY")
        cursor.execute(SQL)
        columns=[desc[0] for desc in cursor.description]
        values=dict(zip(columns,cursor.fetchone()))
    s=model["sales"]
    filt=filtered(model,start=s["order_date"].min(),end=s["order_date"].max())
    h=headline(filt)
    baseline={
        "order_lines":len(filt["sales"]),"orders":h["orders"],
        "revenue":h["revenue"],"merchandise_profit":h["profit"],
        "discount_value":h["discounts"],"delivered":len(filt["delivered"]),
        "freight":filt["delivered"]["shipping_cost"].sum(),
        "refunds":h["refunds"]
    }
    output=[]
    for key,expected in baseline.items():
        actual=float(values[key])
        is_count=key in {"order_lines","orders","delivered"}
        tol=0 if is_count else tolerance
        output.append({
            "KPI":key,"Processed CSV":round(float(expected),2),
            "PostgreSQL":round(actual,2),"Difference":round(actual-float(expected),2),
            "Matched":abs(actual-float(expected)) <= tol
        })
    return pd.DataFrame(output)


def assert_detail_parity(conn, model):
    """Cross-check audited SQL query outputs against independent pandas aggregations."""
    import re
    from analytics import abc_products
    source=(Path(__file__).resolve().parents[1]/"sql/queries.sql").read_text()
    f=filtered(model,start="2023-01-01",end="2025-06-30")
    sales=f["sales"]; returns=f["returns"]; delivered=f["delivered"]
    def query(n):
        m=re.search(r"(?ms)^-- Q"+str(n)+r"\..*?\n(.*?)(?=^-- Q\d+\.|^-- #{10,}|\Z)",source)
        if not m: raise ValueError(f"Missing Q{n}")
        with conn.cursor() as cur:
            cur.execute(m.group(1).strip())
            return pd.DataFrame(cur.fetchall(),columns=[x[0] for x in cur.description])
    def parity(actual, expected, label, tol=.011):
        actual=actual.astype(float).sort_index();expected=expected.astype(float).sort_index()
        if list(actual.index)!=list(expected.index) or (actual-expected).abs().gt(tol).any():
            raise AssertionError(f"{label} mismatch: {actual} vs {expected}")
    q42=query(42).set_index("supplier_name")
    parity(q42.revenue_driven,sales.groupby("supplier_name").net_amount.sum().reindex(q42.index,fill_value=0),"Supplier revenue")
    q47=query(47).set_index("carrier")
    parity(q47.on_time_pct,delivered.groupby("carrier").on_time.mean()*100,"Carrier SLA")
    q52=query(52).set_index("category")
    expected=returns.groupby("category").order_line_id.nunique().reindex(q52.index,fill_value=0)/sales.groupby("category").order_line_id.nunique()*100
    parity(q52.return_rate_pct,expected,"Category return rate")
    q55=query(55).set_index("product_name").abc_class.sort_index()
    abc=abc_products(sales).merge(model["products"][["product_id","product_name"]],on="product_id").set_index("product_name").abc.sort_index()
    if not q55.equals(abc): raise AssertionError("SKU ABC assignments diverge")
    print("Supplier, carrier, category returns and per-SKU ABC SQL parity passed.")


if __name__=="__main__":
    url=os.getenv("DATABASE_URL")
    if not url:
        raise SystemExit("Set DATABASE_URL to a read-only PostgreSQL connection URL first.")
    try:
        import psycopg2
    except ImportError as e:
        raise SystemExit("Install database support: python -m pip install psycopg2-binary") from e
    conn=psycopg2.connect(url)
    try:
        with conn:
            model=load_model(Path(__file__).resolve().parents[1]/"data"/"processed")
            result=reconcile_postgres(conn,model)
            assert_detail_parity(conn,model)
        print(result.to_string(index=False))
        if not result["Matched"].all():
            raise SystemExit("PostgreSQL values diverge from processed CSVs.")
    finally:
        conn.close()
