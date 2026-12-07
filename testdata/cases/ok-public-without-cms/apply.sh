#!/usr/bin/env bash
# A site that is public in full, with no content editor.
perl -pi -e 's/^    access: protected$/    access: public/; s/^cms: true$/cms: false/' site.yaml
perl -pi -e 's/^    reason: Internal procedures.*$/    reason: Contact details that the department publishes for colleagues./' site.yaml
git rm -rq static/admin
python3 scripts/site.py access >/dev/null
