"""Fail on a link to the old repositories, or an old component name, in what
the site shows or documents.

Backbar's components were renamed, and their repositories moved to the
backbar-dev organisation, on 14 December 2026. The old repositories under
uppertoe/ are archived, so a link to one is dead for a reader. The records
under data/ are evidence of what happened, so they keep the names they were
written with; each such file is listed in ALLOWED with the reason, and the
pages that show them say what the old names are called now
(layouts/_partials/jr/renamed.html).

  scripts/check-names.py
"""
from pathlib import Path
import fnmatch
import re
import sys

ROOT = Path(__file__).resolve().parent.parent

# Where a reader, or the person who edits the site, meets a name.
SCAN = ["content", "layouts", "data", "docs", "template-docs", "assets", "README.md", "AGENTS.md",
        "VENDOR.md", "STRINGS.md", "Makefile", "hugo.toml", "site.yaml"]
SUFFIXES = {".md", ".html", ".json", ".toml", ".yaml", ".yml", ".css", ".js", ".txt", ""}

RETIRED = ["vps-base-template", "server-instance-template", "vps-scaffold-auth", "vps-app-kit",
           "vps-app-template", "vps-static-site-template", "vps-site-brands"]
CHECKS = [
    ("a link to a repository under uppertoe/", re.compile(r"github\.com/uppertoe/")),
    ("a retired component name", re.compile("|".join(map(re.escape, RETIRED)))),
]

# (file pattern, check, reason). A mention is allowed only where a pattern
# matches its file and the same check.
LINK, NAME = CHECKS[0][0], CHECKS[1][0]
ALLOWED = [
    ("data/builds/*.json", NAME, "A build record quotes the repository names it was written with, and its pull requests are keyed by them."),
    ("data/apps/*.json", NAME, "An app's page data repeats its build records and its rejected builds, which quote the old names."),
    ("data/rejected.json", NAME, "A rejected build quotes the commands and output of the day, such as go run vps-app-kit/cmd/kitgate."),
    ("data/rejected.json", LINK, "One rejected build quotes a Go test's output, which prints the package path of the day. It is text, not a link."),
    ("data/prs.json", NAME, "A pull request is keyed by the repository it was made in, and that repository has the old name."),
    ("data/site_history.json", NAME, "A commit subject from the club website's history says which template the site started from."),
    ("layouts/_partials/jr/renamed.html", NAME, "The note that tells the reader what each old name is called now."),
    ("layouts/apps/website.html", NAME, "The note that tells the reader which component the old name in a commit subject means."),
    ("STRINGS.md", NAME, "The wording register records the sentence that names the old components."),
    ("VENDOR.md", LINK, "hugo-orchestrate is not one of the renamed components, and its repository under uppertoe/ is public."),
]


def allowed(path, check):
    return any(fnmatch.fnmatch(path, pat) and check == c for pat, c, _ in ALLOWED)


def files():
    for entry in SCAN:
        p = ROOT / entry
        found = [p] if p.is_file() else sorted(p.rglob("*")) if p.is_dir() else []
        for f in found:
            if f.is_file() and f.suffix in SUFFIXES and "node_modules" not in f.parts:
                yield f


def main():
    problems, used = [], set()
    for f in files():
        rel = f.relative_to(ROOT).as_posix()
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for n, line in enumerate(lines, 1):
            for what, rx in CHECKS:
                m = rx.search(line)
                if not m:
                    continue
                if allowed(rel, what):
                    used.add((rel, what))
                    continue
                problems.append(f"{rel}:{n}: {what} ({m.group(0)}). Use the Backbar name and link to the backbar-dev repository.")
    if len(sys.argv) == 2:
        output = Path(sys.argv[1])
        if not (output / "index.html").is_file():
            raise SystemExit("The production home page is missing.")
        for f in output.rglob("*"):
            if f.is_file() and f.suffix in {".html", ".xml", ".json", ".txt"}:
                if CHECKS[0][1].search(f.read_text(encoding="utf-8").lower()):
                    problems.append(f"{f.relative_to(output)} exposes a retired repository path.")
    for p in problems:
        print(p, file=sys.stderr)
    if problems:
        print(f"{len(problems)} old name(s) or link(s) found.", file=sys.stderr)
        return 1
    print(f"No old repository links or retired names outside the {len(ALLOWED)} listed exceptions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
