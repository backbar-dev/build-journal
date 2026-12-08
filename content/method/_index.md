---
title: "How these records are kept"
description: "Where each figure comes from, and the rules that keep the records honest."
weight: 5
---

A fresh agent builds each app from its brief, the public templates and the kit, and from nothing else. The builder records the build as it goes with the build journal, which stamps every entry with the time and records the result of every check it runs. Builds before the journal existed were written up afterwards from the builder's report, the session transcript, the app's commits and the pull requests, and each such record says so.

## Where a figure comes from

The time a build took runs from the first to the last entry of the session transcript. Where a figure in a report disagrees with a transcript, a commit or a CI run, the record uses the primary evidence and lists the old figure under Corrections.

## The rules every record follows

- A check that did not run is shown as not checked, with the reason, and never as a count of zero.
- A result older than its limit is shown as out of date, and never as a pass.
- A failure stays on the record. A later result is added beside it and does not replace it.
- A deliberate defect is shown as refused, as intended, only when the platform's check refused it. A defect the platform let through is shown as not refused.
- Every result names its source, when it was observed, what it covered, the release it saw and the method, with a link to the proof or the reason the proof is not yet public.

The full transcripts stay private. The briefs and the source become public when the demonstration launches.
