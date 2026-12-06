"""Run browser checks on the extracted distribution, not the source tree."""
from pathlib import Path
import base64
import json
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from playwright.sync_api import sync_playwright

ROOT=Path.cwd()
OUT=ROOT/"browser-review"
OUT.mkdir(exist_ok=True)
def screenshot(page,name):
    data=page.screenshot(path=str(OUT/(name+".jpg")),type="jpeg",quality=65,full_page=True)
    encoded=base64.b64encode(data).decode("ascii")
    for i in range(0,len(encoded),6000):
        print("SCREENSHOT_"+name+"_"+str(i//6000)+" "+encoded[i:i+6000],flush=True)

def check_width(page):
    sizes=page.evaluate("({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})")
    assert sizes["scroll"]<=sizes["width"]+2,sizes
    return sizes

def start():
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(ROOT/"dist"/PACKAGE) as archive:
            archive.extractall(tmp)
        process=subprocess.Popen([sys.executable,"app.py"],cwd=tmp,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(60):
                try:
                    with urllib.request.urlopen(URL,timeout=1) as r:
                        if r.status==200:break
                except OSError:time.sleep(.5)
            else:raise RuntimeError("Package server did not start.")
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True)
                review(browser)
                browser.close()
        finally:
            process.terminate()
            process.wait(timeout=10)

PACKAGE="Bulls-and-Cows.zip"
URL="http://127.0.0.1:8080"
def review(browser):
    page=browser.new_page(viewport={"width":1280,"height":900})
    page.goto(URL)
    page.get_by_role("heading",name="Start a game").wait_for()
    screenshot(page,"setup")
    page.locator("#mode").select_option("computer")
    page.locator("#names").fill("Leo")
    page.get_by_role("button",name="Start game").click()
    page.get_by_role("heading",name="Leo's turn").wait_for()
    page.locator("#guess").fill("1234")
    page.get_by_role("button",name="Check guess").click()
    page.locator("tbody tr").first.wait_for()
    assert page.locator("tbody tr").count() in (1,2)
    assert "1234" in page.locator("tbody").inner_text()
    desktop=check_width(page)
    screenshot(page,"desktop")
    page.set_viewport_size({"width":390,"height":844})
    mobile=check_width(page)
    assert page.locator('.table-wrap').evaluate('(e) => e.scrollWidth <= e.clientWidth+2')
    screenshot(page,"mobile")
    page.get_by_role("button",name="End game / restart").click()
    page.get_by_role("heading",name="Start a game").wait_for()
    page.locator("#mode").select_option("multiplayer")
    page.locator("#names").fill("Leo, Alex")
    page.get_by_role("button",name="Start game").click()
    assert "Alex" in page.locator("aside").inner_text()
    print("BROWSER_CHECK "+json.dumps({"desktop":desktop,"mobile":mobile,"gameplay":"pass","multiplayer_setup":"pass"}))
    page.close()

if __name__=='__main__':start()
