#!/usr/bin/env bash
# An emergency page links to a protected page with backslashes in raw HTML,
# which browsers read as slashes.
bash testdata/add-emergency-section.sh
link='<a href="\staff\after-hours-contacts\">The contacts</a>'
printf '%s\n' "$link" >> content/handbook/fire-evacuation/index.md
grep -qF "$link" content/handbook/fire-evacuation/index.md
