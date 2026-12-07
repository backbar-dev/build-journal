#!/usr/bin/env bash
# A section is declared, but the content editor does not know about it.
mkdir -p content/rota
printf -- '---\ntitle: Rota\n---\n\nThe rota for next month.\n' > content/rota/_index.md
perl -0pi -e 's/(  - path: staff\n)/  - path: rota\n    access: protected\n    reason: The monthly rota, which only department staff need.\n$1/' site.yaml
python3 scripts/site.py access >/dev/null
