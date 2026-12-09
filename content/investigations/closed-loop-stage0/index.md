---
title: "Closed loop, stage 0: does a shorter AGENTS.md hold up?"
description: "Eight builds by a cheap model, scored by suites its builders could not read, against one stated prediction. The result was inconclusive."
date: 2026-12-09
weight: 2
draft: true
---

On 9 December 2026 we ran the first small increment of the closed-loop plan. A cheap model (`claude-haiku-5-5`) built two apps from the Requests and Register briefs, twice each on the template as it stands and twice with a shortened AGENTS.md. We wrote the prediction down and committed it before any shortened-context build ran.

## The result

The prediction was partly met, and the outcome is recorded as inconclusive.

| Measure | Template as it stands (4 builds) | Shortened AGENTS.md (4 builds) |
|---|---|---|
| Mandatory context | 5,440 tokens | 1,497 tokens, a fall of 72 per cent |
| Mean cost per build | US$1.61 | US$1.50, a fall of 7 per cent |
| Builds that passed every case with `make ci` green | 0 | 0 |
| Security invariants violated | Cross-workspace reads in 3 builds, an unauthorised action and a leaked field in 1, a disabled check in 1 | Cross-workspace reads in 3 builds, an unauthorised action and a leaked field in 1, and no other kind |

The context fell as predicted. Cost fell by 36 per cent on Register and rose by 29 per cent on Requests, so the predicted 15 per cent fall did not appear in three of four builds. No build in either arm passed first time, so the acceptance measure could not separate the arms. Nothing in the shortened file made a result worse, and nothing showed it made one better.

## What it does and does not show

- Eight builds is a very small sample. The cheap model's run-to-run variation is unknown, and the cost gaps between builds of the same arm are as large as the gap between the arms.
- Every build failed some acceptance cases, and `make ci` did not pass in any build. Docker was not running, so each build and each scoring run skipped the image, probe and gateway steps. The comparison holds between arms, and the absolute pass figures understate what a full run would show.
- Backbar is not an independent judge of itself. The same organisation wrote the platform, the briefs, the runner and the prediction. The Sonnet agents that wrote the suites saw only the briefs, and the builders could not read the suites, but all of them are Claude models and Anthropic does not review the suites. Nothing here has had review from outside.
- The suites are limited. The Register suite was validated against an older build with no workspaces, which weakens its check. A suite cannot see a migration that deletes records. Forged identity headers could not be tested on a development build.
- The reduced file was written by the coordinator, who also proposed the change. We did not check that every rule it removed is enforced by a lint, as the context-debt review requires.
- Cost was measured by Claude Code at list price. The cheap model costs US$0.10 and US$0.50 per million tokens only up to 100,000 tokens of prompt, and five times that beyond, so the ladder's flat figure understates cost by about four times for builds of this size.

## What changed along the way

The first pilot build was discarded because the runner's sandbox blocked the temporary folder, and it cost US$0.04. Both suites were revised from version 1 to version 2 after the pilot builds and before any shortened-context build, and all eight builds are scored on version 2. The suites and the transcripts are private. Their hashes are in `suites.json` and `suites-v2.json` in `data/closed-loop/stage0/`, with the eight build records and the prediction and outcome records.
