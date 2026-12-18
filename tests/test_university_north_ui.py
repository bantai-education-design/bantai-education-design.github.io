import asyncio
import functools
import hashlib
import json
import os
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
UNI_DIR = ROOT / "tools" / "university-database"
NORTH_DIR = UNI_DIR / "north"
PREFS = ["hokkaido", "aomori", "iwate", "miyagi", "akita", "yamagata", "fukushima"]
VIEWPORTS = [1366, 1280, 1024, 768, 375, 320]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def verify_manifest_hashes():
    manifest = json.loads((NORTH_DIR / "source-sync-manifest.json").read_text(encoding="utf-8"))
    sha_map = manifest["sha256"]
    assert manifest["count"] == 92, f"Expected count 92, got {manifest['count']}"
    assert len(sha_map) == 94, f"Expected 94 tracked files in manifest, got {len(sha_map)}"
    for rel, expected in sha_map.items():
        fp = UNI_DIR / rel
        assert fp.exists(), f"Missing tracked data file: {fp}"
        raw = fp.read_bytes()
        actual_raw = hashlib.sha256(raw).hexdigest()
        actual_lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        assert expected in (actual_raw, actual_lf), f"SHA256 mismatch for {rel}: {actual_raw} / {actual_lf} != {expected}"
    print(f"[PASS] SHA256 integrity verified for all {len(sha_map)} synced data files.")


def verify_static_files():
    for html_path in [
        NORTH_DIR / "index.html",
        NORTH_DIR / "detail.html",
        UNI_DIR / "index.html",
        *[UNI_DIR / p / "index.html" for p in PREFS],
        *[UNI_DIR / p / "detail.html" for p in PREFS],
    ]:
        assert html_path.exists(), f"Missing HTML: {html_path}"
    for p in PREFS:
        idx_html = (UNI_DIR / p / "index.html").read_text(encoding="utf-8")
        assert f"../north/?pref={p}" in idx_html, f"Redirect target missing in {p}/index.html"
        det_html = (UNI_DIR / p / "detail.html").read_text(encoding="utf-8")
        assert "../north/detail.html" in det_html, f"Detail redirect missing in {p}/detail.html"
    print("[PASS] Static HTML structure and 7 prefecture redirect files verified.")


async def run_browser_checks(shot_dir: str | None = None):
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(ROOT)))
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"

    async with async_playwright() as p:
        browser = await p.chromium.launch()

        async def open_page(path: str, width: int, height: int = 900):
            page = await browser.new_page(viewport={"width": width, "height": height})
            page_errs = []
            console_errs = []
            page.on("pageerror", lambda e: page_errs.append(str(e)))
            page.on(
                "console",
                lambda m: console_errs.append(m.text) if m.type == "error" else None,
            )
            await page.route(
                "**/*",
                lambda r: r.abort()
                if any(x in r.request.url for x in ["googletagmanager", "karte.io", "fonts.g", "unsplash.com"])
                else r.continue_(),
            )
            await page.goto(base + path, wait_until="load")
            return page, page_errs, console_errs

        # 1. Six viewports horizontal overflow & render check
        for path, wait_sel, tag in [
            ("/tools/university-database/north/", '.tokyo-card[data-card-ready="true"]', "north_index"),
            ("/tools/university-database/north/detail.html?id=u010001", ".detail-hero h1", "north_detail"),
            ("/tools/university-database/", ".uni-north-panel", "uni_top"),
        ]:
            for w in VIEWPORTS:
                page, pe, ce = await open_page(path, w)
                await page.locator(wait_sel).first.wait_for(state="visible", timeout=15000)
                await page.wait_for_timeout(400)
                overflow = await page.evaluate(
                    "document.documentElement.scrollWidth > window.innerWidth"
                )
                assert not pe, f"{tag}@{w}px pageerror: {pe}"
                real_ce = [e for e in ce if "ERR_FAILED" not in e]
                assert not real_ce, f"{tag}@{w}px console error: {real_ce}"
                assert not overflow, f"{tag}@{w}px horizontal overflow detected"
                if shot_dir and (
                    (tag == "north_index" and w in (1280, 375))
                    or (tag == "north_detail" and w == 1280)
                    or (tag == "uni_top" and w == 1280)
                ):
                    await page.screenshot(
                        path=os.path.join(shot_dir, f"{tag}_{w}.png"),
                        full_page=True,
                    )
                await page.close()
        print(f"[PASS] All {len(VIEWPORTS)} viewports verified with 0 overflow & 0 JS errors across 3 entry points.")

        # 2. Functional workflow checks on north/index.html
        page, pe, _ = await open_page("/tools/university-database/north/", 1280)
        await page.wait_for_function(
            "document.querySelectorAll('.tokyo-card[data-card-ready=\"true\"]').length === 24",
            timeout=15000,
        )
        assert "92" in await page.locator("#tokyo-result-count").inner_text()

        # Prefecture chip -> 宮城県 (15)
        await page.locator('#pref-filters [data-pref="宮城県"]').click()
        assert "15" in await page.locator("#tokyo-result-count").inner_text()

        # Type chip -> 国立 (2 in Miyagi)
        await page.locator('#type-filters [data-type="national"]').click()
        assert "2" in await page.locator("#tokyo-result-count").inner_text()

        # Clear filters -> back to 92
        await page.locator("#clear-filters").click()
        assert "92" in await page.locator("#tokyo-result-count").inner_text()

        # Field discovery card -> tech
        await page.locator('.discovery-card[data-field="tech"]').click()
        tech_count = await page.locator("#tokyo-result-count").inner_text()
        assert not tech_count.startswith("該当 92校") and "該当" in tech_count
        await page.locator("#clear-filters").click()

        # Quick search -> 看護
        await page.locator('[data-query="看護"]').click()
        assert "看護" in await page.locator("#active-filters-list").inner_text()
        await page.locator("#clear-filters").click()

        # Advanced filters: status=stopped -> 1 school (電動モビリティシステム専門職大学)
        await page.locator("#advanced-filters summary").click()
        await page.locator('#status-filters [data-status="stopped"]').click()
        assert "1" in await page.locator("#tokyo-result-count").inner_text()
        assert "電動モビリティシステム専門職大学" in await page.locator("#tokyo-grid").inner_text()
        await page.locator("#clear-filters").click()

        # Qualification filter
        qual_opts = await page.locator("#qual-select option").count()
        assert qual_opts > 15, f"Expected populated qualification options, got {qual_opts}"
        await page.select_option("#qual-select", "医師")
        assert "該当" in await page.locator("#tokyo-result-count").inner_text()
        await page.locator("#clear-filters").click()

        # Campus toggle: Hokkaido has multi-pref campus schools (e.g. Aomori/Yamagata? Wait: Hokkaido=20? Actually Aomori/Tokyo/Chiba/Kyoto)
        await page.locator('#pref-filters [data-pref="北海道"]').click()
        hokkaido_only = await page.locator("#tokyo-result-count").inner_text()
        assert "38" in hokkaido_only

        # Compact view toggle + sort by students-desc
        await page.locator('#view-mode-switch [data-view-mode="compact"]').click()
        assert await page.locator("#tokyo-grid.is-compact-view").count() == 1
        await page.select_option("#sort-select", "students-desc")
        first_title = await page.locator("#tokyo-grid .tokyo-card h3").first.inner_text()
        assert "北海道大学" in first_title, f"Expected 北海道大学 first by student count, got {first_title}"
        await page.locator('#view-mode-switch [data-view-mode="card"]').click()
        await page.locator("#clear-filters").click()

        # Guided discovery 5-question flow
        await page.locator("#guided-toggle-btn").click()
        await page.select_option("#guided-field", "health")
        await page.select_option("#guided-pref", "北海道")
        await page.wait_for_timeout(150)
        assert await page.locator("#guided-preview-list .guided-preview-card").count() >= 1
        await page.locator("#guided-apply-btn").click()
        assert "北海道" in await page.locator("#active-filters-list").inner_text()
        await page.locator("#clear-filters").click()

        # Favorites & personal memo
        await page.locator('#tokyo-grid [data-fav-toggle]').first.click()
        assert "1" in await page.locator(".header-fav .fav-count").inner_text()

        # Compare modal with Hakodate University (u010017 has null admission_fee & annual_tuition -> must NOT show "0円")
        await page.goto(
            f"{base}/tools/university-database/north/?compare=u010001,u010017",
            wait_until="load",
        )
        await page.locator("#compare-dialog[open]").wait_for(state="visible", timeout=15000)
        cmp_text = await page.locator("#compare-table-wrap").inner_text()
        assert "北海道大学" in cmp_text and "函館大学" in cmp_text
        assert "入学料 0円" not in cmp_text and "授業料 0円" not in cmp_text, "Null tuition rendered as 0円 in compare modal!"
        await page.locator("#compare-diff-checkbox").check()
        assert await page.locator(".compare-table tbody tr").count() >= 2
        await page.locator(".compare-dialog-close").click()
        assert not pe, f"Page errors during functional tests: {pe}"
        await page.close()
        print("[PASS] Functional search, filters, guided discovery, favorites, and compare verified.")

        # 3. Prefecture redirect flow (/hokkaido/ -> /north/?pref=hokkaido -> 38 universities)
        page, pe, _ = await open_page("/tools/university-database/hokkaido/", 1280)
        await page.wait_for_url("**/tools/university-database/north/?pref=hokkaido", timeout=15000)
        await page.wait_for_function(
            "document.querySelectorAll('.tokyo-card[data-card-ready=\"true\"]').length === 24",
            timeout=15000,
        )
        assert "38" in await page.locator("#tokyo-result-count").inner_text()
        assert not pe
        await page.close()
        print("[PASS] Prefecture redirect (/hokkaido/ -> /north/?pref=hokkaido) verified.")

        # 4. Detail pages (u010001 北海道大学, u010011 名寄市立大学 multi-tuition, u010017 函館大学 null fee)
        for uid, expected_name, must_contain, must_not in [
            ("u010001", "北海道大学", ["817,800円", "17,950人", "札幌", "出典・最終確認日"], ["入学料 0円"]),
            ("u010011", "名寄市立大学", ["社会福祉学科", "栄養学科", "看護学科"], []),
            ("u010017", "函館大学", ["1,272,000円", "未確認"], ["\n0円"]),
        ]:
            page, pe, _ = await open_page(f"/tools/university-database/north/detail.html?id={uid}", 1280)
            await page.locator(".detail-hero h1").wait_for(state="visible", timeout=15000)
            body = await page.locator("#detail-root").inner_text()
            assert expected_name in body, f"{uid}: missing {expected_name}"
            for needle in must_contain:
                assert needle in body, f"{uid}: missing {needle}"
            for bad in must_not:
                assert bad not in body, f"{uid}: forbidden text {bad!r}"
            assert await page.locator(".complete-section").count() >= 8
            assert not pe
            await page.close()
        print("[PASS] Detail pages (u010001, u010011, u010017) verified.")

        await browser.close()
    server.shutdown()


def main():
    shot_dir = os.environ.get("SHOT_DIR")
    if shot_dir:
        os.makedirs(shot_dir, exist_ok=True)
    verify_manifest_hashes()
    verify_static_files()
    asyncio.run(run_browser_checks(shot_dir))


if __name__ == "__main__":
    main()
