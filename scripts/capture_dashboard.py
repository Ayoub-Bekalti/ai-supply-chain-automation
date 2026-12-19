"""Capture the running demo UI (never fabricate screenshots). Requires playwright."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser()
parser.add_argument("--url",default="http://127.0.0.1:8000")
parser.add_argument("--output",default="docs/dashboard.png")
a=parser.parse_args()
Path(a.output).parent.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={"width":1440,"height":1200},device_scale_factor=1)
    response=page.goto(a.url,wait_until="networkidle")
    assert response and response.ok and page.get_by_role("heading",name="Supply chain control tower").is_visible()
    page.screenshot(path=a.output,full_page=True)
    browser.close()
