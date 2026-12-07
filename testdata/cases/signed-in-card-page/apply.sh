#!/usr/bin/env bash
# A card page in a signed_in section, which a card never opens.
bash testdata/add-signed-in-section.sh
perl -0pi -e 's/(\ncms: )/\ncard_pages:\n  - path: \/rosters\/\n    label: Rosters\n$1/' site.yaml
grep -q 'path: /rosters/' site.yaml
