"""Check that the production search index covers public Journal entry points."""
import json
from pathlib import Path
import sys

from journal_pages import metadata


def check_page(site, section, key, field, expected, data, problems):
    route = f"/{section}/{key}/"
    page = site / "content" / section / (key + ".md")
    if not page.is_file():
        problems.append(f"Missing generated page for {route}")
        return
    fields = metadata(page)
    if fields.get(field) != key:
        problems.append(f"Wrong {field} for {route}")
    if fields.get("excludesearch") is True:
        expected.discard(route)
        if route in data:
            problems.append(f"Excluded page in search index: {route}")
    else:
        expected.add(route)


def check(root):
    indexes = sorted(root.glob("en.search-data.min.*.json"))
    if len(indexes) != 1:
        raise SystemExit(f"Expected one production search index, found {len(indexes)}.")
    data = json.loads(indexes[0].read_text(encoding="utf-8"))
    expected = {
        "/apps/", "/apps/bookings/", "/apps/register/", "/apps/requests/", "/apps/website/",
        "/builds/", "/builds/bookings-round-5/", "/builds/register-round-4/",
        "/builds/requests-round-3/", "/investigations/", "/investigations/performance-2026-12/",
        "/learnt/", "/make/", "/method/", "/rejected/",
    }
    site = Path(__file__).resolve().parents[1]
    problems = []
    rounds = []
    listed = set()
    for app in (site / "data" / "apps").glob("*.json"):
        info = json.loads(app.read_text(encoding="utf-8"))
        name = app.stem
        if info["app"] != name or not info["rounds"]:
            problems.append(f"Invalid app history for {name}")
            continue
        for item in info["rounds"]:
            key = item["key"]
            if key != f"{name}-round-{item['round']}" or key in listed:
                problems.append(f"Wrong or duplicate round key for {name}: {key}")
            listed.add(key)
            rounds.append((name, item["round"]))
        latest = max(info["rounds"], key=lambda item: item["round"])
        if info["latest"] != latest["key"]:
            problems.append(f"Wrong latest round for {name}")
        check_page(site, "apps", name, "app", expected, data, problems)

    recorded = set()
    for path in (site / "data" / "builds").glob("*-round-*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        if path.stem != f"{record['app']}-round-{record['round']}":
            problems.append(f"Wrong build record for {path.stem}")
        recorded.add(path.stem)
    generated = {p.stem for p in (site / "content" / "builds").glob("*-round-*.md")}
    for key in sorted((generated ^ recorded) | (recorded ^ listed)):
        problems.append(f"Build record, page and app history disagree for {key}")
    for key in sorted(generated):
        check_page(site, "builds", key, "record", expected, data, problems)

    problems.extend(f"Missing search result for {route}" for route in sorted(expected - data.keys()))
    for route, entry in sorted(data.items()):
        if not route.startswith("/") or not route.endswith("/") or ".." in Path(route).parts:
            problems.append(f"Invalid search route {route}")
        elif not (root / route.lstrip("/") / "index.html").is_file():
            problems.append(f"Search result has no rendered page for {route}")
        if not entry.get("title") or not entry.get("data"):
            problems.append(f"Search result has no title or fragments for {route}")
    for app, number in rounds:
        overview = data.get(f"/apps/{app}/")
        build = data.get(f"/builds/{app}-round-{number}/")
        if overview and build and overview.get("title") == build.get("title"):
            problems.append(f"Identical titles for {app} and build round {number}.")
    for problem in problems:
        print(problem)
    print(f"Checked {len(data)} Journal search routes. Found {len(problems)} errors.")
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(check(Path(sys.argv[1])))
