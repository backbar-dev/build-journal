"""Run with Playwright Chromium and the path to a production Journal build."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import sync_playwright


def check(build):
    handler = partial(SimpleHTTPRequestHandler, directory=build)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 320, "height": 844},
                                    reduced_motion="reduce", service_workers="block")
            page.goto(f"http://127.0.0.1:{server.server_port}/apps/website/")
            page.evaluate("document.documentElement.style.fontSize = '200%'")
            page.evaluate("document.fonts.ready")
            top = page.locator(".hb-top")
            page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
            top.wait_for(state="visible", timeout=3000)
            # The floating control must leave the whole footer readable.
            page.wait_for_function("""() => {
                const button = document.querySelector('.hb-top').getBoundingClientRect();
                const footer = document.querySelector('.hb-footer').getBoundingClientRect();
                return footer.top < innerHeight && button.top >= footer.bottom;
            }""", timeout=3000)
            top.focus()
            page.keyboard.press("Enter")
            page.wait_for_function("window.scrollY === 0 && document.activeElement.id === 'content'",
                                   timeout=3000)
            browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(strict=True))
