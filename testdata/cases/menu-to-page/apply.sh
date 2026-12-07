#!/usr/bin/env bash
# The navigation bar, which every page shows, links into a protected section.
perl -0pi -e 's/(\[\[menu\.main\]\]\n    name = "Search")/[[menu.main]]\n    name = "After-hours contacts"\n    pageRef = "\/staff\/after-hours-contacts"\n    weight = 3\n  $1/' hugo.toml
grep -q 'After-hours contacts' hugo.toml
