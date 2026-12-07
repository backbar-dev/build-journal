#!/usr/bin/env python3
"""Independent review checks for build-journal PR #1 (C20: a page per app).

Written from the C20 design, not from the pull request's description. Each
check builds the site with Hugo into a temporary directory outside the
repository and reads the built pages.

  python3 testdata/review/check_pr1.py --hugo /path/to/hugo \
      --examples ../backbar-examples [--browser]

--examples is a checkout of backbar-dev/examples holding the records the
site was synced from (club/c21 at the time of review). --browser adds the
Playwright checks (Chromium): the copy button with JavaScript on and off,
no sideways scroll at 390 px, and no console errors.

Exit status 0 when every check passes, 1 otherwise.
"""
from __future__ import annotations

import argparse
import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def hostile(field: str) -> str:
    return f'<script>alert("{field}")</script><img src=x onerror=alert("{field}")>'
FAILS: list[str] = []
PASSES = 0


def check(ok: bool, what: str) -> None:
    global PASSES
    if ok:
        PASSES += 1
    else:
        FAILS.append(what)
        print(f"FAIL {what}")


def build(src: str, hugo: str, git: bool = True) -> str:
    out = tempfile.mkdtemp(prefix="review-pr1-out-")
    cmd = [hugo, "--quiet", "--environment", "production", "--source", src,
           "--destination", out, "--cleanDestinationDir"]
    if not git:  # a temporary copy has no Git history
        cmd.append("--enableGitInfo=false")
    subprocess.run(cmd, check=True)
    return out


def copy_repo() -> str:
    dst = tempfile.mkdtemp(prefix="review-pr1-src-")
    shutil.copytree(ROOT, dst, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(".git", "public", "resources", "testdata"))
    return dst


def soup(out: str, rel: str) -> BeautifulSoup:
    with open(os.path.join(out, rel), encoding="utf-8") as f:
        return BeautifulSoup(f.read(), "html.parser")


def text(node) -> str:
    return re.sub(r"\s+", " ", node.get_text(" ")).strip()


def section(s: BeautifulSoup, hid: str) -> str:
    """The visible text from the h2 with this id up to the next h2."""
    h = s.find("h2", id=hid)
    if h is None:
        return ""
    parts = []
    for sib in h.next_siblings:
        if getattr(sib, "name", None) == "h2":
            break
        if getattr(sib, "name", None):
            parts.append(text(sib))
    return " ".join(parts)


def fact(s: BeautifulSoup, label: str) -> str:
    for div in s.select("dl.jr-facts--app > div"):
        if text(div.dt) == label:
            return text(div.dd)
    return "<missing cell>"


def load_json(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# --- 1. Figures on each app page agree with the records ---------------------

def check_app_pages(out: str, src: str, examples: str | None) -> None:
    apps = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(src, "data", "apps", "*.json")))
    check({"requests", "register", "bookings"} <= set(apps), f"apps include requests, register, bookings (have {apps})")
    for app in apps:
        a = load_json(os.path.join(src, "data", "apps", app + ".json"))
        r = load_json(os.path.join(src, "data", "builds", a["latest"] + ".json"))
        page = os.path.join("apps", app, "index.html")
        check(os.path.exists(os.path.join(out, page)), f"{app}: page built")
        if not os.path.exists(os.path.join(out, page)):
            continue
        s = soup(out, page)
        where = f"{app} ({page})"

        # Facts grid: the same cells in the same order on every app.
        labels = [text(d.dt) for d in s.select("dl.jr-facts--app > div")]
        check(labels[:6] == ["Development time", "AI expenditure", "Human decisions", "Checks that failed first",
                             "Source", "Handover declaration"], f"{where}: facts grid order {labels}")

        # Development time.
        m = r["timing"].get("wall_clock_minutes")
        check(fact(s, "Development time") == f"{m} minutes, in round {r['round']}",
              f"{where}: development time {fact(s, 'Development time')!r} vs record {m}")

        # Expenditure: priced from the record, recomputed from tokens x rate.
        x = r.get("expenditure")
        check(x == a.get("expenditure"), f"{where}: data/apps expenditure equals the build record's")
        if x and x.get("outcome") == "measured":
            t = x["tokens"]
            rate = x["cost"]["rates"][0]["per_million_tokens"]
            recomputed = sum(t[k] * rate[k] for k in rate) / 1e6
            check(abs(recomputed - x["cost"]["amount"]) < 0.00005,
                  f"{where}: cost {x['cost']['amount']} recomputes to {recomputed:.4f}")
            want = f"US${x['cost']['amount']:.2f}"
            check(want in fact(s, "AI expenditure"), f"{where}: fact shows {want}")
            body = section(s, "expenditure")
            check(want in body, f"{where}: expenditure section shows {want}")
            inp = t["input"] + t["cache_write_5m"] + t["cache_write_1h"] + t["cache_read"]
            for n, name in ((t["output"], "output"), (inp, "input"), (t["cache_read"], "cache read")):
                check(f"{n:,}" in body, f"{where}: expenditure section shows {name} tokens {n:,}")
            check(f"over {t['messages']} responses" in body, f"{where}: responses {t['messages']}")
            check(x["cost"]["rates"][0]["model"] in body, f"{where}: rate's model named")
            check(x["session_day"] >= x["cost"]["rates"][0]["in_effect_from"],
                  f"{where}: rate in effect on the session's day")
        else:
            check("Not yet available" in fact(s, "AI expenditure"), f"{where}: missing expenditure cell says not yet available")
            check("Not yet available" in section(s, "expenditure"), f"{where}: missing expenditure section says not yet available")
        check(not re.search(r"US\$0\.00\b", text(s)), f"{where}: no US$0.00 shown")

        # Human decisions: count and every decision's text, in order.
        decs = r.get("decisions") or []
        check(fact(s, "Human decisions").startswith(f"{len(decs)},"), f"{where}: decisions count {len(decs)}")
        body = section(s, "decisions")
        for d in decs:
            check(re.sub(r"\s+", " ", d["text"]) in body, f"{where}: decision {d['number']} shown")
        hard = sum(1 for d in decs if d["hard"])
        check(body.count("Hard to undo") == hard, f"{where}: {hard} decisions labelled hard to undo")
        if not decs:
            check("Not yet available" in body or "No decision" in body, f"{where}: empty decisions said, not hidden")

        # Checks that failed first.
        ff = r.get("first_failures") or []
        check(fact(s, "Checks that failed first") == str(len(ff)), f"{where}: first failures count {len(ff)}")
        body = section(s, "first-failures")
        for f in ff:
            check(f["check"] in body, f"{where}: first failure {f['check']!r} shown")

        # Source and handover: not yet available until published.
        src_url = (r["links"].get("source") or {}).get("url")
        if src_url:
            check(s.find("a", href=src_url) is not None, f"{where}: source link present")
        else:
            check(fact(s, "Source") == "Not yet available", f"{where}: source cell not yet available")
            check("Not yet available. The source" in section(s, "source"), f"{where}: source row not yet available")
        check(fact(s, "Handover declaration") == "Not yet available", f"{where}: handover cell not yet available")
        check("#44" in section(s, "source"), f"{where}: handover row names vps-app-template #44")

        # Brief with a copy button, the button hidden without JavaScript.
        brief = a.get("brief")
        if examples:
            spec = os.path.join(examples, app, "SPEC.md")
            if os.path.exists(spec):
                with open(spec, encoding="utf-8") as fh:
                    mm = re.search(r"^## Brief[^\n]*\n(.*?)(?=^## |\Z)", fh.read(), re.M | re.S)
                check(mm is not None and mm.group(1).strip() == brief, f"{where}: brief equals {app}/SPEC.md")
        if brief:
            pre = s.find("pre", id=f"brief-{app}")
            check(pre is not None and pre.get_text() == brief, f"{where}: copy source equals the brief exactly")
            btn = s.find("button", attrs={"data-copy": f"brief-{app}"})
            check(btn is not None and btn.has_attr("hidden"), f"{where}: copy button present and hidden by default")
        else:
            check("Not yet available" in section(s, "brief"), f"{where}: missing brief said")

        # Rejected builds for this app, all of them, none from another app.
        rej = a.get("rejected")
        body = section(s, "rejected")
        if rej is None:
            check("Not yet available" in body, f"{where}: missing catalogue said")
        else:
            cat = load_json(os.path.join(src, "data", "rejected.json"))["records"]
            mine = [c for c in cat if (c.get("scope") or {}).get("name") == app]
            check(len(mine) == len(rej), f"{where}: {len(mine)} rejected builds in the catalogue for the app")
            items = s.select("#rejected ~ ul.jr-evs > li.jr-ev")
            check(len(items) == len(rej), f"{where}: {len(rej)} rejected builds shown (shown {len(items)})")
            for c in rej:
                check(c["subject"] in body, f"{where}: rejected {c['id']} subject shown")
            if not rej:
                check("Not yet available" in body, f"{where}: no rejected builds said")

        if examples:
            sess = os.path.join(examples, "sessions", app, f"round-{r['round']}.json")
            if os.path.exists(sess):
                raw = load_json(sess)
                strip = lambda o: ({k: strip(v) for k, v in o.items() if not k.startswith("_")} if isinstance(o, dict)
                                   else [strip(v) for v in o] if isinstance(o, list) else o)
                check(strip(r) == raw, f"{where}: data/builds record equals the examples record")


# --- 2. Make your own ---------------------------------------------------------

def check_make(out: str, src: str) -> None:
    s = soup(out, os.path.join("make", "index.html"))
    check(s.find("a", href="https://github.com/uppertoe/vps-app-template") is not None, "make: links the app template")
    briefs = load_json(os.path.join(src, "data", "briefs.json"))["briefs"]
    apps = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(src, "data", "apps", "*.json")))
    check(sorted(b["app"] for b in briefs) == sorted(a for a in apps if load_json(
        os.path.join(src, "data", "apps", a + ".json")).get("brief")), "make: one brief per app that has one")
    for b in briefs:
        pre = s.find("pre", id=f"make-{b['app']}")
        check(pre is not None and pre.get_text() == b["brief"], f"make: brief for {b['app']} copied exactly")
        btn = s.find("button", attrs={"data-copy": f"make-{b['app']}"})
        check(btn is not None and btn.has_attr("hidden"), f"make: copy button for {b['app']} hidden by default")
    if not briefs:
        check("Not yet available" in text(s), "make: no briefs said")


# --- 3. Nothing from other sites, nothing private, wording ------------------

def check_site(out: str, examples: str | None) -> None:
    pages = glob.glob(os.path.join(out, "**", "*.html"), recursive=True)
    deny = []
    leak = None
    if examples:
        sys.path.insert(0, os.path.join(examples, "evidence"))
        import validate  # type: ignore
        deny = validate.load_denylist()
        leak = validate.leak_problems
    for p in pages:
        rel = os.path.relpath(p, out)
        with open(p, encoding="utf-8") as f:
            raw = f.read()
        s = BeautifulSoup(raw, "html.parser")
        for tag, attr in (("script", "src"), ("link", "href"), ("img", "src"), ("iframe", "src"),
                          ("source", "src"), ("video", "src"), ("audio", "src")):
            for el in s.find_all(tag):
                v = el.get(attr) or ""
                if tag == "link" and "stylesheet" not in (el.get("rel") or []) and "preload" not in (el.get("rel") or []):
                    continue
                check(not re.match(r"^(https?:)?//", v), f"{rel}: {tag} loads from another site: {v}")
        for st in s.find_all("style"):
            check("@import" not in st.text and not re.search(r"url\((['\"]?)(https?:)?//", st.text),
                  f"{rel}: inline style loads from another site")
        vis = s.find("main") or s
        for t in vis.find_all(["script", "style", "pre", "code"]):
            t.extract()
        body = text(vis)
        check(not re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", body), f"{rel}: holds an email address")
        check(not re.search(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", body), f"{rel}: holds an IPv4 address")
        check(not re.search(r"/(Users|home)/[a-z]", raw), f"{rel}: holds a home-directory path")
        if leak is not None:
            probs = leak({"page": body}, deny)
            check(not probs, f"{rel}: leak check {probs}")
        if rel.startswith(("apps", "make")):
            check("!" not in body, f"{rel}: visible text has an exclamation mark")
            for h in s.find_all(["h1", "h2", "h3"]):
                check(not text(h).endswith("?"), f"{rel}: heading is a question: {text(h)!r}")
            check(not s.select('[class*="pill"], [class*="badge"], [class*="chip"]'), f"{rel}: uses a pill or badge")


def check_strings() -> None:
    """Every literal sentence in the new templates is listed in STRINGS.md, and
    no previously approved line was removed or changed."""
    with open(os.path.join(ROOT, "STRINGS.md"), encoding="utf-8") as f:
        strings = re.sub(r"\s+", " ", f.read())
    files = ["layouts/apps/single.html", "layouts/apps/list.html", "layouts/make/list.html",
             "layouts/_partials/jr/brief.html", "layouts/_partials/jr/notyet.html"]
    for rel in files:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            src = f.read()
        src = re.sub(r"\{\{-?\s*/\*.*?\*/\s*-?\}\}", "", src, flags=re.S)
        lits = re.findall(r'(?<![\w=])"([A-Z][^"{}<>]*[a-z][^"{}<>]*)"', src)
        # Plain text between tags with no template action inside it (text
        # with interpolated values is listed in STRINGS.md with an example
        # value, so it is compared by eye, not here).
        plain = re.sub(r"\{\{.*?\}\}", "\x00", src, flags=re.S)
        for chunk in re.split(r"<[^>]+>", plain):
            chunk = chunk.strip()
            if chunk and "\x00" not in chunk and re.search(r"[A-Za-z]{3}", chunk):
                lits.append(chunk)
        for lit in lits:
            lit = re.sub(r"\s+", " ", lit).strip(" .,")
            if not lit or lit in ("Breadcrumb", "Home"):
                continue
            for piece in re.split(r"(?<=\.) ", lit):
                piece = piece.strip(" .,")
                if len(piece) < 4:
                    continue
                check(piece in strings, f"STRINGS.md lists {piece!r} ({rel})")
    with open(os.path.join(ROOT, "assets", "js", "copy.js"), encoding="utf-8") as f:
        for lit in re.findall(r'"([A-Z][^"]+)"', f.read()):
            check(lit in strings, f"STRINGS.md lists {lit!r} (copy.js)")
    try:
        base = subprocess.run(["git", "-C", ROOT, "merge-base", "HEAD", "origin/main"], capture_output=True,
                              text=True, check=True).stdout.strip()
        diff = subprocess.run(["git", "-C", ROOT, "diff", base, "HEAD", "--", "STRINGS.md"], capture_output=True,
                              text=True, check=True).stdout
        removed = [l for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
        check(not removed, f"STRINGS.md: approved lines removed or changed {removed}")
    except subprocess.CalledProcessError:
        print("note: could not diff STRINGS.md against origin/main")


# --- 4. Missing items render as not yet available ---------------------------

def check_missing(hugo: str) -> None:
    src = copy_repo()
    p = os.path.join(src, "data", "apps", "register.json")
    a = load_json(p)
    a["expenditure"] = None
    a["rejected"] = None
    a["brief"] = None
    with open(p, "w", encoding="utf-8") as f:
        json.dump(a, f)
    q = os.path.join(src, "data", "apps", "bookings.json")
    b = load_json(q)
    b["expenditure"] = {"outcome": "unknown", "reason": "The session's transcript was not kept."}
    b["rejected"] = []
    with open(q, "w", encoding="utf-8") as f:
        json.dump(b, f)
    # A build record with no expenditure and no decisions at all.
    k = os.path.join(src, "data", "builds", b["latest"] + ".json")
    r = load_json(k)
    r.pop("expenditure", None)
    r["decisions"] = []
    with open(k, "w", encoding="utf-8") as f:
        json.dump(r, f)
    with open(os.path.join(src, "data", "briefs.json"), "w", encoding="utf-8") as f:
        json.dump({"briefs": []}, f)
    out = build(src, hugo, git=False)
    s = soup(out, "apps/register/index.html")
    check(fact(s, "AI expenditure") == "Not yet available", "missing: register expenditure cell")
    check("Not yet available" in section(s, "expenditure"), "missing: register expenditure section")
    check("Not yet available" in section(s, "brief"), "missing: register brief section")
    check(s.find("button", attrs={"data-copy": True}) is None, "missing: no copy button without a brief")
    check("Not yet available" in section(s, "rejected"), "missing: register catalogue absent said")
    check("US$0" not in text(s), "missing: register shows no zero cost")
    s = soup(out, "apps/bookings/index.html")
    check("The session's transcript was not kept." in section(s, "expenditure"), "missing: bookings expenditure reason shown")
    check("Not yet available" in fact(s, "AI expenditure"), "missing: bookings expenditure cell")
    check("Not yet available" in section(s, "rejected"), "missing: bookings no rejected builds said")
    check("US$0" not in text(s), "missing: bookings shows no zero cost")
    body = section(s, "decisions")
    check("Not yet available" in body or "No decision" in body or "none" in body.lower(),
          f"missing: bookings with no decisions says so (section reads {body[:160]!r})")
    s = soup(out, "make/index.html")
    check("Not yet available" in section(s, "briefs"), "missing: make page with no briefs said")
    shutil.rmtree(src, ignore_errors=True)
    shutil.rmtree(out, ignore_errors=True)


# --- 5. Hostile record text is escaped ---------------------------------------

def check_hostile(hugo: str) -> None:
    src = copy_repo()
    p = os.path.join(src, "data", "apps", "requests.json")
    a = load_json(p)
    a["title"] = "Requests" + hostile("requests")
    a["summary"] = "Summary" + hostile("summary")
    a["brief"] = "Brief" + hostile("brief")
    if a.get("rejected"):
        a["rejected"][0]["subject"] = "Subject" + hostile("subject")
    exp = dict(a["expenditure"])
    a["expenditure"] = {"outcome": "unknown", "reason": "Reason" + hostile("reason")}
    with open(p, "w", encoding="utf-8") as f:
        json.dump(a, f)
    k = os.path.join(src, "data", "builds", a["latest"] + ".json")
    r = load_json(k)
    r["decisions"][0]["text"] = "Decision" + hostile("decision")
    r["first_failures"][0]["check"] = "Check" + hostile("check")
    r["first_failures"][0]["why"] = "Why" + hostile("why")
    with open(k, "w", encoding="utf-8") as f:
        json.dump(r, f)
    with open(os.path.join(src, "data", "briefs.json"), "w", encoding="utf-8") as f:
        json.dump({"briefs": [{"app": "requests", "title": "Requests" + hostile("requests"), "brief": "Brief" + hostile("brief")}]}, f)
    out = build(src, hugo, git=False)
    for rel in ("apps/requests/index.html", "make/index.html"):
        with open(os.path.join(out, rel), encoding="utf-8") as f:
            raw = f.read()
        s = BeautifulSoup(raw, "html.parser")
        injected = [sc.string for sc in s.find_all("script") if "alert" in (sc.string or "")]
        check(not injected, f"hostile: {rel} has an injected <script> element, from {injected}")
        imgs = [i["onerror"] for i in s.find_all("img") if i.has_attr("onerror")]
        check(not imgs, f"hostile: {rel} has an injected <img onerror> element, from {imgs}")
    shutil.rmtree(src, ignore_errors=True)
    shutil.rmtree(out, ignore_errors=True)


# --- 6. Browser: copy button, 390 px, console --------------------------------

def check_browser(out: str) -> None:
    import http.server
    import threading
    from functools import partial
    from playwright.sync_api import sync_playwright

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=out))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    pages = ["apps/", "apps/requests/", "apps/register/", "apps/bookings/", "make/"]
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for js in (True, False):
            ctx = br.new_context(viewport={"width": 390, "height": 844}, java_script_enabled=js)
            if js:
                ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base.rstrip("/"))
            for rel in pages:
                pg = ctx.new_page()
                errors, foreign = [], []
                pg.on("console", lambda m, e=errors: e.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda exc, e=errors: e.append(str(exc)))
                pg.on("request", lambda rq, f=foreign: f.append(rq.url) if not rq.url.startswith(base) and not rq.url.startswith("data:") else None)
                pg.goto(base + rel, wait_until="networkidle")
                tag = f"browser js={'on' if js else 'off'} {rel}"
                sw = pg.evaluate("document.documentElement.scrollWidth")
                check(sw <= 390, f"{tag}: no sideways scroll at 390 px (scrollWidth {sw})")
                check(not errors, f"{tag}: console errors {errors}")
                check(not foreign, f"{tag}: requests to other sites {foreign}")
                btns = pg.locator("button[data-copy]")
                n = btns.count()
                if rel != "apps/":
                    check(n > 0, f"{tag}: has copy buttons")
                for i in range(n):
                    b = btns.nth(i)
                    if not js:
                        check(not b.is_visible(), f"{tag}: copy button {i} hidden without JavaScript")
                        continue
                    check(b.is_visible(), f"{tag}: copy button {i} shown with JavaScript")
                    want = pg.evaluate("id => document.getElementById(id).textContent", b.get_attribute("data-copy"))
                    b.click()
                    pg.wait_for_timeout(150)
                    got = pg.evaluate("navigator.clipboard.readText()")
                    check(got == want, f"{tag}: copy button {i} copies its brief exactly")
                    note = pg.locator(".jr-copied").nth(i).text_content()
                    check(note == "The brief has been copied.", f"{tag}: copy button {i} confirms ({note!r})")
                pg.close()
            ctx.close()
        # Text contrast of the new elements, light and dark (WCAG 2.2 AA, 4.5:1).
        contrast = """sel => Array.from(document.querySelectorAll(sel)).filter(e => e.offsetParent).map(e => {
          const rgb = c => (c.match(/[\\d.]+/g) || []).map(Number);
          const lum = c => { const v = rgb(c).slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
            return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
          let bg = e, b = 'rgba(0, 0, 0, 0)';
          while (bg && (b = getComputedStyle(bg).backgroundColor) && (b === 'transparent' || rgb(b)[3] === 0)) bg = bg.parentElement;
          const f = lum(getComputedStyle(e).color), k = lum(b || 'rgb(255,255,255)');
          return (Math.max(f, k) + 0.05) / (Math.min(f, k) + 0.05);
        })"""
        for scheme in ("light", "dark"):
            ctx = br.new_context(viewport={"width": 390, "height": 844}, color_scheme=scheme)
            pg = ctx.new_page()
            for rel in ("apps/requests/", "make/"):
                pg.goto(base + rel, wait_until="networkidle")
                for sel in (".jr-copy", ".jr-missing", ".jr-brief-text", ".jr-label"):
                    ratios = pg.evaluate(contrast, sel)
                    low = [round(r, 2) for r in ratios if r < 4.5]
                    check(not low, f"browser {scheme} {rel}: {sel} contrast below 4.5:1 {low}")
            ctx.close()
        br.close()
    srv.shutdown()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hugo", default="hugo")
    ap.add_argument("--examples", default=os.path.join(ROOT, "..", "backbar-examples"))
    ap.add_argument("--browser", action="store_true")
    args = ap.parse_args()
    ex = args.examples if os.path.isdir(args.examples) else None
    if ex is None:
        print("note: no examples checkout; record comparisons and the deny list are skipped")
    out = build(ROOT, args.hugo)
    check_app_pages(out, ROOT, ex)
    check_make(out, ROOT)
    check_site(out, ex)
    check_strings()
    check_missing(args.hugo)
    check_hostile(args.hugo)
    if args.browser:
        check_browser(out)
    shutil.rmtree(out, ignore_errors=True)
    print(f"{PASSES} passed, {len(FAILS)} failed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
