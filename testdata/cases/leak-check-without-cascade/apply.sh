#!/usr/bin/env bash
# The cascade is gone, so the protected pages are back in the search index,
# the sitemap and the navigation.
perl -ni -e 'print unless /target = \{ path = "\{?\/staff/' hugo.toml
! grep -q 'path = "{/staff' hugo.toml
