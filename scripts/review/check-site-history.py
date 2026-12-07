#!/usr/bin/env python3
"""Reviewer's checks for the club website's page (/apps/website/), written
from the design before reading the code.

  scripts/review/check-site-history.py EXAMPLES_DIR HUGO

EXAMPLES_DIR is a clean export of backbar-dev/examples main. The script copies
this repository to a temporary directory, builds fake site repositories with
hostile commit subjects, runs scripts/sync-journal.py against each with a `gh`
that cannot reach the network, builds the site with HUGO and checks the page.
It never touches the real southbay-site history, nor this checkout's data/.

Each check prints PASS or FAIL; the exit status is the number of failures.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUTHOR = ("Secret Author", "secret.author@corp.example.com")
FAILS = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global FAILS
    FAILS += 0 if ok else 1
    print(f"{'PASS' if ok else 'FAIL'}  {name}{'  (' + detail + ')' if detail and not ok else ''}")


def run(*cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def fake_site(tmp: str, name: str, subjects: list[str], repo: str = "southbay-site-history") -> str:
    # The sync reads only a checkout of backbar-dev/southbay-site-history, so
    # the fake's origin ends with that name.
    d = os.path.join(tmp, name)
    bare = os.path.join(tmp, name + "-remote", "backbar-dev", repo + ".git")
    os.makedirs(os.path.dirname(bare), exist_ok=True)
    run("git", "init", "-q", "--bare", bare)
    run("git", "init", "-q", "-b", "main", d)
    run("git", "-C", d, "remote", "add", "origin", bare)
    for s in subjects:
        run("git", "-C", d, "-c", f"user.name={AUTHOR[0]}", "-c", f"user.email={AUTHOR[1]}",
            "commit", "-q", "--allow-empty", "-m", s)
    run("git", "-C", d, "push", "-q", "origin", "main")
    return d


def page_text(out: str) -> str:
    t = open(os.path.join(out, "apps", "website", "index.html"), encoding="utf-8").read()
    m = re.search(r"<main.*?</main>", t, re.S)
    return m.group(0) if m else ""


def plain(h: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)))


def main(argv) -> int:
    ex, hugo = os.path.abspath(argv[0]), os.path.abspath(argv[1])
    tmp = tempfile.mkdtemp(prefix="site-history-")
    repo = os.path.join(tmp, "journal")
    shutil.copytree(HERE, repo, ignore=shutil.ignore_patterns(".git", "public", "resources"))
    # Start from no copied history, so the checks see only the fake sites'
    # edits (the sync keeps a part it cannot read from the previous file).
    os.remove(os.path.join(repo, "data", "site_history.json"))
    # hugo.toml sets enableGitInfo, so the copy needs a repository of its own.
    run("git", "init", "-q", repo)
    run("git", "-C", repo, "add", "-A")
    run("git", "-C", repo, "-c", "user.name=Review", "-c", "user.email=review@example.invalid",
        "commit", "-q", "--no-gpg-sign", "-m", "copy")
    nogh = os.path.join(tmp, "nogh")
    os.makedirs(nogh)
    with open(os.path.join(nogh, "gh"), "w") as f:
        f.write('#!/bin/sh\necho "error connecting to api.github.com" >&2\nexit 1\n')
    os.chmod(os.path.join(nogh, "gh"), 0o755)
    deny = os.path.join(tmp, "deny.txt")
    with open(deny, "w") as f:
        f.write("Tessa Hostile\n")
    env = dict(os.environ, PATH=nogh + os.pathsep + os.environ["PATH"], BACKBAR_DENYLIST=deny)
    hist = os.path.join(repo, "data", "site_history.json")

    def sync(site: str):
        r = run(sys.executable, os.path.join(repo, "scripts", "sync-journal.py"), ex, site, env=env, cwd=repo)
        return r, json.load(open(hist, encoding="utf-8"))

    def build(tag: str) -> str:
        out = os.path.join(tmp, "out-" + tag)
        r = run(hugo, "--quiet", "--environment", "production", "-s", repo, "-d", out)
        check(f"{tag}: the site builds", r.returncode == 0, (r.stderr or r.stdout)[-300:])
        return out

    # 1. A good history, with HTML and markers in the subjects.
    good = fake_site(tmp, "good", [
        "Start from the template",
        '<script>alert(1)</script><img src=x onerror=alert(2)> & "quotes"',
        "Fix the fleet page [skip ci] (#4)",
    ])
    r, d = sync(good)
    raw = open(hist, encoding="utf-8").read()
    check("good: sync exits 0", r.returncode == 0, r.stderr[-300:])
    check("good: every commit is listed", d["commits"] is not None and len(d["commits"]) == 3)
    check("good: no author name or address in the data",
          AUTHOR[0] not in raw and AUTHOR[1] not in raw and "corp.example" not in raw)
    check("good: [skip ci] and (#n) removed",
          d["commits"] and d["commits"][0]["subject"] == "Fix the fleet page")
    check("good: each edit before the publish has a date and a subject, and no commit named",
          all(c["at"] and c["at"]["date"] and c["subject"] and "sha" not in c and "short" not in c
              for c in d["commits"] or [{}]))
    check("good: no network for gh means private (no links)", d["public"] is False)
    out = build("good")
    m = page_text(out)
    check("good: HTML in a subject is escaped", "<script>alert" not in m and "&lt;script&gt;" in m)
    check("good: no author in the page", AUTHOR[0] not in m and AUTHOR[1] not in m)
    check("good: no commit link while private", "/commit/" not in m)
    check("good: private links are said to be not yet available",
          "Not yet available" in plain(m) and "made public" in plain(m))
    check("good: no question headings or exclamation marks",
          "!" not in plain(m) and not re.search(r"<h[1-6][^>]*>[^<]*\?</h", m))

    # 2. A subject that already ends with a full stop.
    stop = fake_site(tmp, "stop", ["Start.", "Fix the fleet page."])
    sync(stop)
    m = plain(page_text(build("stop")))
    check("stop: no doubled full stop", ".." not in m, re.search(r"\S*\.\.\s*\S*", m).group(0) if ".." in m else "")

    # 3. Hostile subjects: an address, a home path, a deny-list entry.
    for tag, bad in (("email", "Thanks to jo.bloggs@mail.example.com for the photos"),
                     ("home", "Moved /Users/jo/notes into the handbook"),
                     ("deny", "Tessa Hostile wrote the fleet page")):
        site = fake_site(tmp, tag, ["Start from the template", bad, "Fix the fleet page"])
        r, d = sync(site)
        raw = open(hist, encoding="utf-8").read()
        check(f"{tag}: the hostile subject is not in the data",
              "jo.bloggs" not in raw and "/Users/jo" not in raw and "Tessa" not in raw)
        m = page_text(build(tag))
        check(f"{tag}: the hostile subject is not on the page",
              "jo.bloggs" not in m and "/Users/jo" not in m and "Tessa" not in m)
        check(f"{tag}: the other commits are still listed (one bad row is not the whole history)",
              d["commits"] is not None and len(d["commits"]) == 2,
              "the whole history was dropped")
        check(f"{tag}: the withheld row is shown as not yet available, not as never copied",
              "has not been copied" not in plain(m), plain(m)[-140:])
        check(f"{tag}: make journal reports the refusal in its exit status", r.returncode != 0, "exit 0")
        check(f"{tag}: the withheld count reads as a number",
              "1 edit is not listed" in plain(m) and "%!" not in m, re.sub(r".*(Not yet available\. \S+ edit)", r"\1", plain(m))[:80])

    # 3b. Every commit withheld: the page says so, not that nothing was copied.
    allbad = fake_site(tmp, "allbad", ["Thanks to jo.bloggs@mail.example.com", "Tessa Hostile wrote it"])
    r, d = sync(allbad)
    m = plain(page_text(build("allbad")))
    check("allbad: make journal exits non-zero", r.returncode != 0, "exit 0")
    check("allbad: the page says 2 edits are withheld, not that the history was never copied",
          "2 edits are not listed" in m and "has not been copied" not in m, m[-140:])

    # 4. A missing checkout after a good sync.
    sync(good)
    before = json.load(open(hist, encoding="utf-8"))
    r, d = sync(os.path.join(tmp, "no-such-checkout"))
    check("missing: sync warns", "warning" in r.stderr)
    m = plain(page_text(build("missing")))
    check("missing: the page still renders and says so", "Not yet available" in m)
    check("missing: a run without the checkout keeps the history already copied",
          d["commits"] == before["commits"], "the committed history was overwritten with null")

    # 5. A checkout of the public repository, at the default folder name, is
    # refused, and the private part already copied is kept.
    sync(good)
    before = json.load(open(hist, encoding="utf-8"))
    public_clone = fake_site(tmp, "public-clone", ["The site's repository"], repo="southbay-site")
    r, d = sync(public_clone)
    check("public clone: sync warns that it is not the history checkout", "is not a checkout" in r.stderr, r.stderr[-200:])
    check("public clone: the private part already copied is kept",
          d["commits"] == before["commits"], "the private edits were replaced")

    print(f"{FAILS} failed. Scratch: {tmp}")
    return FAILS


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
