# How it was built

This site is built from
[vps-static-site-template](https://github.com/uppertoe/vps-static-site-template)
and served by the department's server. `site.yaml` records its address and
who may read each part of it.

## Editing

- **In the browser:** open `/admin` on the site and sign in. Changes are
  saved to this repository in your name, and the site is rebuilt within a
  minute or two.
- **With an assistant:** open this repository with your assistant, which
  follows `AGENTS.md`. Run `make check` before every commit.

`docs/CONTENT.md` explains how pages, sections and images work, and
`docs/COPY.md` describes the site's writing style.

## Everyday commands

| Command | What it does |
|---|---|
| `make serve` | Shows the site at http://localhost:1313 and rebuilds it as you edit. |
| `make check` | Runs everything CI runs. |
| `make access` | Rewrites the settings that follow from `site.yaml`. |
| `make snippet` | Prints what the server owner adds to the server. |

## Changing who may read a section

Change `site.yaml`, run `make access` and `make check`, then send the output
of `make snippet` to the server owner. `docs/DEPLOYING.md` explains why a
section that has become protected should hold nothing confidential until
the server owner has applied the change. AGENTS.md explains when a section
should be emergency, open to break-glass cards.
