---
title: Putting a site on the server
summary: The routes the template prints for the server owner, what they enforce, and how the site builder builds and serves each site.
weight: 3
lastmod: 2026-12-05
---

A site goes live in two halves. The author prepares the repository, and the
server owner adds the site to the server. The author never touches the
server, and the server owner never edits the site's pages.

```mermaid
flowchart LR
  A["Author: site.yaml and pages"] -->|make check, push| R["Site repository"]
  A -->|make snippet| S["Printed snippet"]
  S -->|pasted by the server owner| SR["Server repository"]
  SR -->|signed deploy| C["Caddy routes"]
  R -->|webhook on each push| B["Site builder"]
  B -->|builds and swaps in| W["Live folder"]
  C -->|serves, behind the gateway| W
```

## The snippet

`make snippet` reads `site.yaml` and prints everything the server owner
adds for the site, numbered in the order the owner applies it:

1. the site's entry in the site builder's list of sites, naming the
   repository, the branch and the folder it publishes to;
2. one command that generates the site's webhook secret, stores it
   encrypted on the server and registers the webhook on the site's GitHub
   repository, without showing the secret;
3. the site's block of Caddy routes;
4. when the site uses the content editor, the repository, address and role
   to add to the editor's settings;
5. the commands that re-render the server's routes, check that Caddy
   accepts them, and commit the change;
6. the roles and cards to give out on the gateway's admin pages.

A server made from the server template ships the site builder switched off,
and the snippet says to switch it on with the first site. The site builder's
routes define the error pages that every site block uses.

The server owner pastes the snippet into the server repository, reviews the
change through a pull request, and the server deploys it. The snippet
starts with a comment saying that it was written from the site's
`site.yaml`, and that a change of access belongs there rather than in the
server's copy.

## What the routes enforce

The Caddy block serves the site's built folder and puts each part of it
behind the right guard from the [sign-in gateway](../gateway/_index.md).

| Part of the site | Guard in the routes |
|---|---|
| A protected site as a whole | The site's User role on every path |
| Each protected section of a public site | The site's User role |
| Each emergency section | The Emergency access role, which cards hold, as well as the User role |
| Each signed_in section | A guard that admits only a person who has signed in with the User role, never a network or a card |
| The theme's shared files on a protected site with emergency sections | The Emergency access role, so that a card's page shows in full; the search index keeps the User role |
| `/admin` on a public site with sections that need sign-in | The site's User role, because the editor's settings name every section |
| Everything else on a public site | Open |

The block also carries marker comments that the server's tooling reads.
They declare the site as an app on the gateway, with its label, its card
role and its card pages. A site that is public in full is declared public
with its reason instead. When a site first gains emergency sections, the
server's own checks flag the new card role, and the server owner approves
it once its paths match the site block.

## How the site builder builds and serves it

The [site builder](../orchestrator/_index.md) is the program on the server
that turns each site's repository into the pages people read. When the
author pushes to the site's branch, GitHub sends the builder a signed
webhook. The builder fetches the latest commit, runs Hugo with fixed
options, refuses an empty result, and swaps the new version into the site's
live folder in one step. Caddy then serves that folder. The builder also
builds every site once each time it starts, so a site needs no backup on
the server. Its status page shows each site's last build.

The template is shaped to suit the builder. The site builder runs no build
commands of the site's own and does not fetch Hugo modules, so the template
keeps its theme and its brand pack inside the repository. A pack from a
private repository therefore needs no access from the server. The builder runs
the version of Hugo named in the server's settings, and the template's
`.hugo-version` file must match it. `make` refuses an older Hugo, which
fails on the theme, and warns about a newer one.

The site builder does not run the leak checks. They run in the site's
continuous integration, so the author keeps the branch green before relying
on a push to go live.

## What the server needs for the layout

Three features of the gateway support the Handbook layout. Until each is in
place on a server, the site still works and only the part that depends on
it stays off.

- **The guard for signed_in sections.** The snippet guards a signed_in
  section with the gateway's person-only guard. The server's routes must
  provide that guard before a snippet that uses it is pasted, or Caddy
  refuses the routes and the server's Caddy check fails.
- **The reader header.** The gateway's guards tell the browser which kind
  of reader they admitted: a person, a network or a card. The site saves a
  page that needs sign-in only when the header is present, so without it
  no such page is saved on any device.
- **The sign-out mark.** When a person signs out, the gateway leaves a mark
  that the site can read, and the next page opened on that device clears
  the saved copies of pages that need sign-in.

The site's Content Security Policy must also allow the site's own service
worker.

## Changing access later

The author changes `site.yaml`, runs the checks and pushes. The site's own
pages change at the next build, but the server's routes change only when
the server owner pastes the new site block and the server deploys it. Until
then, a section that the author has just made protected is still served
without sign-in, so the author adds nothing confidential to it until the
server owner confirms the change.
