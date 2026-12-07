#!/usr/bin/env bash
# A protected page copies a sentence from a signed_in page.
bash testdata/add-signed-in-section.sh protected
printf '\nThe second manager on the weekend roster swaps to the north office on the last Friday.\n' >> content/staff/after-hours-contacts/index.md
