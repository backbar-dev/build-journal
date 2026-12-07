#!/usr/bin/env bash
# An emergency page written as .mdown, which the leak check would not read,
# has its text repeated on a public page.
bash testdata/add-emergency-section.sh
printf -- '---\ntitle: Fire drill\n---\n\nThe fire drill begins with the warden closing every door on the floor.\n' > content/handbook/fire-drill.mdown
printf '\nThe fire drill begins with the warden closing every door on the floor.\n' >> content/guidelines/_index.md
