#!/usr/bin/env bash
# On a protected site with emergency sections, a protected page shows an
# image from static/images/ instead of keeping it beside the page.
bash testdata/add-emergency-section.sh protected
cp static/images/logo.svg static/images/floor-plan.svg
printf '\n![The floor plan of the building.](/images/floor-plan.svg)\n' >> content/staff/after-hours-contacts/index.md
