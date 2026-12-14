"""Real Chromium browser smoke test for Streamlit UI and dark-mode contrast.

Run with a running local app:
    python -m pip install playwright
    python -m playwright install chromium
    python dashboard/tests/browser_e2e.py

Uses the Playwright-provided Chromium engine; no network APIs or customer data.
"""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

URL=os.getenv("BM_DASHBOARD_URL","http://127.0.0.1:8501")
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"dashboard"/"test-artifacts"
PAGES=("Executive","Inventory","Warehouse","Supplier","Shipping","Customer",
       "Product Explorer","Carrier Explorer","Scenario Lab","Data Quality")


def assert_visible_text(sidebar, text):
    element=sidebar.get_by_text(text, exact=True).first
    element.wait_for(state="visible",timeout=30000)
    if not element.is_visible():
        raise AssertionError(f"Missing visible sidebar element: {text}")


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as play:
        browser=play.chromium.launch(headless=True,args=["--no-sandbox"])
        page=browser.new_page(viewport={"width":1700,"height":1050},device_scale_factor=1)
        errors=[]
        page.on("pageerror",lambda error: errors.append(str(error)))
        page.goto(URL,wait_until="domcontentloaded",timeout=60000)
        heading=page.get_by_text("Retail Supply Chain Intelligence",exact=True).first
        heading.wait_for(state="visible",timeout=60000)
        sidebar=page.locator('[data-testid="stSidebar"]')
        assert_visible_text(sidebar,"Executive")
        page.get_by_text("Executive overview",exact=True).wait_for(timeout=30000)
        # Measure actual CSS colors (not screenshot pixel guesses).
        app=page.locator(".stApp").first
        light_bg=app.evaluate("(node) => getComputedStyle(node).backgroundColor")
        light_text=page.locator('[data-testid="stMetricValue"]').first.evaluate(
            "(node) => getComputedStyle(node).color")
        print("Light background/text:",light_bg,light_text)
        page.screenshot(path=str(OUT/"executive-light.png"),full_page=True)

        # Toggles in Streamlit may be rendered as checkbox, switch or label:
        toggle=sidebar.get_by_text("Dark mode",exact=False).first
        toggle.click()
        page.wait_for_timeout(700)
        dark_bg=app.evaluate("(node) => getComputedStyle(node).backgroundColor")
        dark_text=page.locator('[data-testid="stMetricValue"]').first.evaluate(
            "(node) => getComputedStyle(node).color")
        if light_bg==dark_bg or light_text==dark_text:
            raise AssertionError(f"Theme did not change: {light_bg}/{light_text} vs {dark_bg}/{dark_text}")
        print("Dark background/text:",dark_bg,dark_text)
        page.screenshot(path=str(OUT/"executive-dark.png"),full_page=True)

        # Navigate all pages with theme still enabled; app exceptions must not
        # appear. Test only labels known to exist, not dynamic totals.
        for name in PAGES[1:]:
            sidebar.get_by_text(name,exact=True).first.click()
            page.wait_for_timeout(400)
            assert_visible_text(sidebar,name)
            if page.locator('[data-testid="stException"]').count():
                raise AssertionError(f"Streamlit exception on {name}")
            if page.get_by_text("Source data cannot be loaded safely",exact=False).count():
                raise AssertionError(f"Failed dataset load on {name}")
            print("PASS route:",name)
        # A second theme switch and state persistence check.
        toggle=sidebar.get_by_text("Dark mode",exact=False).first
        toggle.click()
        page.wait_for_timeout(300)
        back=app.evaluate("(node) => getComputedStyle(node).backgroundColor")
        if back!=light_bg:
            raise AssertionError("Theme did not return to original light background")
        if errors:
            raise AssertionError("Javascript errors: "+" | ".join(errors[:5]))
        print("Browser smoke test PASS")
        browser.close()


if __name__=="__main__":
    run()
