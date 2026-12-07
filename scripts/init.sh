#!/usr/bin/env bash
# init.sh: turn a fresh copy of vps-static-site-template into your site.
#
# Run it once, from the repository root, straight after "Use this template":
#
#   scripts/init.sh
#
# It asks for the site's name, address and owner, and whether you want the
# content editor; writes site.yaml; replaces the example pages with an empty
# home page; removes the files that belong only to the template; and runs
# make check. It changes nothing outside this folder.
#
# It checks the tools first (Hugo at the version in .hugo-version, Python 3
# with PyYAML) and changes nothing until they are right. If the checks at the
# end fail, fix what they report and run it again: it then skips the setup it
# has already done and runs only the remaining steps.
#
# For CI and scripted use, every answer can be given as a flag:
#   scripts/init.sh --slug rota-guide --host rota --title "Rota guide" \
#     --domain example.org --owner example-org --repo rota-guide \
#     --codeowner jsmith --access public --cms yes --yes
set -euo pipefail

cd "$(dirname "$0")/.."

# The last steps, shared by a first run and a run after the checks failed.
finish() {
  echo "Writing the settings that follow from site.yaml."
  python3 scripts/site.py access
  echo "Running the checks."
  if ! make check; then
    echo >&2
    echo "init.sh: the site is set up, but make check failed. Fix what it reports," >&2
    echo "then run scripts/init.sh again to finish." >&2
    exit 1
  fi
  rm -- "$0"
  echo
  echo "The site is set up. Commit the result, then open the repository with your"
  echo "assistant, which follows AGENTS.md, and describe the sections you want."
  echo "Preview it with: make serve"
}

# Hugo and PyYAML, before anything is changed.
preflight() {
  make -s hugo-version || exit 1
  python3 -c 'import yaml' 2>/dev/null \
    || { echo "init.sh: Python 3 with PyYAML is needed: python3 -m pip install pyyaml" >&2; exit 1; }
}

if [[ ! -f site.yaml ]]; then
  echo "init.sh: site.yaml is missing; run this from a copy of the template." >&2
  exit 1
fi
if ! grep -q '^slug: example-site$' site.yaml; then
  # site.yaml has been written by an earlier run, whose checks failed.
  echo "init.sh: site.yaml is already set up; running the remaining steps."
  preflight
  finish
  exit 0
fi

slug="" host="" title="" domain="" owner="" repo="" codeowner="" access="" cms="" yes=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --slug) slug="$2"; shift 2 ;;
    --host) host="$2"; shift 2 ;;
    --title) title="$2"; shift 2 ;;
    --domain) domain="$2"; shift 2 ;;
    --owner) owner="$2"; shift 2 ;;
    --repo) repo="$2"; shift 2 ;;
    --codeowner) codeowner="$2"; shift 2 ;;
    --access) access="$2"; shift 2 ;;
    --cms) cms="$2"; shift 2 ;;
    --yes) yes=1; shift ;;
    *) echo "init.sh: unknown option $1" >&2; exit 2 ;;
  esac
done

# Defaults from the git remote, when there is one.
remote="$(git remote get-url origin 2>/dev/null || true)"
if [[ "$remote" =~ github\.com[:/]([^/]+)/([^/.]+)(\.git)?$ ]]; then
  owner="${owner:-${BASH_REMATCH[1]}}"
  repo="${repo:-${BASH_REMATCH[2]}}"
fi

# Lower case, without bash 4 (macOS ships bash 3.2).
lc() { printf '%s' "$1" | tr '[:upper:]' '[:lower:]'; }

ask() { # ask VAR "question" "default"
  local var="$1" q="$2" def="${3:-}" ans
  if [[ -n "${!var}" ]]; then return; fi
  if [[ $yes -eq 1 ]]; then printf -v "$var" '%s' "$def"; return; fi
  read -r -p "$q${def:+ [$def]}: " ans
  printf -v "$var" '%s' "${ans:-$def}"
}

# The repository's own address, when it was cloned from GitHub.
origin_owner="" origin_repo=""
if url="$(git remote get-url origin 2>/dev/null)" && [[ "$url" =~ github\.com[:/]([A-Za-z0-9-]+)/([A-Za-z0-9._-]+)$ ]]; then
  origin_owner="${BASH_REMATCH[1]}"; origin_repo="${BASH_REMATCH[2]%.git}"
fi
ask repo "GitHub repository name" "$origin_repo"
ask owner "GitHub owner (the organisation that holds the server's sites)" "$origin_owner"
ask slug "The server's name for the site (lower case, digits, hyphens)" "$(lc "$repo")"
ask title "The site's name as readers see it" ""
ask host "The address the site is served at, before the domain" "$slug"
ask domain "The server's domain, such as example.org" ""
# CODEOWNERS accepts a person or a team, never an organisation, so a
# repository under an organisation names the person who approves changes to
# the site's access and its CI.
owner_type=""
if command -v gh >/dev/null 2>&1; then
  owner_type="$(gh api "users/$owner" --jq .type 2>/dev/null || true)"
fi
codeowner_default=""
[[ "$owner_type" == "User" ]] && codeowner_default="$owner"
ask codeowner "GitHub username of the person who approves changes to site.yaml and CI" "$codeowner_default"
ask access "Who may read the site: public (sections can still be protected or emergency) or protected (sign-in for every page apart from emergency sections)" "protected"
ask cms "Do you want the in-browser content editor at /admin? yes or no" "yes"

fail() { echo "init.sh: $*" >&2; exit 1; }
[[ "$slug" =~ ^[a-z][a-z0-9-]{0,40}$ ]] || fail "the site's name must be lower-case letters, digits and hyphens, starting with a letter"
[[ "$host" =~ ^[a-z][a-z0-9-]{0,40}$ ]] || fail "the address must be one lower-case label, such as 'regional'"
[[ "$domain" =~ ^([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$ ]] || fail "the server's domain is required, and must look like example.org"
[[ -n "$title" && ${#title} -le 80 && "$title" != *[\"\\{}]* ]] || fail "the title is required: one line of at most 80 characters, without quotes, braces or backslashes"
[[ "$owner" =~ ^[A-Za-z0-9-]+$ && "$repo" =~ ^[A-Za-z0-9._-]+$ ]] || fail "the GitHub owner and repository are required"
[[ "$codeowner" =~ ^[A-Za-z0-9-]+$ ]] || fail "the GitHub username of the person who approves changes is required (--codeowner)"
if command -v gh >/dev/null 2>&1; then
  codeowner_type="$(gh api "users/$codeowner" --jq .type 2>/dev/null || true)"
  [[ -z "$codeowner_type" || "$codeowner_type" == "User" ]] || fail "$codeowner is an organisation; CODEOWNERS needs a person's GitHub username"
fi
case "$access" in public|protected) ;; *) fail "the access must be public or protected" ;; esac
case "$(lc "$cms")" in yes|y|true) cms=true ;; no|n|false) cms=false ;; *) fail "answer yes or no for the content editor" ;; esac

preflight

if [[ $yes -ne 1 ]]; then
  echo
  echo "The site will be set up as follows."
  echo "  Name:            $slug"
  echo "  Title:           $title"
  echo "  Address:         https://$host.$domain/"
  echo "  Repository:      $owner/$repo"
  echo "  Approver:        @$codeowner (CODEOWNERS)"
  echo "  Access:          $access"
  echo "  Content editor:  $cms"
  read -r -p "Continue? [y/N] " ok
  [[ "$ok" =~ ^[Yy] ]] || fail "nothing has been changed"
fi

# Files that belong to the template, not to a site.
git rm -rq --ignore-unmatch testdata .github/workflows/template-selftest.yml
rm -rf testdata .github/workflows/template-selftest.yml

# The example sections, their menu entries and their editor collections.
git rm -rq content/guidelines content/staff
rm -rf content/guidelines content/staff
perl -0pi -e 's/^[ \t]*# >>> example.*?# <<< example\n//gms' hugo.toml static/admin/config.yml
export TITLE="$title"
perl -pi -e 's/^  description = .*$/  description = "$ENV{TITLE}"/' hugo.toml

cat > content/_index.md <<EOF
---
title: "$title"
---
EOF

# The site's own module path, which Hugo reads beside the brand packs.
perl -pi -e "s{^module .*}{module github.com/$owner/$repo}" go.mod

cat > site.yaml <<EOF
# site.yaml: what this site is, where it is served, and who may read each
# part of it.
#
# The server owner applies this file: \`make snippet\` prints the routes they
# add to the server, and \`make access\` writes the settings that keep
# protected pages out of the public parts of the site. Change access only
# here, then run \`make access\` and commit both files. AGENTS.md explains how
# to decide each section's access.

# The server's name for the site: lower-case letters, digits and hyphens.
slug: $slug

# The site is served at https://<host>.<domain>/.
host: $host
domain: $domain

# The site's name as readers see it, in the header and the browser tab.
title: "$title"

# The organisation's brand pack: name is the pack, and module is the Go
# module that holds it. AGENTS.md asks which. Run make access and make
# brands after a change.
brand:
  name: neutral
  module: github.com/uppertoe/vps-site-brands

# The GitHub repository that holds this site, as owner/name.
repo: $owner/$repo
branch: main

# Who may read the site as a whole.
#   public     anyone, apart from the sections below marked protected or
#              emergency
#   protected  only the site's User role, apart from emergency sections
# The gateway gives the User role to people and to the organisation's network.
access: $access

# Every folder directly under content/ is listed here once, with its access
# and one sentence saying who reads it and why it has that access. The home
# page and any page directly in content/ follow the site's access above, and
# every page and folder inside a section follows the section's access.
#   public     anyone; not allowed on a protected site
#   protected  only the site's User role, which the gateway may also give
#              to the organisation's network
#   signed_in  only a person who has signed in with the site's User role;
#              the organisation's network does not open it, and neither
#              does a card
#   emergency  the User role and Emergency access cards, which open
#              nothing else
# A section may also say offline: false to keep its pages off devices.
# AGENTS.md lists the questions to answer before adding a section.
sections: []

# The pages a card's QR code can open, each with the label the gateway
# shows. Each is in an emergency section, or in a protected section for a
# User card; an emergency section needs one. For example:
#   card_pages:
#     - path: /handbook/
#       label: Emergency handbook

# Saving pages for offline use, for offline_days after they were saved,
# and a "Recently viewed" list for a person who has signed in. AGENTS.md
# asks about each.
offline: true
offline_days: 30
recently_viewed: true

# The content editor at /admin, which lets people edit pages in the browser
# without a GitHub account.
cms: $cms

# Set to true if any page could identify a patient, even without a name: a
# case description, a photograph or a rare combination of details. CI then
# refuses to build the site until the server owner has decided how it can go
# ahead.
patient_information: false
EOF

if [[ "$cms" == false ]]; then
  git rm -rqf static/admin
  rm -rf static/admin
fi

# The site's README replaces the template's, which describes starting a site.
mv docs/README.site.md README.md
perl -pi -e 's/^# Starter site$/# $ENV{TITLE}/' README.md
# The template's approver is replaced by yours, in CODEOWNERS only.
CODEOWNER="$codeowner" perl -pi -e 's{\@uppertoe\b}{\@$ENV{CODEOWNER}}g' .github/CODEOWNERS

finish
