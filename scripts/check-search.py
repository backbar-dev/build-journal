"""Check that the production search index covers public Journal entry points."""
import json
from pathlib import Path
import sys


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
    problems = [f"Missing search result for {route}" for route in sorted(expected - data.keys())]
    for route, entry in sorted(data.items()):
        if not route.startswith("/") or not route.endswith("/") or ".." in Path(route).parts:
            problems.append(f"Invalid search route {route}")
        elif not (root / route.lstrip("/") / "index.html").is_file():
            problems.append(f"Search result has no rendered page for {route}")
        if not entry.get("title") or not entry.get("data"):
            problems.append(f"Search result has no title or fragments for {route}")
    for app, number in (("bookings", 5), ("register", 4), ("requests", 3)):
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
