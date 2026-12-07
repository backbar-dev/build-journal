#!/usr/bin/env bash
# On a protected site, an emergency page repeats a sentence from a protected
# page, which a card must not read.
bash testdata/add-emergency-section.sh protected
printf '\nThe manager on call carries the after-hours phone overnight and at weekends.\n' >> content/handbook/fire-evacuation/index.md
