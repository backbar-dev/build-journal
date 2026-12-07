#!/usr/bin/env bash
# The card page names an address that no page has.
bash testdata/add-emergency-section.sh
perl -pi -e 's|^  - path: /handbook/$|  - path: /handbook/anaphylaxis/|' site.yaml
grep -q "path: /handbook/anaphylaxis/" site.yaml
