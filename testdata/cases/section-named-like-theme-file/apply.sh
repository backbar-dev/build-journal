#!/usr/bin/env bash
# A section takes a name that one of the theme's shared files matches, so
# the card role's guard on that file would open the section to cards. No
# pattern in SHARED_FILES matches a section name today, so the case first
# widens the favicon pattern as a careless edit might.
perl -0pi -e 's|(SHARED_FILES = \(\n)|$1    "/favicon*",\n|' scripts/site.py
grep -q '"/favicon\*",' scripts/site.py
mkdir -p content/favicons
printf -- '---\ntitle: Icons\n---\n\nIcon files for staff.\n' > content/favicons/_index.md
perl -0pi -e 's/(    reason: Internal procedures and contact numbers that only department staff need\.\n)/$1  - path: favicons\n    access: protected\n    reason: Icon files that only department staff need.\n/' site.yaml
