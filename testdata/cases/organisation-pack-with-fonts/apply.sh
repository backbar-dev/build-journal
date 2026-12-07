#!/usr/bin/env bash
# An organisation's pack module that ships its own fonts folder, which
# would replace the kit's fonts on the site.
bash testdata/add-organisation-pack.sh
cp -R _vendor/github.com/uppertoe/vps-site-brands/brands/fonts _vendor/example.org/site-brand/brands/fonts
