#!/usr/bin/env bash
# On a protected site with emergency sections, a custom 404 page lists every
# page, protected ones included. The leak check reads it as a card would.
bash testdata/add-emergency-section.sh protected
cat > layouts/404.html <<'HTML'
<!doctype html>
<html lang="en"><head><title>Not found</title></head>
<body>{{ range site.RegularPages }}<a href="{{ .RelPermalink }}">{{ .Title }}</a> {{ end }}</body></html>
HTML
