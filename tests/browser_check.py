"""Optional smoke test with Playwright and an installed Chrome browser."""

import csv
import math
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

REPORTS = Path(__file__).resolve().parents[1] / "reports"


def check_predictions(page):
    with (REPORTS / "sensitivity.csv").open(encoding="utf8") as stream:
        expected = list(csv.DictReader(stream))
    actual = page.evaluate(
        """rows => rows.map(row => {
            state.variant = row.variant;
            state.light = row.light_schedule;
            state.g = scenarios[row.scenario];
            const r = response(row.trait,row.line);
            return {
                evidence_status:r.status, estimate_mm:r.estimate, retained_pct:r.retained,
                lower:r.range?.[0], upper:r.range?.[1],
                retained_low:r.pctRange?.[0], retained_high:r.pctRange?.[1]
            };
        })""",
        expected,
    )
    for ref, result in zip(expected, actual, strict=True):
        assert result["evidence_status"] == ref["evidence_status"]
        for key in ("estimate_mm", "retained_pct", "lower", "upper", "retained_low", "retained_high"):
            if ref[key] == "NA":
                assert result.get(key) is None
            else:
                assert math.isclose(float(ref[key]), result[key], rel_tol=1e-8, abs_tol=1e-9), (ref, result)
    page.click("#reset")
    print(len(expected), "dashboard rows match sensitivity.csv")


def check_dashboard(page):
    page.goto((REPORTS / "dashboard.html").as_uri())
    check_predictions(page)
    for width in [1340, 768, 380]:
        page.set_viewport_size({"width": width, "height": 900})
        for name in ["comparison", "validation", "simulator"]:
            page.click(f'[data-view="{name}"]')
            assert page.is_visible("#" + name)
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (name, width)
        assert page.locator("#curve circle").count() >= 12
        page.click('[data-destination="Super-Earth B"]')
        assert page.inner_text("#status").lower() == "withheld"
        page.click('[data-destination="Onboard"]')
        assert page.inner_text("#summary").count("100.0%") == 6
        page.click('[data-destination="Orbital"]')
        assert page.inner_text("#status").lower() == "measured"
        page.click("#reset")
    page.click('[data-light="Blue"]')
    page.click('[data-line="phyA"]')
    page.fill("#gravity", "0.625")
    page.press("#gravity", "Enter")
    assert page.inner_text("#place") == "Custom"
    page.click('[data-unit="pct"]')
    assert "%" in page.text_content("#curve")
    page.click("#motion")
    page.click("#sweep")
    page.wait_for_function("state.g > 0 && state.g < 0.1")
    page.click("#sweep")
    page.click("summary")
    page.select_option("#variant", "weighted")
    page.select_option("#shootModel", "M2")
    page.fill("#mass", "6")
    page.fill("#radius", "2")
    page.click("#planetForm button")
    assert page.input_value("#gravity") == "1.5"
    page.click("#reset")
    for name, n in [("simulator", 2), ("comparison", 6), ("validation", 32)]:
        page.click(f'[data-view="{name}"]')
        with page.expect_download() as downloaded:
            page.click("#export")
        with downloaded.value.path().open(encoding="utf-8-sig") as file:
            rows = list(csv.DictReader(file))
        assert len(rows) == n
        if name == "simulator":
            assert math.isclose(float(rows[0]["estimate_mm"]), 1.718)
    page.click(".report")
    assert page.url.endswith("/index.html")
    page.click('a[href="dashboard.html"]')
    assert page.url.endswith("/dashboard.html")


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1340, "height": 960})
    errors = []
    page.on("pageerror", lambda exc: errors.append(exc))
    page.goto((Path(__file__).resolve().parents[1] / "reports/index.html").as_uri())
    if "--preview" in sys.argv:
        page.screenshot(path="preview.png")
    for width in [1340, 380]:
        page.set_viewport_size({"width": width, "height": 900})
        for light in page.locator("button[data-group=light]").all():
            light.click()
            for j, button in enumerate(
                page.locator("button[data-group=destination]").all()
            ):
                button.click()
                panel = page.locator(".destination:visible")
                assert panel.count() == 1
                assert light.inner_text() in panel.locator("h3").inner_text()
                if j >= 4:
                    assert "Withheld" in panel.inner_text()
                else:
                    assert panel.locator("tbody tr").count() == 6
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert page.evaluate(
            "Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)"
        )
    check_dashboard(page)
    assert not errors, errors
    browser.close()
    print("Report and dashboard browser checks passed")
