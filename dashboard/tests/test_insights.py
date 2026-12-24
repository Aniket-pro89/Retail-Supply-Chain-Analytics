"""Decision-summary checks: only observed metrics, no inferred causality."""
import sys
import unittest
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from insights import executive_insights, quality_audit


class InsightTests(unittest.TestCase):
    def sales(self):
        return pd.DataFrame([
            dict(order_date="2024-01-10",category="Alpha",net_amount=100,
                 gross_profit=25),
            dict(order_date="2024-02-10",category="Alpha",net_amount=200,
                 gross_profit=50),
            dict(order_date="2024-03-10",category="Beta",net_amount=100,
                 gross_profit=80),
        ]).assign(order_date=lambda d: pd.to_datetime(d["order_date"]))

    def test_fact_based_summary(self):
        delivered = pd.DataFrame({"on_time": [True, False, None]})
        returns = pd.DataFrame({"reason":["Damage"],"refund_amount":[20.]})
        notes = executive_insights(self.sales(), delivered, returns)
        self.assertEqual(len(notes), 4)
        self.assertIn("Alpha", notes[0]["finding"])
        self.assertIn("Beta", notes[0]["finding"])
        self.assertIn("50.0%", notes[2]["finding"])
        self.assertIn("2", notes[2]["finding"])

    def test_empty_cohort(self):
        empty = self.sales().iloc[:0]
        self.assertEqual(executive_insights(
            empty, pd.DataFrame({"on_time": []}),
            pd.DataFrame({"reason": [], "refund_amount": []})), [])

    def test_quality_flags_orphans(self):
        data = {
            "orders": pd.DataFrame([
                {"order_line_id": "L1", "order_id": "O1", "quantity": 1},
            ]),
            "sales": pd.DataFrame([
                {"order_line_id": "L1", "order_id": "O1", "order_status": "Completed"}
            ]),
            "shipping": pd.DataFrame([
                {"order_id": "O2"}
            ]),
            "returns": pd.DataFrame([
                {"order_line_id": "L2"}
            ]),
            "inventory": pd.DataFrame([
                {"product_id": "P1", "warehouse_id": "W1", "stock_on_hand": 2}
            ])
        }
        audit = quality_audit(data).set_index("Validation rule")
        self.assertFalse(bool(audit.loc["Every shipment maps to an order", "Passed"]))
        self.assertFalse(bool(audit.loc["Every return maps to a valid order line", "Passed"]))


if __name__ == "__main__":
    unittest.main()
