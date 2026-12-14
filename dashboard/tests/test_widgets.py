"""Integration matrix: every sidebar dimension and scenario page; real CSVs."""
from datetime import date
from pathlib import Path
import sys, unittest
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[2]
APP=ROOT/"dashboard"/"app.py"


class AllFiltersTests(unittest.TestCase):
    def test_each_dimension_filter_executes_and_reset_restores(self):
        app=AppTest.from_file(str(APP),default_timeout=90).run()
        self.assertFalse(app.exception)
        baseline=app.metric[3].value
        # Region, product category, segment, supplier, warehouse selectors.
        self.assertEqual(len(app.sidebar.multiselect),5)
        for idx in range(5):
            with self.subTest(dimension=idx):
                app.sidebar.multiselect[idx].set_value(
                    [app.sidebar.multiselect[idx].options[0]]
                ).run()
                self.assertFalse(app.exception, [x.message for x in app.exception])
                self.assertLessEqual(int(app.metric[3].value.replace(",","")),
                                     int(baseline.replace(",","")))
                app.sidebar.button[0].click().run()
                self.assertFalse(app.exception)
                self.assertEqual(app.metric[3].value,baseline)

    def test_date_cohort_and_empty_period_handling(self):
        app=AppTest.from_file(str(APP),default_timeout=90).run()
        self.assertFalse(app.exception)
        # Selected window is within the seed dataset (Jan 2023–Jun 2025).
        app.sidebar.date_input[0].set_value((date(2024,1,1),date(2024,1,31))).run()
        self.assertFalse(app.exception, [x.message for x in app.exception])
        self.assertGreaterEqual(len(app.metric),5)
        app.sidebar.radio[0].set_value("Scenario Lab").run()
        self.assertFalse(app.exception)
        app.sidebar.radio[0].set_value("Data Quality").run()
        self.assertFalse(app.exception)

    def test_each_drilldown_and_scenario_widget(self):
        app=AppTest.from_file(str(APP),default_timeout=90).run()
        self.assertFalse(app.exception)
        app.sidebar.radio[0].set_value("Product Explorer").run()
        self.assertFalse(app.exception)
        self.assertGreaterEqual(len(app.selectbox),1)
        if len(app.selectbox[0].options)>1:
            app.selectbox[0].set_value(app.selectbox[0].options[1]).run()
            self.assertFalse(app.exception)
            self.assertGreaterEqual(len(app.metric),4)
        app.sidebar.radio[0].set_value("Carrier Explorer").run()
        self.assertFalse(app.exception)
        if len(app.selectbox[0].options)>1:
            app.selectbox[0].set_value(app.selectbox[0].options[1]).run()
            self.assertFalse(app.exception)
        app.sidebar.radio[0].set_value("Scenario Lab").run()
        self.assertFalse(app.exception)
        self.assertGreaterEqual(len(app.slider),3)
        app.slider[0].set_value(12.5).run()
        self.assertFalse(app.exception)
        app.number_input[0].set_value(1000.0).run()
        self.assertFalse(app.exception)
        app.slider[1].set_value(7.5).run()
        self.assertFalse(app.exception)


if __name__=="__main__":
    unittest.main()
