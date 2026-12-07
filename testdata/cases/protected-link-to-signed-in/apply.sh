#!/usr/bin/env bash
# A protected page, which the organisation's network can read, links to a page
# inside a signed_in section.
bash testdata/add-signed-in-section.sh
printf '\nThis month'\''s roster is on [the roster page](/rosters/december/).\n' >> content/staff/after-hours-contacts/index.md
