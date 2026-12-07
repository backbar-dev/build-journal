#!/usr/bin/env bash
# add-signed-in-section.sh: give the example site a signed_in section,
# content/rosters/, with one page and its collection in the content editor.
# The cases that test the signed_in level start from it.
#
#   bash testdata/add-signed-in-section.sh            on the public example
#   bash testdata/add-signed-in-section.sh protected  with the site protected
set -euo pipefail

mkdir -p content/rosters/december
cat > content/rosters/_index.md <<'MD'
---
title: Rosters
weight: 4
---

The department's rosters, for staff who have signed in.
MD
cat > content/rosters/december/index.md <<'MD'
---
title: Roster for December
weight: 1
---

The second manager on the weekend roster swaps to the north office on the
last Friday of the month, when the regular manager is on leave.
MD

perl -0pi -e 's/(    reason: Internal procedures and contact numbers that only department staff need\.\n)/$1  - path: rosters\n    access: signed_in\n    reason: Staff rosters, which only a person who has signed in may read, even on the organisation\x27s network.\n/' site.yaml
perl -0pi -e "s/(  # <<< example\n)/  - name: rosters\n    label: 'Rosters'\n    description: 'Signed in only. Staff who have signed in can read these pages. A computer on the organisation\x27\x27s network cannot open them until someone signs in.'\n    folder: content\/rosters\n    create: true\n    preview_path: 'rosters\/{{dirname}}'\n    nested: { depth: 3 }\n    media_folder: ''\n    public_folder: ''\n    fields: *content_fields\n    meta: { path: { widget: string, label: Path, index_file: index } }\n\n\$1/" static/admin/config.yml

if [[ "${1:-}" == protected ]]; then
  perl -pi -e 's/^access: public$/access: protected/; s/^    access: public$/    access: protected/' site.yaml
fi
grep -q 'access: signed_in' site.yaml
grep -q 'folder: content/rosters' static/admin/config.yml
python3 scripts/site.py access >/dev/null
