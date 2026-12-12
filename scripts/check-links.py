"""Check links against production files without requesting external sites."""
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit

ORIGIN = "https://journal.backbar.run/"


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.links = []
        self.ids = set()
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])


def check(root):
    pages = {p.relative_to(root).as_posix(): Page(p) for p in root.rglob("*.html")}
    if "index.html" not in pages:
        raise SystemExit("The production home page is missing.")
    errors = 0
    checked = 0
    for path, page in sorted(pages.items()):
        base = urljoin(ORIGIN, path.removesuffix("index.html"))
        for href in page.links:
            target = urlsplit(urljoin(base, href))
            if target.hostname != urlsplit(ORIGIN).hostname:
                continue
            checked += 1
            name = unquote(target.path).lstrip("/")
            if not name or name.endswith("/"):
                name += "index.html"
            if ".." in Path(name).parts or not (root / name).is_file():
                problem = "missing file"
            elif target.fragment and name in pages and unquote(target.fragment) not in pages[name].ids:
                problem = "missing fragment"
            else:
                continue
            print(f"{path}: {problem} for {href}")
            errors += 1
    print(f"Checked {checked} local links on {len(pages)} pages. Found {errors} errors.")
    return int(errors > 0)


if __name__ == "__main__":
    sys.exit(check(Path(sys.argv[1])))
