"""Optional real-browser smoke test. Run from the repository root with Chrome."""

import subprocess
import sys
import time
from urllib.request import urlopen

from playwright.sync_api import sync_playwright


def check(page):
    page.goto("http://127.0.0.1:18764")
    page.wait_for_function("document.querySelector('#counter').textContent === '18 / 64'")
    page.wait_for_timeout(300)
    page.screenshot(path="runs/visualizer.png", full_page=True)
    assert page.locator(".tile").count() == 64
    page.click("#back")
    assert page.inner_text("#counter") == "17 / 64"
    page.click("#next")
    page.click("#play")
    page.click('[aria-label="Pause"]')
    page.click("#reset")
    for field in ("rows", "cols"):
        page.fill("#" + field, "5")
        page.press("#" + field, "Tab")
    page.click('[aria-label="Row 0, column 2"]')
    page.click("#search")
    with page.expect_response("**/api/solve") as received:
        page.click("#run")
    events = received.value.json()["events"]
    page.click('[aria-label="Pause"]')
    page.click("#next")
    assert page.locator(".choice").count()
    undo = next(i+1 for i, e in enumerate(events) if e["kind"] == "BACKTRACK")
    page.locator("#seek").evaluate(
        "(s, n) => {s.value = n; s.dispatchEvent(new Event('input'))}", undo)
    assert page.locator(".undo.tile").count() == 1
    page.click("#back")
    assert page.locator(".undo.tile").count() == 0
    page.select_option("#speed", "30×")
    page.click("#play")
    page.wait_for_function("document.querySelector('#description').textContent === 'Tour complete'")
    assert page.locator(".tile.alt").count() > 0
    page.click("#solution")
    page.locator("#seek").press("End")
    assert page.inner_text("#counter") == "25 / 25"
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.wait_for_timeout(300)
    page.screenshot(path="runs/mobile.png", full_page=True)
    page.click("#compare")
    page.wait_for_selector("tbody button")
    assert page.locator("tbody tr").count() == 4
    page.locator("tbody button").nth(1).click()
    assert page.inner_text("#status") == "Exhausted"
    page.click("#pairToggle")
    page.locator("#pairStep").press("End")
    assert page.locator("#pair .current").count() == 2
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.set_viewport_size({"width":1366,"height":850})
    page.wait_for_timeout(300)
    page.screenshot(path="runs/compare.png", full_page=True)
    page.click("#visual")
    assert not page.is_visible("#comparison")


if __name__ == "__main__":
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app:app",
                               "--port", "18764", "--log-level", "warning"])
    try:
        for _ in range(50):
            if server.poll() is not None:
                raise RuntimeError("Server failed to start")
            try:
                with urlopen("http://127.0.0.1:18764/api/health", timeout=1):
                    break
            except OSError:
                time.sleep(.1)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": 1366, "height": 850})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.set_default_timeout(5000)
            check(page)
            assert not errors, errors
            browser.close()
    finally:
        server.terminate()
        server.wait()
