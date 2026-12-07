# Wording for the owner's approval

The site is not published until the owner approves this wording. The text of
each build (its summary, result, decisions, failures, mistakes, fixes and
evidence) comes from the build records in backbar-dev/examples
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
