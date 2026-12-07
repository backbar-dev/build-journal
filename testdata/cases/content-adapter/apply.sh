#!/usr/bin/env bash
# A content adapter in a protected section publishes a page under the
# emergency section, where a card could read it.
bash testdata/add-emergency-section.sh
cat > content/staff/_content.gotmpl <<'TMPL'
{{ $.AddPage (dict "path" "../handbook/codes" "title" "Door codes" "content" (dict "mediaType" "text/markdown" "value" "The store room door code is kept here.")) }}
TMPL
