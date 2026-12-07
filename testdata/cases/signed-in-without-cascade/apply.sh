#!/usr/bin/env bash
# On a protected site, the cascade that keeps a signed_in section out of
# the search index is gone, so the index, which the organisation's
# network can fetch, lists the signed_in page.
bash testdata/add-signed-in-section.sh protected
perl -ni -e 'print unless /rosters/' hugo.toml
! grep -q 'rosters' hugo.toml
