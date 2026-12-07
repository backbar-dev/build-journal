#!/usr/bin/env bash
# site.yaml names a brand pack that the kit's module does not hold.
perl -0pi -e 's/  name: neutral\n/  name: nope\n/' site.yaml
grep -q '^  name: nope' site.yaml
python3 scripts/site.py access
