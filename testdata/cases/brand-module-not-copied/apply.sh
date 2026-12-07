#!/usr/bin/env bash
# site.yaml names an organisation's pack module that make brands has not
# copied into _vendor/.
perl -0pi -e 's/  name: neutral\n  module: [^\n]*\n/  name: acme\n  module: github.com\/your-org\/site-brand\n/' site.yaml
grep -q 'module: github.com/your-org/site-brand' site.yaml
python3 scripts/site.py access
