# How it was built

Read the [Backbar engineering handbook](https://github.com/backbar-dev/engineering) for the shared workflow. With [Induction](https://github.com/backbar-dev/cli) installed, run `backbar guide site` and `backbar guide engineering`.

This site is built from
[vps-static-site-template](https://github.com/uppertoe/vps-static-site-template)
and served by the department's server. `site.yaml` records its address and
who may read each part of it.

## Local tools

With mise installed, run these commands in the checkout.

```sh
mise install
mise run setup
mise exec -- make check
```

Setup installs PyYAML in the local virtual environment and checks the
tool versions. Run `mise exec -- make doctor` to repeat the checks offline.
If you manage the tools yourself, run `make doctor` to compare your
versions with the project pins. The report goes to `doctor.json`.

## Editing

- **In the browser:** open `/admin` on the site and sign in. Changes are
  saved to this repository in your name, and the site is rebuilt within a
  minute or two.
- **With an assistant:** open this repository with your assistant, which
  follows `AGENTS.md`. Run `make check` before every commit.

`docs/CONTENT.md` explains how pages, sections and images work, and
`docs/COPY.md` describes the site's writing style.

## The build journal and the preview

The pages under Builds, What Backbar learnt and Rejected builds are drawn
from the build records in backbar-dev/examples. To refresh them, check out
that repository beside this one and run `make journal`, which copies the
records in, refuses any record its validators refuse, and reads each pull
request's title and merge date with `gh`. It also writes one page per app under `content/apps/` (the
brief, the time, the AI expenditure, the decisions, the first failures and
the rejected builds, with every missing item shown as not yet available) and
`data/briefs.json` for "Make your own". With a checkout of
backbar-dev/southbay-site-history beside this one (`SITE=`, default
`../southbay-site-history`; a checkout of any other repository is refused), it also writes `data/site_history.json`, the club's
website's edit history for `/apps/website/`: the edits before the site's
repository was published, from that private checkout, with dates and
subjects only; and the edits from the publish on, read from the public
backbar-dev/southbay-site with links. Authors are never read. Commit the files it writes under
`data/`, `content/builds/` and `content/apps/`, because the server builds
from this repository alone.

To preview the site, run `make serve`, or `make serve HUGO=/path/to/hugo`
when the Hugo on the path is not the version in `.hugo-version` (0.168.0).
The site is then at http://localhost:1313/. The site's address is
https://journal.backbar.run/. The wording register in `STRINGS.md` records
approvals and any changes awaiting review.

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
