#!/usr/bin/env python3
"""Copy the build journal into this site, after checking it.

Reads the build records (sessions/<app>/round-<n>.json) and the rejected-
builds catalogue from a checkout of backbar-dev/examples, refuses any record
its validators refuse, adds what the pages need (times in the club's zone,
each record's display state, each fix's pull request), and writes:

  data/builds/<app>-round-<n>.json   one per build
  data/prs.json                      every pull request a build led to
  data/rejected.json                 the rejected-builds catalogue, if present
  content/builds/<app>-round-<n>.md  one page per build
  data/apps/<app>.json               one per app: its brief, its latest round,
                                     its rounds and its rejected builds
  content/apps/<app>.md              one page per app
  data/briefs.json                   every app's brief, for "Make your own"
  data/site_history.json             the club's website's edit history, from a
                                     checkout of backbar-dev/southbay-site

  scripts/sync-journal.py [EXAMPLES_DIR] [SITE_DIR]
                          (defaults ../backbar-examples and ../southbay-site)

Pull request details come from GitHub through `gh`, and are cached in
data/prs.json so that a later run without the network keeps them.
"""
from __future__ import annotations

import datetime as dt
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZONE = ZoneInfo("Australia/Melbourne")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def local(ts: str | None) -> dict | None:
    if not ts:
        return None
    t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(ZONE)
    hour = t.strftime("%I").lstrip("0")
    return {
        "utc": ts,
        "date": f"{t.day} {t:%B %Y}",
        "short": f"{t.day} {t:%b}",
        "time": f"{hour}:{t:%M} {t:%p}".lower(),
        "zone": t.tzname(),
        "iso_date": t.date().isoformat(),
    }


def pr_details(url: str, cache: dict) -> dict:
    if url in cache:
        return cache[url]
    parts = url.rstrip("/").split("/")
    repo, number = f"{parts[3]}/{parts[4]}", parts[6]
    try:
        out = subprocess.run(["gh", "pr", "view", number, "-R", repo, "--json", "number,title,state,mergedAt"],
                             capture_output=True, text=True, check=True, timeout=60).stdout
        d = json.loads(out)
    except (subprocess.SubprocessError, FileNotFoundError, json.JSONDecodeError) as e:
        print(f"warning: could not read {url} ({e}); its date is shown as not known", file=sys.stderr)
        d = {"number": int(number), "title": None, "state": None, "mergedAt": None}
    d.update(url=url, repo=parts[4], merged=local(d.get("mergedAt")))
    cache[url] = d
    return d


def brief_of(ex: str, app: str) -> str | None:
    """The app's brief: the "## Brief" section of <app>/SPEC.md, as written."""
    try:
        with open(os.path.join(ex, app, "SPEC.md"), encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return None
    m = re.search(r"^## Brief[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else None


def write_apps(ex: str, builds: list[str]) -> list[str]:
    """One data file and one page per app that has a recorded build."""
    by_app: dict[str, list[dict]] = {}
    for key in builds:
        with open(os.path.join(ROOT, "data", "builds", key + ".json"), encoding="utf-8") as f:
            rec = json.load(f)
        by_app.setdefault(rec["app"], []).append(rec)
    try:
        with open(os.path.join(ROOT, "data", "rejected.json"), encoding="utf-8") as f:
            rejected = json.load(f)["records"]
    except (OSError, KeyError, ValueError):
        rejected = None
    os.makedirs(os.path.join(ROOT, "data", "apps"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "content", "apps"), exist_ok=True)
    briefs = []
    for app, recs in sorted(by_app.items()):
        recs.sort(key=lambda r: r["round"])
        latest = recs[-1]
        brief = brief_of(ex, app)
        x = latest.get("expenditure")
        d = {
            "app": app,
            "title": latest.get("title", app),
            "summary": latest.get("summary", ""),
            "brief": brief,
            "latest": latest["_key"],
            "rounds": [{"key": r["_key"], "round": r["round"], "minutes": r["timing"].get("wall_clock_minutes"),
                        "recording": r["recording"], "started": r.get("_started")} for r in recs],
            "expenditure": x,
            "rejected": None if rejected is None else
            [r for r in rejected if (r.get("scope") or {}).get("name") == app],
        }
        with open(os.path.join(ROOT, "data", "apps", app + ".json"), "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1, ensure_ascii=False)
        with open(os.path.join(ROOT, "content", "apps", app + ".md"), "w", encoding="utf-8") as f:
            f.write(f'---\ntitle: {json.dumps(d["title"])}\ndescription: {json.dumps(d["summary"])}\n'
                    f'app: {json.dumps(app)}\ntoc: false\n---\n')
        if brief:
            briefs.append({"app": app, "title": d["title"], "brief": brief})
    with open(os.path.join(ROOT, "data", "briefs.json"), "w", encoding="utf-8") as f:
        json.dump({"briefs": briefs}, f, indent=1, ensure_ascii=False)
    return sorted(by_app)


SITE_REPO = "backbar-dev/southbay-site"


def write_site_history(site: str, validate) -> int:
    """The club's website's real edit history: each commit on its main branch,
    with its date, its subject and, once the repository is public, a link.
    Authors' names and addresses are never read. A commit whose subject fails
    the leak check is left out and counted as withheld, and the run reports
    it. When the checkout cannot be read, the history already copied is kept.
    Returns the number of problems."""
    path = os.path.join(ROOT, "data", "site_history.json")
    try:
        with open(path, encoding="utf-8") as f:
            before = json.load(f)
    except (OSError, ValueError):
        before = {}
    out = {"repo": SITE_REPO, "public": None, "commits": None, "withheld": 0}
    log = None
    if os.path.isdir(os.path.join(site, ".git")) or os.path.isfile(os.path.join(site, ".git")):
        f = subprocess.run(["git", "-C", site, "fetch", "-q", "origin"], capture_output=True, text=True, timeout=120)
        if f.returncode != 0:
            print(f"warning: could not fetch {site}; the history already copied is kept", file=sys.stderr)
        else:
            try:
                log = subprocess.run(["git", "-C", site, "log", "origin/main", "--format=%H%x09%cI%x09%s"],
                                     capture_output=True, text=True, check=True, timeout=60).stdout
            except (subprocess.SubprocessError, OSError) as e:
                print(f"warning: could not read the history in {site} ({e}); the history already copied is kept",
                      file=sys.stderr)
    else:
        print(f"warning: no checkout of {SITE_REPO} at {site}; the history already copied is kept", file=sys.stderr)
    problems = 0
    if log is None:
        out["commits"] = before.get("commits")
        out["withheld"] = before.get("withheld", 0)
    else:
        deny = validate.load_denylist()
        commits = []
        for ln in log.splitlines():
            sha, when, subject = ln.split("\t", 2)
            subject = re.sub(r"\s*\[skip ci\]", "", subject).strip()
            subject = re.sub(r"\s*\(#\d+\)$", "", subject).strip().rstrip(".").strip()
            found = validate.leak_problems({"subject": subject}, deny)
            if found:
                problems += 1
                out["withheld"] += 1
                print(f"site history: commit {sha[:7]} is withheld: {'; '.join(found)}", file=sys.stderr)
                continue
            commits.append({"sha": sha, "short": sha[:7], "at": local(
                dt.datetime.fromisoformat(when).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")),
                "subject": subject})
        out["commits"] = commits
    try:
        vis = subprocess.run(["gh", "repo", "view", SITE_REPO, "--json", "visibility", "-q", ".visibility"],
                             capture_output=True, text=True, check=True, timeout=60).stdout.strip()
        out["public"] = vis == "PUBLIC"
    except (subprocess.SubprocessError, FileNotFoundError):
        out["public"] = False
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return problems


def main(argv):
    ex = os.path.abspath(argv[0] if argv else os.path.join(ROOT, "..", "backbar-examples"))
    validate = load(os.path.join(ex, "evidence", "validate.py"), "validate")
    journal = load(os.path.join(ex, "shared", "build-journal", "journal.py"), "journal")

    prs_path = os.path.join(ROOT, "data", "prs.json")
    try:
        with open(prs_path, encoding="utf-8") as f:
            cache = {p["url"]: p for p in json.load(f)["prs"]}
    except (OSError, KeyError, ValueError):
        cache = {}

    os.makedirs(os.path.join(ROOT, "data", "builds"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "content", "builds"), exist_ok=True)
    used_prs, bad, builds = {}, 0, []
    for path in sorted(glob.glob(os.path.join(ex, "sessions", "*", "round-*.json"))):
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
        probs = journal.check_build(rec)
        if probs:
            bad += 1
            for p in probs:
                print(f"{path}: {p}", file=sys.stderr)
            continue
        key = f"{rec['app']}-round-{rec['round']}"
        t = rec["timing"]
        rec["_started"] = local(t.get("started_at"))
        rec["_ended"] = local(t.get("ended_at"))
        for e in rec["evidence"]:
            e["_display"] = validate.display(e)
            e["_observed"] = local(e.get("observed_at"))
        for imp in rec["improvements"]:
            imp["_prs"] = []
            for fx in imp.get("fixed_by", []):
                d = pr_details(fx["url"], cache)
                imp["_prs"].append(d)
                u = used_prs.setdefault(fx["url"], dict(d, findings=[]))
                u["findings"].append({"build": key, "app": rec["app"], "title": rec.get("title", rec["app"]),
                                      "round": rec["round"], "finding": imp["finding"], "text": imp["text"]})
        rec["_key"] = key
        with open(os.path.join(ROOT, "data", "builds", key + ".json"), "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=1, ensure_ascii=False)
        page = os.path.join(ROOT, "content", "builds", key + ".md")
        with open(page, "w", encoding="utf-8") as f:
            f.write(f'---\ntitle: {json.dumps(rec.get("title", rec["app"]))}\n'
                    f'description: {json.dumps(rec.get("summary", ""))}\n'
                    f'record: {json.dumps(key)}\nweight: {rec["round"]}\ntoc: false\n---\n')
        builds.append(key)

    prs = sorted(used_prs.values(), key=lambda p: (p.get("mergedAt") or "9999", p["url"]))
    with open(prs_path, "w", encoding="utf-8") as f:
        json.dump({"prs": prs}, f, indent=1, ensure_ascii=False)

    cat = os.path.join(ex, "rejected-builds", "catalogue.json")
    if os.path.exists(cat):
        with open(cat, encoding="utf-8") as f:
            recs = validate.records_in(json.load(f))
        for r in recs:
            probs = validate.check(r)
            if probs:
                bad += 1
                print(f"{cat}: {r.get('id')}: {probs}", file=sys.stderr)
            r["_display"] = validate.display(r)
            r["_observed"] = local(r.get("observed_at"))
        with open(os.path.join(ROOT, "data", "rejected.json"), "w", encoding="utf-8") as f:
            json.dump({"records": recs}, f, indent=1, ensure_ascii=False)

    apps = write_apps(ex, builds)
    site = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(ROOT, "..", "southbay-site"))
    bad += write_site_history(site, validate)
    print(f"{len(builds)} builds, {len(apps)} apps and {len(prs)} pull requests written.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
