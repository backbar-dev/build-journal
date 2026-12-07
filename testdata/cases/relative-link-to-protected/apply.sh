#!/usr/bin/env bash
# An emergency page links to a protected page by a relative address.
bash testdata/add-emergency-section.sh
printf '\nThe manager on call is listed on [the contacts page](../../staff/after-hours-contacts/).\n' >> content/handbook/fire-evacuation/index.md
