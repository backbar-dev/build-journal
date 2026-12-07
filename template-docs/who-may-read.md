---
title: Who may read each section
summary: The four kinds of access a section can have, the shapes a site can take, and how the author decides with the assistant.
weight: 1
lastmod: 2026-12-05
---

## One file decides

Every folder directly under a site's `content/` folder is a section, and
`site.yaml` lists each one with its access and one sentence naming its
readers and the reason for its access. The home page follows the site's
own access, and every page inside a section follows the section. A page
cannot have access of its own: to give a page other readers, the author
moves it into a section with that access. The template refuses access set
anywhere else, such as in a page's front matter or in `hugo.toml`.

The server enforces `site.yaml` only once the server owner has pasted in
the routes that the template prints, as
[Putting a site on the server](putting-a-site-on-the-server.md) describes.
Until then, a section that the author has just made protected is still
served as it was before.

## The four kinds of access

The [sign-in gateway](../gateway/_index.md) gives each site a User role. It
gives that role to people, and it can also give it to the organisation's
network, so that a computer on that network opens the site without anyone
signing in.

| Access | Who may read the section | Label beside the section |
|---|---|---|
| public | Anyone, and search engines list its pages | Open to everyone |
| protected | The site's User role, which includes the organisation's network when it holds the role | Staff sign in |
| signed_in | A person who has signed in with the site's User role; the organisation's network does not open it, and neither does a card | Staff sign in on every computer |
| emergency | The site's User role, and anyone holding an Emergency access card for the site | Staff, or an access card |

A protected section opens without sign-in on any device connected to the
organisation's network. If the guest network reaches the site from the same
address as the organisation's own computers, that includes visitors' phones
on the guest Wi-Fi. For that reason the template treats signed_in as the
safe choice: rosters, phone numbers,
escalation steps and anything about named colleagues belong in a signed_in
section, and the assistant chooses signed_in whenever the author is unsure.

An emergency section is for break-glass cards. A card carries a QR code
that opens the site's emergency sections for someone without an account,
such as relief staff at night. The card opens those sections and nothing else on
the site, and no card ever opens a signed_in section. `site.yaml` names the
card pages, each with the label the gateway shows, and every emergency
section needs at least one. Whoever holds a card can read everything it
opens, so a card that is lost or photographed works for the finder until
the server owner withdraws it. The gateway's page on
[break-glass cards](../gateway/break-glass-cards.md) explains how cards work
and the risk the department has accepted with them.

## The shapes a site can take

The site as a whole is either public or protected. The whole site can be
neither emergency nor signed_in, and a protected site cannot hold public
sections.

| Shape | What readers find |
|---|---|
| Protected in full | Every page needs the User role, and search covers every page. |
| Protected with emergency sections | Every page apart from the emergency sections needs the User role. Emergency pages list no page inside a protected section, and search needs the User role, so it finds nothing for a person using a card. |
| Public in full | Anyone can read every page. |
| Public with sections that need sign-in | The build keeps those sections out of the search index, the sitemap and the feeds, the section menu on a public page lists only their landing pages, and search covers the public pages only. |

Either shape can also hold signed_in sections. On a protected site, the
build keeps them out of the search index, the sitemap and the feeds,
because the organisation's network can fetch those files.

A section's name and landing page are shown to every reader, because the
landing page is the door to what lies behind it. An author therefore names
a section that needs sign-in in a way that gives nothing away, such as
"Staff resources".

## Deciding with the assistant

The template is meant to be built with an AI assistant, and its rules for
the assistant live in `AGENTS.md`. Before the assistant creates a section,
it asks the author who will read it, whether it describes how the
department works internally, whether it names staff or gives contact
details that the organisation has not published, whether anything in it could
identify a patient, and whether it would matter if the section appeared in
a search engine. The assistant asks these questions one at a time and does
not answer them itself from the content. It then writes the decision into
`site.yaml` with the reason.

The assistant asks about emergency access only when the author raises
break-glass cards. It then asks who will open the section with a card,
where the cards will be kept, and whether anything in the section should be
kept from a card holder. The section becomes emergency only when the author
confirms that nothing in it needs to be kept from them.

A decisions checklist, at `docs/DECISIONS.md` in the template, sets out the
seven decisions that shape a site in plain terms and recommends an answer
for each. The assistant walks the author through it before writing the
first page. It marks two decisions as hard to undo: whether the
organisation's network may open staff sections without sign-in, and keeping
patient information out of the site. The checklist is in an open pull request and is not yet part
of the template.

## Patient information

A site built from this template holds no patient information. If an author
asks for a case description, a photograph of a patient or anything else
that could identify one, the assistant stops and sets
`patient_information: true` in `site.yaml`. The template's checks then
refuse to build the site until the server owner has decided how it can go
ahead, because such a site needs the safeguards in the server's compliance
pack: Australian hosting, two-factor sign-in and encryption at rest.
