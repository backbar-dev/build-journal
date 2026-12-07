#!/usr/bin/env bash
# A file in content/ that is in no page's folder.
bash testdata/add-emergency-section.sh
mkdir -p content/handbook/extra
printf 'codes\n' > content/handbook/extra/codes.txt
