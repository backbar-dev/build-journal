#!/usr/bin/env bash
# A protected page written as .markdown, which the leak check would not
# read, has its text repeated on an emergency page.
bash testdata/add-emergency-section.sh
printf -- '---\ntitle: Weekend rota\n---\n\nThe manager on call this week is reached through the front desk.\n' > content/staff/rota.markdown
printf '\nThe manager on call this week is reached through the front desk.\n' >> content/handbook/fire-evacuation/index.md
