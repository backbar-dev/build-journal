#!/usr/bin/env bash
# An emergency page links to a page inside a protected section, which would
# show a card the protected page's address and send it to sign in.
bash testdata/add-emergency-section.sh
printf '\nThe manager on call is listed on [the contacts page](/staff/after-hours-contacts/).\n' >> content/handbook/fire-evacuation/index.md
