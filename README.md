# vps-static-site-template

A starting point for a static website on the department's server: Hugo with
the Hextra theme, an optional in-browser content editor, and a declaration
of who may read each part of the site that the server enforces. The server's
orchestrator builds the site on every push, and Caddy serves it.

The template is meant to be safe to build on with an AI assistant.
`AGENTS.md` sets out the rules in the form an assistant follows, including
the questions it asks before deciding whether a section is public, protected
or open to break-glass cards, and `make check` fails on anything that would
show a page to readers wider than its own.

Before you start, read `docs/DECISIONS.md`. It sets out the seven decisions
that decide who can read the site, with what each choice means, and the
assistant goes through them with you.

## What the template gives you

- **Access declared in one file.** `site.yaml` says whether the site is
  public or protected, which sections need sign-in, and why. The server
  owner turns it into the server's rules with `make snippet`.
- **Sections for people who have signed in.** A `signed_in` section needs
  a person's own sign-in, even on a computer on the organisation's network,
  which the server lets into `protected` sections.
- **Emergency sections for break-glass cards.** Staff with the site's User
  role and anyone with an Emergency access card can read an `emergency`
  section. The card opens nothing else on the site.
- **Protected sections that stay protected.** On a public site, the build
  keeps protected and emergency pages out of the search index, the sitemap,
  the feeds and the navigation. `make check` fails if any page is shown to
  readers wider than its own.
- **A content editor** at `/admin` (Decap CMS) that saves changes to GitHub
  in the editor's name, so editors need no GitHub account. The server's
  sign-in gateway decides who may edit, site by site.
- **The Handbook layout, in the organisation's brand.** A header band in the
  brand's colours, the section menu beside every page with each section's
  access, an In short box, "On this page", search as you type, and a phone
  menu. `brand` in `site.yaml` names the pack and the module that holds it:
  the kit's neutral pack, or an organisation's own pack from its own
  repository.
- **Pages that open without a connection.** A phone or computer keeps a copy
  of the pages it has opened, as `site.yaml` allows; a page that needs
  sign-in is kept only for a person who signed in or for the organisation's
  network.
- **Nothing loaded from other sites.** The theme, the search library and
  the editor are vendored, with their versions and checksums in `VENDOR.md`.

## Starting a site

You need Git, Hugo (the extended edition, at the version in
`.hugo-version`), Python 3 with PyYAML (`python3 -m pip install pyyaml`),
`make`, and a GitHub account in the organisation that holds the server's sites.

1. On GitHub, choose **Use this template**, then **Create a new
   repository** in the organisation that holds the server's sites. A private repository
   suits most sites.
2. Clone the repository and run `scripts/init.sh` from its root. The script
   asks for the site's name, address and owner, removes the content editor
   if you do not want it, replaces the example pages, and runs the checks.
3. Commit the result and push.
4. Open the repository with your assistant and describe the site. The
   assistant asks who reads each section before it writes anything, and
   records the answers in `site.yaml`.
5. When the site is ready, follow `docs/DEPLOYING.md`. Run `make snippet`
   and send the output to the server owner, who adds the site to the server.

## Everyday commands

| Command | What it does |
|---|---|
| `make serve` | Shows the site at http://localhost:1313 and rebuilds it as you edit. |
| `make check` | Runs everything CI runs. Run it before every commit. |
| `make access` | Rewrites the settings that follow from `site.yaml`. |
| `make snippet` | Prints what the server owner adds to the server. |

## Where things are

| Path | Contents |
|---|---|
| `site.yaml` | The site's address, its access, the reason for each section and the pages a break-glass card can open. |
| `content/` | The pages, one folder per section. |
| `hugo.toml` | Search, the brand module and the theme's options. |
| `static/admin/` | The content editor and its collections. |
| `layouts/` | The Handbook layout, which replaces the theme's page templates, and the service worker. |
| `assets/css/handbook.css`, `assets/js/handbook.js` | The layout's style sheet and script. |
| `_vendor/` | The brand pack modules, vendored by `make brands`. Never edited. |
| `data/site.json` | Generated from `site.yaml` by `make access`. |
| `themes/hextra/` | The theme, vendored. Never edited. |
| `scripts/site.py` | The checks and the generated settings. |
| `docs/` | How to write pages, the site's writing style, and deployment. |

The `template-docs/` folder explains the template itself on the
department's docs sites, and a new site may delete it.

## Testing the template

`testdata/run-cases.sh` applies each deliberate mistake in
`testdata/cases/` to a copy of the template and checks that `make check`
catches it, and that the passing variants pass. CI runs it on every change
to the template; `scripts/init.sh` removes it from each new site.
