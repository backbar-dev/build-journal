#!/usr/bin/env bash
# The whole site needs sign-in: no cascade, full search.
perl -pi -e 's/^access: public$/access: protected/; s/^    access: public$/    access: protected/' site.yaml
python3 scripts/site.py access >/dev/null
