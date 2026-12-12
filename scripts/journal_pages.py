"""Read the YAML metadata on pages maintained by sync-journal.py."""
from pathlib import Path

import yaml


def metadata(page):
    page = Path(page)
    parts = page.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError(f"Expected generated YAML front matter in {page}")
    fields = yaml.safe_load(parts[1])
    if not isinstance(fields, dict):
        raise ValueError(f"Missing page metadata in {page}")
    return {key.lower(): value for key, value in fields.items()}


def search_setting(page):
    if Path(page).exists() and metadata(page).get("excludesearch") is True:
        return "excludeSearch: true\n"
    return ""
