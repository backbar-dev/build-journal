#!/usr/bin/env bash
# A protected page is tagged, as if copied from a public page.
perl -0pi -e 's/^weight: 1$/weight: 1\ntags: [escalation]/m' content/staff/after-hours-contacts/index.md
grep -q escalation content/staff/after-hours-contacts/index.md
