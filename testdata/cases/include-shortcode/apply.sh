#!/usr/bin/env bash
# An emergency page includes a protected page's content, tables and all,
# which the text comparison would not find.
bash testdata/add-emergency-section.sh
printf '\n{{%% include "staff/after-hours-contacts" %%}}\n' >> content/handbook/fire-evacuation/index.md
grep -q include content/handbook/fire-evacuation/index.md
