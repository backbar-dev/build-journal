---
title: The static site template
summary: A starting point for a department website that declares who may read each section, proves at every build that no page reaches wider readers, and gives the server owner the routes to paste in.
status: in development
contact: Eamonn Upperton
decided-by: Eamonn Upperton, for the department's data lab, with the author of each site
weight: 6
lastmod: 2026-12-05
---

The static site template is the starting point for a department website,
such as a handbook or a set of published guidelines. A site made from it is
written in Markdown, built with Hugo and the Hextra theme, and served by the
department's server beside its other tools. The template lives in the
`vps-static-site-template` repository, and each new site is a copy of it in
its own repository.

The template is built so that an author can work on a site with an AI
assistant and still keep each page to its proper readers. One file,
`site.yaml`, says who may read each section. The server enforces those
rules through a block of routes that the template prints for the server
owner, and the template's checks fail any build that would show a page to
readers wider than its own. The template also carries a content editor for
people without a GitHub account, a layout in the organisation's brand, and
offline saving for phones.

[Building a tool](../platform/building-a-tool.md) explains when to choose
this template rather than an app.

## The pages

[Who may read each section](who-may-read.md) sets out the four kinds of
access, the shapes a site can take, and the questions the assistant asks
before it decides.
[The leak checks](the-leak-checks.md) explains how the build proves that no
page reaches readers wider than its own, and where that proof stops.
[Putting a site on the server](putting-a-site-on-the-server.md) covers the
generated routes that the server owner pastes in, and how the
[site builder](../orchestrator/_index.md) builds and serves each site.
[The content editor](the-content-editor.md) explains editing in the browser
at `/admin`, and who may do it.
[Offline saving and recently viewed](offline-and-recently-viewed.md) covers
what a phone or computer keeps, for whom, and for how long.
[The Handbook design](the-handbook-design.md) describes the layout and the
brand pack it names, from the kit or from an organisation's own repository.

## Decisions still open

- The label shown beside a signed-in section, "Staff sign in on every
  computer", is proposed and has not yet been approved; the labels for the
  other three kinds of access were approved on 4 December 2026.
- The decisions checklist that the assistant walks each author through is
  in an open pull request and has not yet been merged.
