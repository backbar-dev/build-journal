#!/usr/bin/env bash
# The card page is in a public section, which a card made for the emergency
# role cannot be sent to.
bash testdata/add-emergency-section.sh
perl -0pi -e 's/(card_pages:\n  - path: \/handbook\/\n    label: Emergency handbook\n)/$1  - path: \/guidelines\/\n    label: Guidelines\n/' site.yaml
grep -q "path: /guidelines/" site.yaml
