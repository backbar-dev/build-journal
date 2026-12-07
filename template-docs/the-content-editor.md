---
title: The content editor
summary: Editing a site's pages in the browser at /admin, who may do it, and how each change reaches the site.
weight: 4
lastmod: 2026-12-05
---

A site made from the template can carry a content editor at `/admin`, so
that people who have never used GitHub can write and change pages in the
browser. The editor is Decap CMS, kept in the site's repository like every
other outside file. An author who does not want it answers no when
`scripts/init.sh` asks, and the template then removes the editor's folder
and sets `cms: false` in `site.yaml`.

## How a change is saved

The editor does not hold a GitHub account of its own. Each site's editor
settings point at the department's [editor broker](../editor/_index.md), a
small service on the server. When a person opens the editor, the broker
confirms through the [sign-in gateway](../gateway/_index.md) that the
person may edit this site. When the person saves, the broker commits the
change to the site's branch through one shared GitHub App, with the person
named as the commit's author. The push then reaches the
[site builder](../orchestrator/_index.md) like any other push, and the page
is live after the next build.

Every page carries an "Edit this page" link at its foot, which opens that
page in the editor. Images are saved beside the page that shows them, as
the leak checks require.

## Who may edit

Editing needs two things from the gateway, and the server owner gives out
both.

| What the person needs | What it allows |
|---|---|
| The site's editing role in the gateway's CMS app | The broker accepts the person's saves to this site's repository, and to no other site's. |
| The site's User role, on a site with any section that needs sign-in | The person can open `/admin`, which follows the site's access. |

The template has no separate Editor role inside the site. `/admin` follows
the site's access instead, because the editor's settings name every
section and its collections show every page.

| The site | Who may open `/admin` |
|---|---|
| Protected | The site's User role, as on every other page |
| Public with sections that need sign-in | The site's User role, which the routes require on `/admin` |
| Public in full | Anyone may open the editor, but the broker refuses to save for anyone without the site's editing role |

A break-glass card never opens `/admin` on any site, and the site's offline
saving never touches `/admin`.

## The rules the editor follows

Every section in `site.yaml` needs a matching collection in the editor's
settings, and the checks fail when one is missing. Each collection's
description states the section's access in a sentence, so an editor sees
who will read a page while writing it. On a public site, the collections of
sections that need sign-in offer no tags field, and neither do the
collections of signed_in sections on any site, for the reason given in
[The leak checks](the-leak-checks.md).

The block at the top of the editor's settings, which names the repository,
the branch and the broker's address, is written from `site.yaml` by
`make access` and is never edited by hand.
