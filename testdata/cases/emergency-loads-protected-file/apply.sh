#!/usr/bin/env bash
# An emergency page shows an image kept in a protected section, which a card
# cannot load.
bash testdata/add-emergency-section.sh
cp static/images/logo.svg content/staff/floor-plan.svg
printf '\n![The floor plan of the building.](/staff/floor-plan.svg)\n' >> content/handbook/fire-evacuation/index.md
