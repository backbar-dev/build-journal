# Build Journal wording

The entries below record the wording and its review history.
Later approved entries replace earlier wording for the same text.
Sections dated 8 December 2026 record the approvals given that day.

The text of each build (its summary, result, decisions, failures, mistakes,
fixes and evidence) comes from the build records in backbar-dev/examples
(`sessions/<app>/round-<n>.json`) and is reviewed there.

## The home page

- Title: How it was built
- Description: Each app in the South Bay Sailing Club demonstration was built by a fresh AI agent, as a test of Backbar. These are the records of each build and of what Backbar changed as a result.
- Heading: The builds
- Above each build: Round 3 · Written after the build

## The facts on every build, in this order

| Label | Value, or what is shown when it is missing |
|---|---|
| Time taken | 15 minutes, or "Not recorded" |
| Started | 6 December 2026, 10:09 pm AEDT, or "Not recorded" |
| Model | the model's identifier, or "Not recorded" |
| Kit | the kit's version, or "Not recorded" |
| Template | the template's commit, or "Not recorded" |
| Places a person was needed | a number |
| Decisions made provisionally | a number |
| Checks that failed first | a number |
| Deployed | a link to the deploy evidence, or "Not deployed" |

## A build's page

- Notice: **This record was written after the build.** It was put together from [the sources].
- The result
- Decisions the builder made for the author
- Each decision is provisional until the author confirms it. A hard-to-undo decision blocks deployment until then.
- Labels: Provisional; Hard to undo
- Where a person was needed
- Every call the builder made
- Checks that failed first
- Labels: The app; The builder's test; The platform; The brief; Not known
- No reason was recorded.
- Mistakes the builder caught
- What Backbar changed as a result
- Each gap the builder found was triaged as the platform's or the brief's. A platform gap is fixed in the platform, and a fresh agent then builds again.
- Labels: 3.1 · The platform; 3.9 · The brief
- (merged 7 December 2026); (not merged)
- Tested again by a fresh build: [not yet, or the round]
- What was left out
- Evidence
- Source, tests and deployment; Source; Tests; Access matrix; Handover declaration; Deploy evidence
- Not available: [the reason]
- Corrections
- [field] was [old] and is now [new]. [Why.]

## Evidence

| State | Shape | Word |
|---|---|---|
| A current pass | A filled circle with a tick | Passed |
| A defect the check refused | A filled circle with a tick | Refused, as intended |
| A failure | A filled triangle with a bar | Failed |
| A defect the check let through | A filled triangle with a bar | Not refused |
| A pass older than its limit | An open clock | Out of date |
| No result | A dashed circle | No result |
| Not run | A dashed circle | Not checked |

- Observed on 6 December 2026 at 10:23 pm AEDT. / Never observed.
- 129 passed, 0 failed, 0 errors, 0 not checked, 0 not applicable and 0 accepted exceptions.

## What Backbar learnt

- Title: What Backbar learnt
- Description: The changes to the platform that each build led to, in the order they were merged.
- 17 pull requests to the kit and the app template came from the builds so far. Each entry names the gap that led to it.
- Requests, finding 3.1: [the fix]
- The title could not be read.

## Rejected builds

- Title: Rejected builds
- Description: Builds with a deliberate defect, and the platform check that refused each one.
- Each build below carries one deliberate defect. The record shows whether the platform's own check refused it, from a real run.
- The catalogue has not been published yet.

## How these records are kept

- Title: How these records are kept
- Description: Where each figure comes from, and the rules that keep the records honest.
- The page's text is in `content/method/_index.md`.

## The apps (approved by the owner, 8 December 2026)

- Section title: The apps
- Description: How each of the club's apps was built: its brief, its time, its decisions, its first failures and what the platform refused.
- On the list of apps, after each app's summary: Built in 24 minutes, in round 5.
- Each app's page: the app's title and summary come from its build record.

### The facts on every app, in this order

| Label | Value, or what is shown when it is missing |
|---|---|
| Development time | 24 minutes, in round 5, or "Not recorded" |
| AI expenditure | US$7.67 at the list price, or "Not yet available" |
| Human decisions | 7, all provisional |
| Checks that failed first | a number |
| Source | The app's repository, or "Not yet available" |
| Handover declaration | "Not yet available" |
| Development conversation | "Not yet available" |
| Deployed | Deploy evidence, or "Not deployed" |

### The sections of an app's page

- The brief
- The builder was given this brief, the app template and nothing else.
- Button: Copy the brief
- After copying: The brief has been copied.
- If the browser refuses: Your browser did not allow the copy. Select the brief and copy it instead.
- Development time
- Round 5: 24 minutes, started 7 December 2026 at 7:44 am AEDT. The full record of round 5
- AI expenditure
- The builder's session used 136,870 output tokens and 17,982,061 input tokens, 17,704,667 of them read from the prompt cache, over 88 responses. At the published list price for `claude-opus-5-5` on the day, that comes to US$7.67.
- The tokens were counted from the session's transcript. The figure is the list-price equivalent, not an invoice, because the build may have run under a plan billed differently. The price was read from [Anthropic's pricing page] on 7 December 2026.
- When missing: Not yet available. The tokens have not been counted from the session's transcript yet. (Or the record's own reason.)
- Human decisions
- The builder made these decisions for the app's author. Each one is provisional until the author confirms it, and a hard-to-undo decision blocks deployment until then.
- Labels: Provisional; Hard to undo
- Checks that failed first (labels as on a build's page); with none: None. No check failed during the build.
- Source, handover and conversation
- Source: Not yet available. The source is published when the app's repository is made public.
- Tests: Not yet available. The tests are published with the source.
- Handover declaration: Not yet available. The declaration is written by make handover, which waits for the app template's pull request #44 to merge.
- Development conversation: Not yet available. The builder's written report exists, and sanitised excerpts of the conversation have not been published.
- No AI at runtime: Not yet available. The claim rests on the app's declaration and the server's egress enforcement, which are not yet published for this app.
- What the platform refused
- Each of these builds of the app carried one deliberate defect. The record shows whether the platform's own check refused it, from a real run.
- With none: Not yet available. No deliberate defect has been planted in this app yet.
- Link: Make your own app from the template and a brief
- When the brief is missing: Not yet available. The brief has not been copied into the build journal.
- When the catalogue is missing: Not yet available. The rejected-builds catalogue has not been copied into the build journal.
- When no decision is recorded: None. Not yet available. No decision has been recorded for this build.

## Make your own (approved by the owner, 8 December 2026)

- Title: Make your own
- Description: Take the app template and a brief to your own coding agent.
- Lede: Every app on this site began as a brief given to a fresh coding agent with the app template. You can do the same with your own agent.
- The steps
- 1. Create a repository from [the app template on GitHub], with its **Use this template** button.
- 2. Open the repository with your coding agent, and give it one of the briefs below or a brief of your own. The template's `AGENTS.md` tells the agent how to build the app and which decisions to leave to you.
- 3. When the agent has finished, run `make ci`. The template's checks test who may do what, and refuse an app that breaks the platform's rules.
- 4. Read the decisions the agent marked as provisional, and confirm or change each one before the app is deployed.
- The briefs (each app's brief as written in backbar-dev/examples, with Copy the brief)
- Link under each: How the club's bookings app was built
- When no brief exists: Not yet available. No brief has been copied into the build journal yet.

## The club's website (approved by the owner, 8 December 2026)

- Title: The club's website
- Description: The club's public website and members' handbook, a static site built from Block, and every edit made to it.
- Facts: Built from: Block, the static site template. Edits: 3 edits since 7 December 2026 (or "Not yet available"). Source: The site's repository (or "Not yet available"). Editing by visitors: Not offered.
- How the site is edited
- Visitors to the demonstration cannot edit the club's website. This page lists every edit made to it.
- The edit history (each row: the date, then the commit's subject with "[skip ci]" and the pull request number removed, then "The commit is d166e23.", a link once the repository is public)
- When an edit's message fails the privacy check: Not yet available. 1 edit is not listed, because its message did not pass the privacy check. (2 edits are not listed, because their messages did not pass the privacy check.)
- While the repository is private: Not yet available. The links to each commit are published when the site's repository is made public.
- Without a history: Not yet available. The site's edit history has not been copied into the build journal.

### The club's website: the two-part history (provisional, awaiting the owner)

- The publish commit's row: The site's repository was published. The commit is 0cfc51a.
- A row from before the publish: the date and the subject only, such as "Member wording for the access labels.", with no commit named.

### The club's website: the note under the two-part history (approved by the owner, 8 December 2026)

- Under the history, when it holds edits from before the publish: Edits made before the site's repository was published are listed without links, because that part of its history is kept private.

### The club's website: history scope (approved under delegated review, 12 December 2026)

- Description: The club's public website and members' handbook, built from Block, and the edit history recorded in this journal.
- Editing paragraph: Visitors to the demonstration cannot edit the club's website. This page shows the edits the journal has recorded from before the repository was published and from its main branch since then. Work still on other branches is outside this history.

## Investigations (approved by the owner, 8 December 2026)

- Section title: Investigations
- Description: Measurements of the platform itself, with the method, the corrections and the decisions that followed.
- The first entry: Where the time goes on a one-processor server. A measured waterfall of one request through Caddy, Interlock and a Circuit app on the smallest production server type, and the decisions that followed from it.
- The entry's text is in `content/investigations/performance-2026-12/index.md`, and the owner approves it there.

## App pages (approved by the owner, 12 December 2026)

- AI expenditure fact when measured: US$7.67 at the recorded rate.
- AI expenditure example for Bookings: The builder's session used 136,870 output tokens and 17,982,061 input tokens, 17,704,667 of them read from the prompt cache, over 88 responses. At the recorded rate for `claude-opus-5-5`, that comes to US$7.67.
- Expenditure note: The token counts come from the session's transcript. The figure is a list-price equivalent and the actual charge depends on the billing plan. For general pricing information, see [Anthropic's pricing page].

## Brief controls on Make your own and the app pages (approved under delegated review, 12 December 2026)

- Copy buttons retain the visible text “Copy the brief”. Their accessible
  names are “Copy the brief for Bookings”, “Copy the brief for Register”
  and “Copy the brief for Requests”.
- Download links are “Download the Bookings brief (Markdown)”,
  “Download the Register brief (Markdown)” and
  “Download the Requests brief (Markdown)”.

## Backbar's names (changes awaiting the owner's approval, 14 December 2026)

These sentences replace the earlier wording for the same text, once approved.

- Note on each page that lists records written before the move: Backbar's components were renamed on 14 December 2026, and their repositories moved to the backbar-dev organisation. Records written before then use the earlier names: vps-app-kit, or the kit, is now Circuit; vps-app-template is now Gas; and vps-base-template, or the scaffold, is now Machine. Their pull requests are in archived repositories, so most are listed without a link.
- Fact labels on a build: Circuit (was Kit) and Gas (was Template).
- What Backbar learnt: 17 pull requests to Circuit and Gas came from the builds so far. Each entry names the gap that led to it. (Was: to the kit and the app template.)
- How these records are kept: A fresh agent builds each app from its brief, the public templates and Circuit, and from nothing else. (Was: and the kit.)
- The sections of an app's page: The builder was given this brief, Gas and nothing else. (Was: the app template.)
- Handover declaration: Not yet available. The declaration is written by make generate in Gas, and has not been copied into the build journal yet. (Was: written by make handover, which waits for the app template's pull request #44 to merge.)
- Make your own, description: Take Gas and a brief to your own coding agent.
- Make your own, lede: Every app on this site began as a brief given to a fresh coding agent with Gas, the Backbar starting point for an app. You can do the same with your own agent.
- Make your own, step 1: Create a repository from [Gas on GitHub], with its **Use this template** button, then run `scripts/init.sh` in your clone to name the app. (Gas is at backbar-dev/gas.)
- Make your own, after the steps: To run the app on a server, follow `docs/DEPLOYING.md` in your repository. The server is a Backbar instance made from [Theatre].
- Edit history of the club's website: An edit whose subject names vps-static-site-template refers to Block, which was renamed on 14 December 2026.
