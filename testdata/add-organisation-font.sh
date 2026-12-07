#!/usr/bin/env bash
# After add-organisation-pack.sh: give the acme pack a heading font of its
# own, Test Sans, a one-glyph font generated for the tests
# (testdata/fonts/make-test-font.py).
set -euo pipefail
pack=_vendor/example.org/site-brand/brands/acme
mkdir -p "$pack/fonts"
cp testdata/fonts/test-sans.woff2 testdata/fonts/LICENSE-test-sans.txt "$pack/fonts/"
perl -pi -e 's/^heading_font: .*/heading_font: Test Sans/' "$pack/brand.yaml"
perl -0pi -e 's{(\@import url\("\.\./fonts/fonts\.css"\);\n)}{$1\n\@font-face {\n  font-family: "Test Sans";\n  src: url("fonts/test-sans.woff2") format("woff2");\n  font-weight: 100 900;\n  font-display: swap;\n}\n}; s{--brand-font-heading: "Figtree"}{--brand-font-heading: "Test Sans"}' "$pack/brand.css"
grep -q 'url("fonts/test-sans.woff2")' "$pack/brand.css"
