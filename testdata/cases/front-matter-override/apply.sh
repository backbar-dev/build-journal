#!/usr/bin/env bash
# A protected page puts itself back into the site-wide lists, and so into
# the search index and the sitemap.
perl -0pi -e 's/^title: (.*)$/title: $1\nbuild:\n  list: always\nsitemap:\n  disable: false\nexcludeSearch: false/m' content/staff/after-hours-contacts/index.md
