#!/usr/bin/env bash
# An emergency page links to a protected section's landing page. The build
# passes, because the landing page gives nothing away, but the author is
# warned that a card is asked to sign in there.
bash testdata/add-emergency-section.sh
printf '\nStaff can find more in [the staff resources](/staff/).\n' >> content/handbook/fire-evacuation/index.md
