#!/usr/bin/env bash
# The content editor is switched off in site.yaml but its files remain.
perl -pi -e 's/^cms: true$/cms: false/' site.yaml
