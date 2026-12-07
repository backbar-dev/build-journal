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

  scripts/sync-journal.py [EXAMPLES_DIR]     (default ../backbar-examples)

Pull request details come from GitHub through `gh`, and are cached in
data/prs.json so that a later run without the network keeps them.
"""
from __future__ import annotations

import datetime as dt
import glob
import importlib.util
import json
import os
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
            f.write(f'---\ntitle: "{rec.get("title", rec["app"])}"\ndescription: "{rec.get("summary", "")}"\n'
                    f'record: "{key}"\nweight: {rec["round"]}\ntoc: false\n---\n')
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

    print(f"{len(builds)} builds and {len(prs)} pull requests written.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
