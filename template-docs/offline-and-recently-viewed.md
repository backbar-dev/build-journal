---
title: Offline saving and recently viewed
summary: What a phone or computer keeps of a site, for which readers, for how long, and when it is cleared.
weight: 5
lastmod: 2026-12-05
---

Staff often need a page where the signal is poor, such as in a lift, a
basement or a building with weak Wi-Fi. A site made from the template
can therefore keep a copy of each page that a device has opened, so that the
page still opens without a connection. A small script in the browser, called
a service worker, does the saving. It handles requests to the site itself
only, and never touches `/admin`.

## The settings

Four settings in `site.yaml` govern what a device keeps. The assistant asks
the author about each setting in turn and records the answer.

| Setting | Default | What it decides |
|---|---|---|
| `offline` | on | Whether devices keep a copy of the pages they open |
| `offline` on a section | on | Whether that section's pages are kept, so a section that changes daily can be left out |
| `offline_days` | 30 | How long a saved page that needs sign-in is still shown after the reader's sign-in has lapsed, up to 90 days |
| `recently_viewed` | on | Whether the home page and the phone menu list the pages a signed-in person opened recently on that device |

When an author turns offline saving off for the whole site, the next page
each device opens removes the service worker and every saved copy.

## Which readers keep a copy

Public pages are saved for every reader. A page that needs sign-in is saved
only when the gateway says which kind of reader it admitted, and only for
two of them.

| Reader | Pages that need sign-in saved | Recently viewed |
|---|---|---|
| A person who signed in | Yes | Recorded |
| The organisation's network | Yes | Not recorded, and the list is cleared |
| An Emergency access card | Never | Not recorded, and the list is cleared |
| No reader named by the gateway | Never | Not recorded |

When the organisation's network or a card opens a page that needs sign-in, the
site also discards the saved copies of every such page on that
device, because someone other than the signed-in person is now using it.

## When a saved copy is shown

A device shows its saved copy when it has no connection. It also shows the
saved copy of a page that needs sign-in when the gateway asks the reader to
sign in again, until `offline_days` have passed since the copy was saved.
Each saved page says the date it was saved, and while the device is offline
the section menu marks each page as saved or as needing a connection. A
page that was never saved shows a short page saying that it needs a
connection.

## When copies are cleared

Saved copies of pages that need sign-in, and the recently viewed list, are
cleared in four ways.

- When a person signs out, the gateway leaves a sign-out mark, and the next
  page the device opens clears both.
- When the organisation's network or a card opens a page on the device, the
  site clears both.
- When a saved copy is older than `offline_days`, the device discards it
  instead of showing it.
- When the site turns offline saving off, the device removes every copy.

The recently viewed list is kept only on the device, holds the last eight
pages, and is never sent to the server.

## The risk the author accepts

A staff page saved on a personal phone stays readable on that phone for up
to `offline_days` after the person's sign-in lapses, unless the person signs
out. If someone loses an unlocked phone in that time, whoever finds it can
read the staff pages saved on it. The decisions checklist puts this to the
author in those words. An author who cannot accept it turns off saving for
the sections concerned, or shortens `offline_days`.

These features depend on the gateway sending the reader header and the
sign-out mark, as [Putting a site on the server](putting-a-site-on-the-server.md)
describes. Without the reader header, no page that needs sign-in is saved
and the recently viewed list stays empty, while public pages are still
saved.
