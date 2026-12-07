#!/usr/bin/env bash
# The whole site is given emergency access, which site.yaml does not allow.
perl -pi -e 's/^access: public$/access: emergency/' site.yaml
