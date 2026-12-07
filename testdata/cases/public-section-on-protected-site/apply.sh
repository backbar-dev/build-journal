#!/usr/bin/env bash
# The site is protected, yet one section still says public.
perl -pi -e 's/^access: public$/access: protected/' site.yaml
