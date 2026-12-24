"""Pure tests for comparison, sensitivity and theme isolation."""
import sys, unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comparisons import comparison, monthly_growth, percent_delta
from scenarios import logistics_scenario, inventory_scenario
from theme import theme_css, palette, style_figure
import plotly.graph_objects as go


class DashboardComponentTests(unittest.TestCase):
    def test_light_dark_css_and_plotly_palette(self):
        self.assertNotEqual(palette(False)["text"], palette(True)["text"])
        light, dark = theme_css(False), theme_css(True)
        self.assertIn("color-scheme: light", light)
        self.assertIn("color-scheme: dark", dark)
        self.assertIn(palette(True)["bg"], dark)
        self.assertIn(palette(False)["bg"], light)
        fig = style_figure(go.Figure(), True)
        self.assertEqual(fig.layout.paper_bgcolor, palette(True)["surface"])
        self.assertEqual(fig.layout.font.color, palette(True)["text"])

    def test_logistics_sensitivity(self):
        r = logistics_scenario(2, 1000, freight_saving_pct=15, implementation_cost=40)
        self.assertEqual(r["gross_saving"], 150)
        self.assertEqual(r["net_saving"], 110)
        self.assertEqual(r["break_even_pct"], 4)
        with self.assertRaises(ValueError):
            logistics_scenario(1, 100, freight_saving_pct=101)
        with self.assertRaises(ValueError):
            logistics_scenario(1, -100)
        self.assertTrue(pd.isna(logistics_scenario(0, 0)["break_even_pct"]))

    def test_inventory_sensitivity(self):
        r=inventory_scenario(5000, working_capital_release_pct=10,
                             unit_holding_cost_pct_annual=20)
        self.assertEqual(r["illustrative_capital_release"], 500)
        self.assertEqual(r["illustrative_annual_carry_reduction"], 100)
        self.assertEqual(r["remaining_inventory_value"], 4500)
        with self.assertRaises(ValueError):inventory_scenario(100,working_capital_release_pct=-1)

    def test_mom_handles_no_previous_month(self):
        frame=pd.DataFrame({
            "order_date":pd.to_datetime(["2024-01-01","2024-02-01"]),
            "order_id":["O1","O2"],"net_amount":[100,120]
        })
        r=monthly_growth(frame,'2024-01-01','2024-02-29')
        self.assertTrue(pd.isna(r.iloc[0]["mom_growth"]))
        self.assertAlmostEqual(r.iloc[1]["mom_growth"], .2)
        self.assertEqual(percent_delta(.2),"+20.0%")


if __name__=="__main__":unittest.main()
