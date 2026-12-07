#!/usr/bin/env bash
# site.yaml names a pack the old way, without the module that holds it.
perl -0pi -e 's/brand:\n  name: neutral\n  module: [^\n]*\n/brand: acme\n/' site.yaml
grep -q '^brand: acme' site.yaml
