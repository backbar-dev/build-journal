---
title: The Handbook design
summary: The layout every site takes, the brand packs that give it an organisation's look, and why every file is served from the site itself.
weight: 6
lastmod: 2026-12-05
---

Every site made from the template takes the same layout, called the
Handbook. A reader who knows one department site can therefore find their
way around another, and an author spends their time on the pages rather
than on the look. The layout replaces the Hextra theme's own page
templates, and authors do not restyle it page by page.

## The layout

| Part of the page | What it gives the reader |
|---|---|
| The header band | The organisation's logo and the site's name, in the brand's colours, with search beside them |
| The section menu | Every section's landing page beside every page, each with its colour and its access label, and the pages of the current section |
| The In short box | The few facts a reader needs first, at the top of a page, each with an icon and a short label |
| On this page | The headings of a long page, for moving within it |
| The foot of the page | The previous and next pages, and print, copy-link and edit actions |
| Search as you type | Results from the site's own search index, with the slash key to start a search |
| The phone menu | The section menu, search and recently viewed pages, behind one Menu button on a phone |

The section menu shows each section's access in words, so a reader knows
before following a link whether it will ask them to sign in. On a public
page, a section that needs sign-in is listed by its landing page, with a
note that its pages need sign-in. The menu never lists the pages of a section other than the current one,
because their readers may differ. An emergency section always takes the
fixed danger colour, whatever the brand.

The layout's motion is brief and stops altogether when a reader's device
asks for reduced motion.

## Spacing, type and corners

The layout's stylesheet opens with a scale of custom properties, and every
margin, padding, gap, font size and corner in the layout is one of its
steps. The organisation's apps, made from the app template, use the same
names and steps, so a site and an app from one organisation keep the same
rhythm.

| Steps | Values | Used for |
|---|---|---|
| `--space-1` to `--space-8` | 4, 8, 12, 16, 24, 32, 48 and 64 px | Every margin, padding and gap |
| `--text-xs` to `--text-xl` | 13, 15, 18, 20 and 24 px | Labels, small print, body text, the lede and `h3`, and `h2` |
| `--text-2xl`, `--text-display` | 30 to 40 px; 36 to 48 px | A page's title; the home page's title |
| `--radius-s`, `--radius-m`, `--radius-l` | 6, 12 and 18 px | Labels; fields and buttons; cards and boxes |
| `--measure` | 68 characters | The longest line of a paragraph |

A site's body text is 18 px, one step larger than an app's, because a site's
pages are read at length.

The layout keeps to a few rules that stop a site looking machine-made. A
section's colour appears as a small square beside its name, in the menu and
on its card, and never as a coloured rule along the top of each card. Cards
carry a border and no shadow, and they do not move under the pointer. An
access label is a square-cornered label, so that it is never mistaken for a
button. The focus ring is ink inside the brand's highlight, so that one of
the two rings stands out on a white page and on the header band alike.

Sites are light only. The layout sets `color-scheme: light`, and a brand
pack's dark colours are not used. A reworked dark mode will come from the
design-systems work, and a site will offer it only once it is approved.

## The brand packs

A brand pack gives a site an organisation's logo, its colours, the colours
offered to sections in order, the coloured line under the header, one
header motif and its heading font. `brand` in `site.yaml` names the pack and
the Go module that holds it. The kit's
[brands repository](../brands/_index.md) holds the neutral pack, which a new
site shows, and a fictional example. An organisation keeps its own pack in a
repository of its own, which may be private, and the assistant asks the
author which pack the site should have.

The colours that mark importance and danger are not part of any pack. They
are the same in every pack, so that no organisation's palette can make an
emergency look routine.

A pack may ship its own fonts. The site publishes each from its own
address under `/brands/`, with the font's licence beside it, so a page
never fetches a font from another site.

An author never copies an organisation's logo or colours into a site. The
site takes the pack's module as a Hugo module, kept inside the repository
by `make brands`, and `make check` stops with the command to run when the
module or the pack is missing. Renovate offers each new release of the
pack's repository as a pull request, and the author then runs
`make brands` to refresh the copy kept in the site.

## Nothing from other sites

A site made from the template loads nothing from another site: no scripts,
style sheets, fonts, images or embedded pages. The theme, the search
library, the content editor and the brand packs' fonts are all kept in the
repository, and `VENDOR.md` lists each outside file with its version and
checksum. The layout's own script runs from the site, with no inline script
or style, so it works under a strict Content Security Policy.

Because every file is kept in the repository, the site builder needs no
network during a build, and a reader's browser asks no other server for
anything while it shows a page. The theme's maths, diagram and image-zoom features fetch their
scripts from elsewhere, so they stay off, and the checks refuse any page or
layout that loads a script or style sheet from another site.
