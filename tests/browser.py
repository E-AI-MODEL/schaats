"""Browser checks. Run against npm start with Playwright and Chromium installed."""
import json
import math
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("SCHAATS_TEST_URL", "http://127.0.0.1:8080/")
CHROMIUM = os.environ.get("SCHAATS_CHROMIUM", "/usr/bin/chromium")
ENGINE = os.environ.get("SCHAATS_BROWSER", "chromium")
OUT = Path(os.environ.get("SCHAATS_TEST_OUTPUT", "test-results"))
OUT.mkdir(exist_ok=True)


def run():
    with sync_playwright() as p:
        browser = p.webkit.launch() if ENGINE == "webkit" else p.chromium.launch(executable_path=CHROMIUM, args=["--no-sandbox", "--use-fake-device-for-media-stream"])
        for width, height in [(390, 844), (1440, 1000), (667, 375)]:
            context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1, permissions=["camera"] if ENGINE == "chromium" else [])
            page = context.new_page()
            errors, external = [], []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("request", lambda r: external.append(r.url) if not r.url.startswith(BASE.split('/schaats/')[0].rstrip('/')) and not r.url.startswith(("blob:", "data:")) else None)
            page.goto(BASE)
            assert page.locator("#measure").is_disabled()
            assert page.locator("#save").is_disabled()
            page.locator("#demo").click()
            assert "23,0" in page.locator("#radius-metric").inner_text()
            assert "Rekenvoorbeeld" in page.locator("#status-title").inner_text()
            assert page.locator("#source-tag").inner_text() == "REKENVOORBEELD"
            page.locator("#save").click()
            assert page.locator(".record").count() == 1
            with page.expect_download() as downloaded:
                page.locator("#export").click()
            data = json.loads(Path(downloaded.value.path()).read_text())
            assert data["demo"] is True and data["status"] == "experimental"
            assert data["calibration"]["lensCorrection"] is False
            # A changed target must invalidate old results before any new calculation.
            page.locator("#radius").fill("24")
            assert page.locator("#save").is_disabled()
            assert page.locator("#radius-metric").inner_text() == "-"
            page.locator("#measure").click()
            assert page.locator("#save").is_enabled()
            assert "24" in page.locator("#target-metric").inner_text()
            # A machine must be stopped before a measurement may be started.
            page.locator("#mode").select_option("machine")
            assert page.locator("#measure").is_disabled()
            page.locator("#machine-stopped").check()
            assert page.locator("#measure").is_enabled()
            page.locator("#measure").click()
            page.locator("#machine-stopped").uncheck()
            assert page.locator("#save").is_disabled()
            # Changes to reference geometry invalidate corner selection.
            page.locator("#ref-width").fill("350")
            assert page.locator("#measure").is_disabled()
            assert page.locator("#pick-edge").is_disabled()
            # Invalid imports never alter the current frame or execute HTML.
            page.locator("#import").set_input_files({"name": "bad.json", "mimeType": "application/json", "buffer": b'{"schema":"<script>throw 1</script>"}'})
            expect(page.locator("#history-status")).to_contain_text("Import niet gelukt")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"Horizontal overflow at {width}"
            # Restore a useful result for layout inspection.
            page.locator("#mode").select_option("manual")
            page.locator("#radius").fill("23")
            page.locator("#demo").click()
            # Matching world geometry must also match on the calibrated image.
            measured = [[float(v) for v in pair.split(",")] for pair in page.locator("#overlay .overlay-line").get_attribute("points").split()]
            target = [[float(v) for v in pair.split(",")] for pair in page.locator("#overlay .overlay-target").get_attribute("points").split()]
            assert len(measured) == len(target) == 401
            assert max(math.dist(a, b) for a, b in zip(measured, target)) < .001
            assert page.locator("#delta-metric").inner_text() == "0,000 mm"
            # A fresh source or edge must never carry an earlier comparison forward.
            compare = page.locator(".record").get_by_role("button", name="Vergelijk", exact=True)
            compare.click()
            assert page.locator('#chart polyline[stroke="#98a9b5"]').count() == 1
            page.locator("#demo").click()
            assert page.locator('#chart polyline[stroke="#98a9b5"]').count() == 0
            compare.click()
            page.locator("#pick-edge").click()
            assert page.locator('#chart polyline[stroke="#98a9b5"]').count() == 0
            page.locator("#demo").click()
            page.evaluate("window.scrollTo(0,0)")
            page.screenshot(path=str(OUT / f"schaats-{width}.png"), full_page=True)
            # A synthetic browser camera exercises acquisition and calibration reset.
            # This does not test a physical phone camera or real skate accuracy.
            if ENGINE == "chromium":
                page.locator("#camera").click()
                expect(page.locator("#source-tag")).to_have_text("CAMERA")
                expect(page.locator("#freeze")).to_be_enabled()
                assert page.locator("#measure").is_disabled()
                assert page.locator("#save").is_disabled()
                page.locator("#freeze").click()
                expect(page.locator("#freeze")).to_have_text("Camera weergeven")
                page.locator("#camera").click()
                expect(page.locator("#status-title")).to_have_text("Camera gesloten")
            assert not errors, errors
            assert not external, external
            print(f"PASS {ENGINE} {width}x{height}: demo, edge measurement, target change, machine stop, import, export, storage, no overflow; fake camera: {ENGINE == 'chromium'}")
            context.close()
        browser.close()


if __name__ == "__main__":
    run()
