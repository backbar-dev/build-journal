---
title: "The premise cycle"
description: "A repeated test of commissioning, building, running and handing over a small app."
draft: true
---

Cycle 1 is being prepared. No measured cycle result is available yet.

Each cycle starts with a small organisation's request and a fresh commissioning agent. A fresh builder receives the business brief and published instructions. An independent reviewer checks the resulting app against acceptance and access checks frozen before the build. A fresh incoming volunteer later takes over using only the vault share and repository.

The first request is room bookings for three rooms, with an external status page. Members can book a room, see availability and cancel their own bookings. The committee can cancel any booking in its club. Two bookings for the same room must never overlap.

## The scoreboard

| Cycle | App | Progress | Owner work | Unattended operation | Actual cost | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Room bookings and status page | Preparation | Not yet fully recorded | Not started | Not yet available | No result yet |

The [draft cycle record](cycle-1.json) follows the [draft scoreboard schema](scoreboard.schema.json). It also records engineering questions, model tiers, automatic recoveries, alerts, handover questions, throughput, latency, memory and complexity changes. Unknown values remain unknown. A result of zero is used only when evidence establishes zero.

## The observation period

The approved arrangement uses a fresh temporary 1 GB server for commissioning and the existing demo for at least three actual weeks of observation. Frequent development releases are part of the test. The journal distinguishes automatic deployments from releases or recoveries that needed a person.

Disruptive reliability drills use a separate temporary server with the same pinned release. Their results are identified separately; they do not establish that the demo recovered from those faults. The load report names the host's measured capacity and workload. Results from different environments are never combined into a single claim.

## Work and cost

Every owner action counts, including approvals. Recorded minutes come from observation or the owner; message timestamps are not used to invent them. Engineering questions are listed separately from questions about the organisation's needs.

Cycle 1 has a US$6 execution cap covering agents and incremental hosting, including preparation, review and retries. Actual charges, estimates and unavailable amounts are shown separately. A paid step starts only when its bounded cost fits the remaining allowance.

## Publication

Failed attempts remain in the journal. A running app joins the demo only after its frozen access checks and required containment checks pass. An app that does not pass is published as source and a write-up. Credentials and private personal information are excluded; any resulting evidence limitation is stated.

This page is a draft. The owner has approved the decision wording. Frozen executable checks, the published intake command, verified demo-first release rings, gateway evidence and cost controls are still being assembled.
