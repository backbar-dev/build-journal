#!/usr/bin/env bash
# Stand in for `make brands` with an organisation's own pack module: copy
# the kit's example pack into _vendor/ as example.org/site-brand, pack
# acme, and name it in site.yaml. No network is needed.
set -euo pipefail
mod=example.org/site-brand
kit=_vendor/github.com/uppertoe/vps-site-brands
mkdir -p "_vendor/$mod/brands"
cp -R "$kit/brands/example" "_vendor/$mod/brands/acme"
perl -pi -e 's/^name: example$/name: acme/' "_vendor/$mod/brands/acme/brand.yaml"
printf '[module]\n  [[module.mounts]]\n    source = "brands"\n    target = "assets/brands"\n' > "_vendor/$mod/hugo.toml"
printf '# %s v0.1.0\n' "$mod" >> _vendor/modules.txt
MOD="$mod" perl -0pi -e 's{\nrequire \(\n}{\nrequire (\n\t$ENV{MOD} v0.1.0\n}' go.mod
perl -0pi -e "s/  name: neutral\n  module: github.com\/uppertoe\/vps-site-brands\n/  name: acme\n  module: example.org\/site-brand\n/" site.yaml
grep -q '^  name: acme' site.yaml
python3 scripts/site.py access
