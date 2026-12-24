"""A deterministic BI model contract, shared with Power BI build instructions.

This script validates the clean extracts and writes audit metadata to a report
without changing any source CSV. It is NOT a Power BI Desktop / .pbix generator.
"""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from analytics import load_model
from reconciliation import assert_reconciled

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data"/"processed"


def build_contract():
    model=load_model(SOURCE)
    checks=assert_reconciled(model)
    return {
        "model_grain":{
            "Fact_OrderItems":"one order line",
            "Fact_Shipping":"one shipment / order",
            "Fact_Returns":"one return record",
            "Fact_Inventory":"product by warehouse 30 June 2025 snapshot",
            "Dim_Product":"product",
            "Dim_Customer":"customer",
            "Dim_Supplier":"supplier",
            "Dim_Warehouse":"warehouse",
            "Dim_Date":"one calendar day"
        },
        "source_tables":{
            "Fact_OrderItems":"orders_clean.csv",
            "Fact_Shipping":"shipping_clean.csv",
            "Fact_Returns":"returns_clean.csv",
            "Fact_Inventory":"inventory_clean.csv",
            "Dim_Product":"products_clean.csv",
            "Dim_Customer":"customers_clean.csv",
            "Dim_Supplier":"suppliers_clean.csv",
            "Dim_Warehouse":"warehouses_clean.csv",
        },
        "approved_definitions":{
            "Completed Revenue":"SUM(net_amount) where order_status=Completed",
            "Gross Merchandise Profit":"SUM(net_amount - quantity*product_unit_cost) for completed lines",
            "Completed Orders":"DISTINCTCOUNT(order_id) where order_status=Completed",
            "Delivered On-Time Rate":"On-time delivered / delivered with known on-time",
            "Snapshot Stock at Cost":"SUM(stock_on_hand*product_unit_cost)"
        },
        "reconciliation":{
            "matched":int(checks["Matched"].sum()),
            "total":len(checks),
            "all_passed":bool(checks["Matched"].all())
        },
        "limitations":[
            "Source company and transactions are synthetic",
            "Inventory is an 30 June 2025 snapshot, not a time series",
            "Freight and refunds excluded from merchandise gross profit",
            "No validated cost savings, causal claims or forecasting accuracy"
        ],
    }


if __name__=="__main__":
    print(json.dumps(build_contract(),indent=2))
