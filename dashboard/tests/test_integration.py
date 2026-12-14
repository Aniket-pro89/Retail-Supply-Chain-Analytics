"""Streamlit AppTest integration suite on the *committed real synthetic dataset*.

AppTest executes the complete Python script for every view and sends widget
changes through Streamlit's own session-state framework. Chart rendering CSS
and browser behavior require the separate browser smoke test documented in QA.
"""
from pathlib import Path
import sys
import unittest

import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"dashboard"))
from analytics import load_model
from reconciliation import assert_reconciled
from theme import palette

APP=ROOT/"dashboard"/"app.py"
DATA=ROOT/"data"/"processed"
PAGES=["Executive","Inventory","Warehouse","Supplier","Shipping","Customer",
       "Product Explorer","Carrier Explorer","Scenario Lab","Data Quality"]


class StreamlitIntegrationTests(unittest.TestCase):
    def test_all_ten_views_execute_without_exceptions(self):
        app=AppTest.from_file(str(APP),default_timeout=60).run()
        self.assertFalse(app.exception, "Executive page failed: "+str([x.message for x in app.exception]))
        self.assertEqual(app.sidebar.radio[0].value,"Executive")
        for page in PAGES[1:]:
            with self.subTest(page=page):
                app.sidebar.radio[0].set_value(page).run()
                self.assertFalse(app.exception, f"{page}: "+str([x.message for x in app.exception]))
                self.assertGreater(len(app.metric)+len(app.info)+len(app.dataframe),0)

    def test_theme_switch_across_navigation(self):
        app=AppTest.from_file(str(APP),default_timeout=60).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.sidebar.toggle[0].value, False)
        app.sidebar.toggle[0].set_value(True).run()
        self.assertFalse(app.exception)
        self.assertTrue(app.sidebar.toggle[0].value)
        self.assertEqual(palette(True)["bg"],"#0D1525")
        app.sidebar.radio[0].set_value("Customer").run()
        self.assertFalse(app.exception)
        self.assertTrue(app.sidebar.toggle[0].value)
        app.sidebar.toggle[0].set_value(False).run()
        self.assertFalse(app.exception)
        self.assertFalse(app.sidebar.toggle[0].value)

    def test_regions_filter_kpi_and_reset(self):
        app=AppTest.from_file(str(APP),default_timeout=60).run()
        self.assertFalse(app.exception)
        baseline=app.metric[3].value  # distinct completed orders
        region_choices=app.sidebar.multiselect[0].options
        self.assertTrue(region_choices)
        app.sidebar.multiselect[0].set_value([region_choices[0]]).run()
        self.assertFalse(app.exception)
        limited=app.metric[3].value
        self.assertLessEqual(int(limited.replace(",","")),int(baseline.replace(",","")))
        app.sidebar.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[3].value,baseline)

    def test_reconcile_all_existing_processed_data(self):
        model=load_model(DATA)
        checks=assert_reconciled(model)
        self.assertGreaterEqual(len(checks),10)
        self.assertTrue(checks["Matched"].all())


if __name__=="__main__":
    unittest.main()
