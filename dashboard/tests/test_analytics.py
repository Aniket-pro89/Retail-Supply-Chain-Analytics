"""Pure calculation tests: python -m unittest discover -s dashboard/tests -v"""
import sys, tempfile, unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from analytics import FILES,load_model,filtered,headline,abc_products,customer_metrics

class DashboardTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();p=Path(self.tmp.name)
  tables={
   "orders":[["L1","O1","2024-01-01","C1","P1","W1","East",2,180,200,"Completed"],["L2","O1","2024-01-01","C1","P2","W1","East",1,150,150,"Completed"],["L3","O2","2024-02-01","C2","P1","W2","West",1,100,100,"Completed"],["L4","O3","2024-03-01","C2","P2","W2","West",1,150,150,"Cancelled"]],
   "products":[["P1","Widget","A","S1",60],["P2","Gadget","B","S2",100]],
   "suppliers":[["S1","Supplier 1",4.0,3],["S2","Supplier 2",3.5,5]],
   "customers":[["C1","Test 1","Consumer"],["C2","Test 2","Corporate"]],
   "warehouses":[["W1","East WH","East",100],["W2","West WH","West",100]],
   "inventory":[["P1","W1",2,5,3],["P2","W1",20,4,2],["P1","W2",10,3,2]],
   "shipping":[["O1","A","Express","Delivered",True,2,3,30],["O2","B","Standard","Delivered",False,5,3,50],["O3","A","Express","Cancelled",False,0,3,0]],
   "returns":[["R1","L2","Damaged",150],["R2","L4","Defective",150]]
  }
  headers={
   "orders":["order_line_id","order_id","order_date","customer_id","product_id","warehouse_id","region","quantity","net_amount","gross_amount","order_status"],
   "products":["product_id","product_name","category","supplier_id","unit_cost"],
   "suppliers":["supplier_id","supplier_name","rating","lead_time_days"],
   "customers":["customer_id","customer_name","segment"],
   "warehouses":["warehouse_id","warehouse_name","region","capacity_units"],
   "inventory":["product_id","warehouse_id","stock_on_hand","reorder_level","safety_stock"],
   "shipping":["order_id","carrier","ship_mode","ship_status","on_time","actual_days","promised_days","shipping_cost"],
   "returns":["return_id","order_line_id","reason","refund_amount"]
  }
  for n,rows in tables.items():
   df=pd.DataFrame(rows,columns=headers[n])
   if n=="orders":
    df["employee_id"]="E1"; df["unit_price"]=df.gross_amount/df.quantity; df["discount"]=(1-df.net_amount/df.gross_amount).round(2)
   if n=="products": df["unit_price"]=[100,150]
   if n=="customers": df["signup_date"]="2023-01-01"
   if n=="inventory": df["last_restock_date"]="2024-01-01"
   if n=="shipping":
    df["shipping_id"]=["S1","S2","S3"]; df["ship_date"]=["2024-01-01","2024-02-01",None]; df["delivery_date"]=["2024-01-03","2024-02-06",None]
    df["on_time"]=df["on_time"].astype("object"); df.loc[2,["on_time","actual_days"]]=None
   if n=="returns":
    df=df.iloc[:1].copy();df["order_id"]="O1";df["product_id"]="P2";df["return_date"]="2024-01-04"
   df.to_csv(p/FILES[n],index=False)
  pd.DataFrame({"employee_id":["E1"],"hire_date":["2023-01-01"]}).to_csv(p/FILES["employees"],index=False)
  self.model=load_model(p)
 def tearDown(self):self.tmp.cleanup()
 def test_distinct_order_grain_and_profit(self):
  x=filtered(self.model,start="2024-01-01",end="2024-12-31");h=headline(x)
  self.assertEqual((h["orders"],h["revenue"],h["profit"],h["refunds"]),(2,430,150,150))
  self.assertEqual(len(x["shipping"]),2)
  self.assertEqual(h["on_time"],.5)
  self.assertAlmostEqual(h["return_rate"],1/3)
 def test_filter_and_inventory_scope(self):
  x=filtered(self.model,start="2024-01-01",end="2024-01-31",regions=["East"],categories=["A"],segments=["Consumer"])
  self.assertEqual(x["sales"]["order_line_id"].tolist(),["L1"])
  self.assertEqual(len(x["shipping"]),1)
  self.assertEqual(len(x["returns"]),0)
  self.assertEqual(len(x["inventory"]),1)
  self.assertEqual(len(x["facility"]),2)
 def test_empty_and_abc(self):
  x=filtered(self.model,start="2023-01-01",end="2023-01-31")
  self.assertEqual(headline(x)["orders"],0)
  self.assertTrue(pd.isna(headline(x)["margin"]))
  self.assertTrue(abc_products(x["sales"]).empty)
  self.assertEqual(customer_metrics(x["sales"])[1]["active"],0)
  y=filtered(self.model,start="2024-01-01",end="2024-12-31")
  self.assertEqual(abc_products(y["sales"]).iloc[0]["abc"],"A")
 def test_duplicate_shipments_rejected(self):
  p=Path(self.tmp.name)/FILES["shipping"]
  df=pd.read_csv(p)
  pd.concat([df,df.iloc[[0]]],ignore_index=True).to_csv(p,index=False)
  with self.assertRaisesRegex(ValueError,"duplicated key"):load_model(Path(self.tmp.name))
if __name__=="__main__":unittest.main()
