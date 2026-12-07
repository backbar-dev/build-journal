#!/usr/bin/env bash
# On a protected site with an emergency section, the cascade line that keeps
# the protected sections out of the theme's sidebar is gone. The Handbook
# layout lists only the current section's own pages, so emergency pages
# still show a card nothing from the protected sections, and the check
# passes. (Before the Handbook layout, the theme's sidebar listed every
# page, and this case was caught.)
bash testdata/add-emergency-section.sh protected
perl -ni -e 'print unless /target = \{ path = "\/staff" \}/' hugo.toml
! grep -q 'path = "/staff"' hugo.toml
