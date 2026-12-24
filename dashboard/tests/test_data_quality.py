import sys, unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/"python"),str(ROOT/"dashboard")]
from validate_data import KEYS, assert_valid
from analytics import load_model, filtered, abc_products
from reconciliation import assert_reconciled
from comparisons import monthly_growth

class DomainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables={k:pd.read_csv(ROOT/"data/raw"/f"{k}.csv") for k in KEYS}

    def test_full_data(self):
        self.assertTrue(assert_valid(self.tables).Passed.all())
        self.assertTrue(assert_reconciled(load_model(ROOT/"data/processed")).Matched.all())

    def test_corruption_is_rejected(self):
        for table,column,value in [("orders","order_date","1900-01-01"),
                                   ("returns","return_date","1900-01-01"),
                                   ("returns","refund_amount",999999999),
                                   ("shipping","actual_days",999),
                                   ("orders","net_amount",999999999)]:
            with self.subTest(table=table,column=column):
                copy={k:v.copy() for k,v in self.tables.items()}
                copy[table].loc[0,column]=value
                with self.assertRaises(ValueError):
                    assert_valid(copy)

    def test_abc_crossing_and_ties(self):
        frame=pd.DataFrame({"product_id":["P2","P1","P3"],"net_amount":[45,45,10]})
        abc=abc_products(frame)
        self.assertEqual(abc.product_id.tolist(),["P1","P2","P3"])
        self.assertEqual(abc.abc.tolist(),["A","A","C"])

    def test_adjacent_months_and_partial_boundary(self):
        source=pd.DataFrame({"order_date":pd.to_datetime(["2024-01-12","2024-03-12","2024-04-01"]),
                             "net_amount":[100,150,100],"order_id":["1","2","3"]})
        got=monthly_growth(source,"2024-01-01","2024-04-15")
        self.assertEqual(got.revenue.tolist(),[100,0,150,100])
        self.assertEqual(got.mom_growth.iloc[1],-1)
        self.assertTrue(pd.isna(got.mom_growth.iloc[2]))
        self.assertTrue(pd.isna(got.mom_growth.iloc[3]))
