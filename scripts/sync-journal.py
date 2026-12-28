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
  data/site_history.json             the club's website's edit history: before
                                     the publish from a checkout of
                                     backbar-dev/southbay-site-history, and
                                     from the publish on from the public
                                     backbar-dev/southbay-site

  scripts/sync-journal.py [EXAMPLES_DIR] [SITE_DIR]
                          (defaults ../backbar-examples and ../southbay-site-history)

Pull request details come from GitHub through `gh`, and are cached in
data/prs.json so that a later run without the network keeps them. A pull request
in a retired repository is cached under owner/repo#number and shown by the component's
Backbar name (see RETIRED).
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


# The components were renamed, and their repositories moved to the backbar-dev
# organisation, on 14 December 2026. The old repositories are archived, so a
# link to one of their pull requests is dead for a reader. Each build record
# still names the old repository, and that is kept as the record of what was
# done; the journal shows the component's Backbar name instead, and links to
# the pull request only where the same number resolves to a pull request with
# the same title in the new repository (the histories were recreated, so most
# do not).
RETIRED = {
    "vps-base-template": ("Machine", "machine"),
    "server-instance-template": ("Theatre", "theatre"),
    "vps-scaffold-auth": ("Interlock", "interlock"),
    "vps-app-kit": ("Circuit", "circuit"),
    "vps-app-template": ("Gas", "gas"),
    "vps-static-site-template": ("Block", "block"),
    "vps-site-brands": ("Label", "label"),
}
OLD_OWNERS = ("uppertoe",)
NEW_OWNER = "backbar-dev"


def pr_key(url: str) -> str:
    """owner/repo#number, which names a pull request without being a link."""
    parts = url.rstrip("/").split("/")
    return f"{parts[3]}/{parts[4]}#{parts[6]}"


def gh_title(repo: str, number: str) -> dict | None:
    try:
        out = subprocess.run(["gh", "pr", "view", number, "-R", repo, "--json", "number,title,state,mergedAt"],
                             capture_output=True, text=True, check=True, timeout=60).stdout
        return json.loads(out)
    except (subprocess.SubprocessError, FileNotFoundError, json.JSONDecodeError):
        return None


def pr_details(url: str, cache: dict) -> dict:
    key = pr_key(url)
    if key in cache:
        return cache[key]
    parts = url.rstrip("/").split("/")
    owner, name, number = parts[3], parts[4], parts[6]
    d = gh_title(f"{owner}/{name}", number)
    if d is None:
        print(f"warning: could not read {key} ({url}); its date is shown as not known", file=sys.stderr)
        d = {"number": int(number), "title": None, "state": None, "mergedAt": None}
    if owner in OLD_OWNERS and name in RETIRED:
        label, new = RETIRED[name]
        moved = gh_title(f"{NEW_OWNER}/{new}", number)
        same = bool(moved and d.get("title") and moved.get("title") == d["title"])
        link = f"https://github.com/{NEW_OWNER}/{new}/pull/{number}" if same else None
    else:
        label, link = name, url
    d.update(source=key, url=link, repo=label, merged=local(d.get("mergedAt")))
    cache[key] = d
    return d


RETIRED_URL = re.compile(r"^https://github\.com/(?:%s)/(?:%s)/pull/\d+$" % ("|".join(OLD_OWNERS), "|".join(RETIRED)))


def retire_links(node, cache: dict) -> None:
    """Walk a record. A link to a pull request in a retired repository is
    replaced by the component's Backbar name, and kept as a link only where the
    same pull request resolves in the new repository. The record's text is not
    touched."""
    if isinstance(node, dict):
        u = node.get("url")
        if isinstance(u, str) and RETIRED_URL.match(u):
            d = pr_details(u, cache)
            old = u.split("/")[4]
            node["url"] = d["url"]
            if d["url"] is None and "label" in node:
                node.setdefault("withheld", "The pull request is in an archived repository")
            for k in ("label", "title"):
                if isinstance(node.get(k), str):
                    node[k] = node[k].replace(old, d["repo"])
        for v in node.values():
            retire_links(v, cache)
    elif isinstance(node, list):
        for v in node:
            retire_links(v, cache)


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
    # The brief describes a particular build. A public demo can do less or more.
    with open(os.path.join(ROOT, "data", "demos.json"), encoding="utf-8") as f:
        demos = json.load(f)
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
        description = demos.get(app, {}).get("description", d["summary"])
        with open(os.path.join(ROOT, "content", "apps", app + ".md"), "w", encoding="utf-8") as f:
            f.write(f'---\ntitle: {json.dumps(d["title"])}\ndescription: {json.dumps(description)}\n'
                    f'app: {json.dumps(app)}\ntoc: false\n---\n')
        if brief:
            briefs.append({"app": app, "title": d["title"], "brief": brief})
    with open(os.path.join(ROOT, "data", "briefs.json"), "w", encoding="utf-8") as f:
        json.dump({"briefs": briefs}, f, indent=1, ensure_ascii=False)
    return sorted(by_app)


SITE_REPO = "backbar-dev/southbay-site"
HISTORY_REPO = "backbar-dev/southbay-site-history"


PUBLISHED = "The site's repository was published"


def _private_history(site: str) -> list[dict] | None:
    """The edits before the repository was published, from a checkout of
    the private history repository (backbar-dev/southbay-site-history).
    None when it cannot be read."""
    if not (os.path.isdir(os.path.join(site, ".git")) or os.path.isfile(os.path.join(site, ".git"))):
        print(f"warning: no checkout of the site's private history at {site}; the edits already copied are kept",
              file=sys.stderr)
        return None
    url = subprocess.run(["git", "-C", site, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    if not re.search(r"[/:]" + re.escape(HISTORY_REPO) + r"(\.git)?/?$", url):
        print(f"warning: {site} is not a checkout of {HISTORY_REPO} (its origin is {url or 'not set'}); "
              "the edits already copied are kept", file=sys.stderr)
        return None
    f = subprocess.run(["git", "-C", site, "fetch", "-q", "origin"], capture_output=True, text=True, timeout=120)
    if f.returncode != 0:
        print(f"warning: could not fetch {site}; the edits already copied are kept", file=sys.stderr)
        return None
    try:
        log = subprocess.run(["git", "-C", site, "log", "origin/main", "--format=%H%x09%cI%x09%s"],
                             capture_output=True, text=True, check=True, timeout=60).stdout
    except (subprocess.SubprocessError, OSError) as e:
        print(f"warning: could not read the history in {site} ({e}); the edits already copied are kept",
              file=sys.stderr)
        return None
    out = []
    for ln in log.splitlines():
        sha, when, subject = ln.split("\t", 2)
        out.append({"sha": sha, "when": when, "subject": subject, "root": False})
    return out


def _public_history() -> list[dict] | None:
    """The edits from the publish on, from the public repository through
    GitHub's API. None when it cannot be read."""
    try:
        out = subprocess.run(
            ["gh", "api", "--paginate", f"repos/{SITE_REPO}/commits",
             "-q", '.[] | [.sha, .commit.committer.date, (.commit.message | split("\n")[0]), (.parents | length)] | @tsv'],
            capture_output=True, text=True, check=True, timeout=120).stdout
    except (subprocess.SubprocessError, FileNotFoundError):
        print(f"warning: could not read {SITE_REPO}'s commits; the edits already copied are kept", file=sys.stderr)
        return None
    rows = []
    for ln in out.splitlines():
        if ln.strip():
            sha, when, subject, parents = ln.split("\t", 3)
            rows.append({"sha": sha, "when": when, "subject": subject, "root": parents.strip() == "0"})
    return rows


def write_site_history(site: str, validate) -> int:
    """The club's website's real edit history, in two parts.

    Edits before the repository was published come from the private history
    checkout and are listed with their date and subject only, never a link.
    Edits from the publish on come from the public repository, with links.
    The publish commit re-commits the last private edit, so it is listed once,
    as "The site's repository was published", and counted once. Authors are
    never read. A commit whose subject fails the leak check is left out,
    counted as withheld and reported in the exit status. When a part cannot
    be read, that part as already copied is kept. Returns the number of
    problems."""
    path = os.path.join(ROOT, "data", "site_history.json")
    try:
        with open(path, encoding="utf-8") as f:
            before = json.load(f)
    except (OSError, ValueError):
        before = {}
    prev = before.get("commits") or []
    deny = validate.load_denylist()
    problems = 0
    withheld = {"private": 0, "public": 0}
    parts = {}
    for part, rows in (("public", _public_history()), ("private", _private_history(site))):
        if rows is None:
            # Only entries written by this two-part sync say which part they
            # belong to; older entries are not guessed at.
            parts[part] = [c for c in prev if "private" in c and bool(c["private"]) == (part == "private")]
            withheld[part] = (before.get("withheld_by_part") or {}).get(part, 0)
            continue
        kept = []
        for r in rows:
            subject = PUBLISHED if (part == "public" and r["root"]) else r["subject"]
            subject = re.sub(r"\s*\[skip ci\]", "", subject).strip()
            subject = re.sub(r"\s*\(#\d+\)$", "", subject).strip().rstrip(".").strip()
            found = validate.leak_problems({"subject": subject}, deny)
            if found:
                problems += 1
                withheld[part] += 1
                print(f"site history: commit {r['sha'][:7]} is withheld: {'; '.join(found)}", file=sys.stderr)
                continue
            kept.append({"sha": r["sha"], "short": r["sha"][:7], "at": local(
                dt.datetime.fromisoformat(r["when"].replace("Z", "+00:00")).astimezone(dt.timezone.utc)
                .strftime("%Y-%m-%dT%H:%M:%SZ")),
                "subject": subject, "private": part == "private", "published": part == "public" and r["root"]})
        parts[part] = kept
    public_shas = {c["sha"] for c in parts["public"] if c.get("sha")}
    parts["private"] = [c for c in parts["private"] if c.get("sha") not in public_shas]
    for c in parts["private"]:
        # Dates and subjects only: the private part's commits are not named.
        c.pop("sha", None)
        c.pop("short", None)
    commits = sorted(parts["public"] + parts["private"], key=lambda c: c["at"]["utc"], reverse=True)
    try:
        vis = subprocess.run(["gh", "repo", "view", SITE_REPO, "--json", "visibility", "-q", ".visibility"],
                             capture_output=True, text=True, check=True, timeout=60).stdout.strip()
        public = vis == "PUBLIC"
    except (subprocess.SubprocessError, FileNotFoundError):
        public = bool(before.get("public"))
    out = {"repo": SITE_REPO, "public": public, "commits": commits or None,
           "withheld": withheld["private"] + withheld["public"], "withheld_by_part": withheld}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return problems


def main(argv):
    ex = os.path.abspath(argv[0] if argv else os.path.join(ROOT, "..", "backbar-examples"))
    validate = load(os.path.join(ex, "evidence", "validate.py"), "validate")
    journal = load(os.path.join(ex, "shared", "build-journal", "journal.py"), "journal")

    prs_path = os.path.join(ROOT, "data", "prs.json")
    try:
        with open(prs_path, encoding="utf-8") as f:
            cache = {p["source"]: p for p in json.load(f)["prs"] if p.get("source")}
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
                # The record's own link may be dead; keep the number and the
                # component's name, and the link only where it resolves.
                fx["pr"], fx["repo"], fx["url"] = d["number"], d["repo"], d["url"]
                u = used_prs.setdefault(d["source"], dict(d, findings=[]))
                u["findings"].append({"build": key, "app": rec["app"], "title": rec.get("title", rec["app"]),
                                      "round": rec["round"], "finding": imp["finding"], "text": imp["text"]})
        rec["_key"] = key
        retire_links(rec, cache)
        with open(os.path.join(ROOT, "data", "builds", key + ".json"), "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=1, ensure_ascii=False)
        page = os.path.join(ROOT, "content", "builds", key + ".md")
        goal = f'Round {rec["round"]} build goal · {rec.get("summary", "")}'
        with open(page, "w", encoding="utf-8") as f:
            f.write(f'---\ntitle: {json.dumps(rec.get("title", rec["app"]))}\n'
                    f'description: {json.dumps(goal, ensure_ascii=False)}\n'
                    f'record: {json.dumps(key)}\nweight: {rec["round"]}\ntoc: false\n---\n')
        builds.append(key)

    prs = sorted(used_prs.values(), key=lambda p: (p.get("mergedAt") or "9999", p["source"]))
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
            retire_links(r, cache)
        with open(os.path.join(ROOT, "data", "rejected.json"), "w", encoding="utf-8") as f:
            json.dump({"records": recs}, f, indent=1, ensure_ascii=False)

    apps = write_apps(ex, builds)
    site = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(ROOT, "..", "southbay-site-history"))
    bad += write_site_history(site, validate)
    print(f"{len(builds)} builds, {len(apps)} apps and {len(prs)} pull requests written.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
