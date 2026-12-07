#!/usr/bin/env bash
# add-emergency-section.sh: give the example site an emergency section,
# content/handbook/, with one page, its collection in the content editor,
# and the section's landing page as the card page. The cases that test
# emergency access start from it.
#
#   bash testdata/add-emergency-section.sh            on the public example
#   bash testdata/add-emergency-section.sh protected  with the site protected
set -euo pipefail

mkdir -p content/handbook/fire-evacuation
cat > content/handbook/_index.md <<'MD'
---
title: Emergency handbook
weight: 3
---

These pages describe what to do in an emergency in the building.
MD
cat > content/handbook/fire-evacuation/index.md <<'MD'
---
title: Fire evacuation
weight: 1
---

Sound the alarm, close the doors behind you and lead everyone to the
assembly point in the car park.
MD

perl -0pi -e 's/(    reason: Internal procedures and contact numbers that only department staff need\.\n)/$1  - path: handbook\n    access: emergency\n    reason: Emergency procedures that staff and visitors with a break-glass card need in the building.\n/' site.yaml
perl -0pi -e 's/(\ncms: )/\ncard_pages:\n  - path: \/handbook\/\n    label: Emergency handbook\n$1/' site.yaml
perl -0pi -e "s/(  # <<< example\n)/  - name: handbook\n    label: 'Emergency handbook'\n    description: 'Emergency. Staff who have signed in can read these pages, and so can anyone who scans a break-glass card for this site.'\n    folder: content\/handbook\n    create: true\n    preview_path: 'handbook\/{{dirname}}'\n    nested: { depth: 3 }\n    media_folder: ''\n    public_folder: ''\n    fields: *content_fields\n    meta: { path: { widget: string, label: Path, index_file: index } }\n\n\$1/" static/admin/config.yml

if [[ "${1:-}" == protected ]]; then
  perl -pi -e 's/^access: public$/access: protected/; s/^    access: public$/    access: protected/' site.yaml
fi
grep -q 'access: emergency' site.yaml
grep -q 'folder: content/handbook' static/admin/config.yml
python3 scripts/site.py access >/dev/null
