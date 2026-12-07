#!/usr/bin/env bash
# An emergency page links to a protected page with a percent-encoded address
# in raw HTML.
bash testdata/add-emergency-section.sh
echo '<a href="/st%61ff/after-hours-contacts/">The contacts</a>' >> content/handbook/fire-evacuation/index.md
grep -qF 'st%61ff' content/handbook/fire-evacuation/index.md
