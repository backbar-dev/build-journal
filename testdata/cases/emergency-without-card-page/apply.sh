#!/usr/bin/env bash
# An emergency section, but no card page that a card for it could open.
bash testdata/add-emergency-section.sh
perl -0pi -e 's/card_pages:\n  - path: \/handbook\/\n    label: Emergency handbook\n//' site.yaml
! grep -q '^card_pages:' site.yaml
