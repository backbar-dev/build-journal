#!/usr/bin/env bash
# Renovate has moved go.mod to a new release of the brand module, but
# make brands has not refreshed _vendor/.
perl -pi -e 's{(github.com/uppertoe/vps-site-brands) v\S+}{$1 v9.9.9}' go.mod
grep -q 'vps-site-brands v9.9.9' go.mod
