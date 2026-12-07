#!/usr/bin/env bash
# A public page links to a page inside an emergency section.
bash testdata/add-emergency-section.sh
printf '\nIn a fire, follow [the fire evacuation page](/handbook/fire-evacuation/).\n' >> content/guidelines/_index.md
