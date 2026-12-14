"""Run with a Hugo production directory as the only argument."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright


def visit(browser, origin, width, root):
    page = browser.new_page(viewport={"width": width, "height": 800},
                            reduced_motion="reduce", service_workers="block")
    page.goto(origin + "/")
    page.keyboard.press("/")
    search = page.locator(".hb-search-input:focus")
    expect(search).to_have_count(1)
    box = page.locator(".hb-search:has(input:focus)")
    options = box.get_by_role("option")
    # Dismiss in the same event turn, before the real index answers.
    search.evaluate("""async input => {
        input.value = 'Book';
        input.dispatchEvent(new Event('input'));
        input.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true}));
        await window.hextraSearch.search('Book');
    }""")
    expect(page.locator('.hb-search-input[aria-expanded=true]')).to_have_count(0)
    page.keyboard.press("/")
    search.fill("Bookings")
    expect(options.first).to_be_visible()
    search.press("ArrowDown")
    expect(box.locator('[aria-selected=true]')).to_be_visible()
    search.fill("")
    expect(search).to_have_attribute("aria-expanded", "false")
    search.press("ArrowDown")
    search.press("Enter")
    expect(page).to_have_url(origin + "/")
    assert search.get_attribute("aria-activedescendant") is None
    page.evaluate("document.fonts.ready")
    close = page.locator(".hb-menu-close")
    assert close.evaluate("""button => {
        const label = document.createRange();
        label.selectNodeContents(button);
        return label.getClientRects().length === 1;
    }""")
    search.fill("requests")
    expect(options.first).to_be_visible()
    search.press("ArrowUp")
    expect(options.last).to_have_attribute("aria-selected", "true")
    title = page.get_by_text("Requests", exact=True)
    requests = options.filter(has=title).first
    expect(requests).to_be_visible()
    for _ in range(options.count()):
        search.press("ArrowDown")
        if requests.get_attribute("aria-selected") == "true":
            break
    expect(requests).to_have_attribute("aria-selected", "true")
    search.press("Enter")
    page.wait_for_url("**/apps/requests/**", timeout=5000)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    brief = page.get_by_role("link", name="Download the Requests brief (Markdown)")
    with page.expect_download() as result:
        brief.click()
    download = result.value
    assert download.suggested_filename == "requests-brief.md"
    assert download.path().read_bytes() == (root / "briefs/requests-brief.md").read_bytes()
    print(width, "PASS", page.url)
    page.close()


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    assert (root / "index.html").is_file()
    handler = partial(SimpleHTTPRequestHandler, directory=root)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch()
        for size in (390, 1280, 320):
            visit(browser, "http://127.0.0.1:" + str(server.server_port), size, root)
        browser.close()
        server.shutdown()
