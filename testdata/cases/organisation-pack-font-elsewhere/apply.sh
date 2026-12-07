#!/usr/bin/env bash
# An organisation's pack whose font rule points at another site.
bash testdata/add-organisation-pack.sh
bash testdata/add-organisation-font.sh
perl -pi -e 's{url\("fonts/test-sans.woff2"\)}{url("https://fonts.example.com/test-sans.woff2")}' _vendor/example.org/site-brand/brands/acme/brand.css
