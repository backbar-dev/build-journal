---
title: The leak checks
summary: How every build proves that no page is shown to readers wider than its own, what else the checks refuse, and where the proof stops.
weight: 2
lastmod: 2026-12-05
---

The server's routes decide who may fetch each page. They cannot stop a page
that everyone may fetch from quoting a page that only staff may read, from
linking to it, or from listing it in the search index. The template's
checks close that gap at build time. `make check` runs them on the author's
computer, and the site's continuous integration runs the same command on
every push and pull request, together with a scan for secrets in the
repository's history.

## Ranking every file

The checks rank each kind of access by how few people may read it: public,
then emergency, then protected, then signed_in. A page may show only what
every one of its own readers may read. The checks therefore build the site
in full, rank every built file by the section it sits in, and then look for
each page that needs sign-in in every file that wider readers can fetch.
Those files include the other pages, the search index, the sitemap, the
feeds and the theme's scripts.

For each page that needs sign-in, the checks look for three things:

| What the checks look for | Why it matters |
|---|---|
| The page's address | A link or a search entry tells wider readers that the page exists and where it is. |
| The page's title, when it is long enough to be distinctive | A title alone can give away a procedure or a person. |
| Runs of seven or more plain words from the page's text | Copied text gives away the content itself. |

A section's landing page and the home page are exempt from the address and
title checks, because each is the door to what lies behind it and every
reader sees it. Nothing below a landing page may appear to wider readers.

The checks also follow every link in every built page, relative links
included, and refuse a link from a page into a section with fewer readers,
apart from a link to that section's landing page. They refuse a page that
loads an image or file that some of its readers cannot open, which is why
each image lives beside the page that shows it. A link from an emergency
page to a protected section's landing page passes with a warning, because a
person with a card who follows it is asked to sign in.

When the checks fail, they name each file, what it shows and which page it
came from, and say how to fix it.

## What else the checks refuse

The checks also keep a site in a shape that the leak check can read and
that the server can serve safely.

- The checks refuse a folder under `content/` that `site.yaml` does not
  list, and a section without a landing page.
- The checks refuse access, search or sitemap settings in `hugo.toml` or in
  a page's front matter that would undo what `site.yaml` decides. The
  settings that follow from `site.yaml` are written by `make access` into
  marked blocks, and the checks fail if those blocks are out of date.
- The checks refuse any page format other than Markdown, because they read
  Markdown only, and refuse content adapters, which can publish a page
  under any section.
- The checks refuse shortcodes that show another page's or file's content,
  and refuse scripts, styles, embedded pages and event attributes in a
  page.
- The checks refuse any script or style sheet loaded from another site.
  The theme, the search library, the brand packs and the editor are all
  kept in the repository, with their versions and checksums listed in
  `VENDOR.md`.
- The checks refuse tags and categories on pages that need sign-in on a
  public site, and on signed_in pages on any site, because a tag's page
  lists every page that carries it.
- The checks refuse a site marked as holding patient information, as
  [Who may read each section](who-may-read.md) describes.

## Where the proof stops

The text comparison works on runs of seven or more plain words. A table, a
list or a short phrase copied from one page to another is not detected, and
neither is a phone number or a door code on its own. Authors therefore put
such facts only on the pages that are meant to show them, and the rules for
the assistant say so.

The checks prove what the built site shows. They do not prove that the
server enforces `site.yaml`; that depends on the server owner pasting in
the current routes.

## Testing the checks themselves

The template carries a set of deliberate mistakes in `testdata/cases/`.
Each case applies one mistake to a copy of the template, such as a public
page that links into a protected section, a relative link that does the
same, or an emergency page that loads an image from a protected section.
The test then confirms that `make check` catches it, and that the passing
variants still pass. The template's own continuous integration runs these
cases on every change, and `scripts/init.sh` removes them from each new
site.
