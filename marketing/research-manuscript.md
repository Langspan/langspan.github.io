# From parallel agent coding to release-ready software: an eight-day observational study

**Research manuscript, working draft — not submitted or peer reviewed.**  
**Data cutoff:** December 2, 2026 at 21:28:42 UTC.  
**Project:** [Langspan/LangSpan.dev](https://github.com/Langspan/LangSpan.dev), an open-source project using its own coordination tooling.  
**Conflict of interest:** The study is conducted by the developer of the tool. Treat the analysis as self-observation, not independent product validation.

## Abstract

AI coding agents can generate and finish individual changes without producing an integrated, releasable result. We examine the public GitHub delivery record of LangSpan, a coordination and pre-landing verification tool developed while its maintainers used AI coding agents and LangSpan itself. In an eight-day observational window (November 25–December 2, 2026 UTC), the project published 53 GitHub releases. Across two four-day cohorts, 338 and 104 pull requests were merged into `main`, while 17 and 36 releases were published. The median elapsed time from a pull request's merge to publication of the first release selected by a later tagged commit timestamp decreased from 172.3 to 79.7 minutes (53.7%). Nearest-rank p90 decreased from 535.5 to 234.8 minutes. However, the main-branch Rust-check failure fraction among completed push runs increased from 44/294 to 25/103 by cutoff. We excluded 28 earlier cancellations and one later run still in progress. Changes to promotion batching, CI, and release PR auto-merge make attribution to LangSpan impossible from these observations. The 442 PR events, 53 releases, 38 promotion commits and calculation source are frozen for audit. We propose measuring verified delivery yield, integration rework, human intervention and cost in controlled tasks and external field studies before advancing causal or ROI claims.

## Research questions

- **RQ1 — Delivery flow:** How did the frequency of public releases and the time from main-branch PR merge to publication of the release matched by tagged commit timestamp vary as the system evolved?
- **RQ2 — Reliability:** Did failures in main-branch CI decrease over the same period? How many CI runs were excluded as cancelled?
- **RQ3 — Attribution:** Do the available events distinguish effects of LangSpan coordination from automation, test, batching and agent-workflow changes?
- **RQ4 — Next evidence:** Which outcomes would establish an economically meaningful improvement in **accepted, releasable software**, rather than agent or commit activity?

RQ3 cannot be answered causally from the retrospective record. RQ4 is a prospective research design, not a measured result.

## Setting and data

The study covers the public repository and its GitHub API metadata. Work on `trunk` was integrated into `main` through promotion pull requests; GitHub Releases publication serves as the terminal observed delivery event. LangSpan does **not** independently deploy production software. We do not have a complete record of attempted agent tasks, each active agent's session duration, model/token spend, human interventions, or the ancestry of every generated release artifact.

The [frozen event ledger](evidence/dogfood-2026-12-02-events.json) includes:

| Unit | Retained fields | Count |
| --- | --- | ---: |
| Merged PR to `main` | PR number, opening/merge times, cohort, assigned subsequent release and elapsed time | 442 |
| GitHub release | Tag, tagged commit timestamp, publication time and release ID | 53 |
| Promotion commit | SHA, commit time, subject and claimed change count | 38 |
| Daily Rust-check count | Success, failure and cancellation totals, with day-specific API extraction procedure | 8 UTC days |

The 38 promotion subjects report a total of 342 changes. This is a sum of **commit-message claims**, not 342 independently verified features or accepted customer outcomes. The released event ledger intentionally excludes author profiles and private agent-session records.

### Measurement definitions

The **merge-to-next-release proxy** assigns each PR to the published GitHub release with the earliest tagged commit timestamp (`created_at`) strictly after the PR's `merged_at`. We subtract the PR merge timestamp from that release's `published_at` timestamp. A timestamp assignment does not establish that the PR's commits are ancestors of the release artifact. One later PR (#1059) is unmatched by this rule at cutoff and excluded from latency summaries. Medians use the conventional midpoint for even sample sizes; p90 uses nearest rank, `ceil(0.9 * n)`.

CI counts use a separate per-day, fully paginated GitHub Actions REST query with `branch=main`, `event=push`, `created=YYYY-MM-DD`, and workflow name **Rust checks**. We count successes and failures among completed runs and exclude cancellations. Daily aggregation avoids the GitHub endpoint's broad-query pagination limit. The [attempt audit](evidence/ci-attempt-methods.md) distinguishes eventual results for eligible runs from results observable at cutoff.

The audit command uses frozen data and needs no API access:

```sh
node marketing/scripts/audit-dogfood-evidence.mjs
```

The live historical reconstruction uses the separately documented Python collector:

```sh
python3 marketing/scripts/collect-delivery-evidence.py --check marketing/evidence/dogfood-2026-12-02.json
```

## Observations

| Outcome | Nov 25–28 | Nov 29–Dec 2 |
| --- | ---: | ---: |
| Merged PRs to `main` | 338 | 104 |
| PRs assigned a release by tagged commit timestamp | 338 | 103 |
| Published GitHub releases | 17 | 36 |
| Median merge-to-next-release interval (min) | 172.3 | 79.7 |
| Nearest-rank p90 interval (min) | 535.5 | 234.8 |
| Completed main Rust-check push runs by cutoff | 294 | 103 |
| Failed completed Rust-check push runs | 44 (15.0%) | 25 (24.3%) |
| Cancelled main Rust-check push runs, excluded | 28 | 0 |

The median ratio is `79.7 / 172.3 = 0.4626`, a descriptive 53.7% reduction, **not** a treatment effect. The number of release opportunities also rose from 17 to 36. More frequent releases, independent of code coordination, can reduce waits to the next published release. Multiple PRs map to the same release; the per-PR intervals therefore are correlated, and a PR-level standard error would exaggerate statistical precision if independence were assumed. With only eight calendar days and multiple workflow interventions, we do not report a significance test or causal confidence interval.

### Release ancestry and cadence sensitivity

We retrieved GitHub’s merge commit for each of the 442 PRs and walked the history of all 53 release tags in order of publication. Every merge reached a published tag by cutoff, including release PR #1059. Compared with the timestamp proxy, 25 early and 36 later PRs changed release assignment, counting #1059’s first match. This verifies inclusion in tagged source. Binary contents would require separate artifact provenance. The [ancestry ledger](evidence/dogfood-2026-12-02-ancestry-v1.json) records merge commits, tag commits and both assignments.

| Median minutes to publication | Nov 25–28 | Nov 29–Dec 2 cutoff |
| --- | ---: | ---: |
| Original next-release proxy | 172.3 | 79.7 |
| First published tag containing the merge | 159.3 | 30.4 |
| Hypothetical merges at one-minute intervals, original proxy | 224.8 | 112.0 |

For the last row we placed one hypothetical merge at each whole UTC minute from each window’s start to its end and applied the original rule to the actual release schedule. All 5,760 early minutes and 5,594 later minutes matched. The final 15 later minutes had no eligible release by cutoff. Under uniform merge timing the schedule alone roughly halves the median wait. The timing of actual merges around promotions and releases also matters. These comparisons cannot isolate a coordination effect.

### Coverage of the local event history

A separate audit used a copy of the active coordinator’s event database. An archived checkpoint documents a migration that assigned older events a common recording time on November 28. In the audited copy, 270,253 rows share that timestamp. The earliest recorded timestamp therefore cannot establish when observation began. Dating earlier work requires corroboration from Git or another independently timed source. The [store migration](https://github.com/Langspan/LangSpan.dev/blob/f6e794c3022e1c31ff858b95f05dcc28cbad48b9/src/store.rs) shows how one upgrade time was applied to existing rows. The [local audit method and aggregate results](evidence/local-coordination-methods.md) give the eligibility rules for joins to Git.

### Joining coordination events to verified work

After excluding the shared migration timestamp and restricting the audit to the study repository, 50 landing records each matched one earlier passing check in the same workspace on the same Git tree. In 49 cases the ordered input commits also matched. All 50 landing commits existed locally. None was an ancestor of a published tag by cutoff. For nine of the 49 fully matched landings, an identical full source tree occurred in the history of a published tag. None of the 50 landing trees equaled a tag-tip tree. A whole-tree comparison can miss individual changes that survive alongside later edits. Tracing those changes requires a link across promotion.

Of 105 settlements linked to an earlier refused write, 77 recorded an admitted retry, 27 recorded that the session moved on, and one recorded that it stopped. The other 57 of 162 refused writes lack a unique settlement link, so their outcomes remain unknown. Of 112 failed checks, 107 listed input commits. Only one had a later passing check in the same workspace with the same command and ordered inputs. The tree was unchanged on that rerun. Measuring repairs or abandoned work requires an identifier that follows the attempted task across changed inputs and promotion. These counts establish observable transitions and the limits of the join.

### Retrospective follow-up on the 50 local landings

Looking up each recorded commit in promotion declarations connected 44 landings to 20 promotion merges and 18 first-containing release tags. Checking Git contents independently showed that 40 retained the resulting contents and modes of every touched path at both the promotion merge and the tag. Thirty-nine also had a prior passing local check on the same tree and ordered inputs. The original zero direct commit-ancestry matches remain part of the result. A promotion can squash the changes and give them a new commit identity. [Promotion methods and evidence](evidence/study-two/README.md).

The eleven exceptions have different explanations. In one declared landing the checked tree matched and both resulting files survived, but the checked and landed input lists shared only one of two commits. Four others had already diverged at the promotion source head. In two of those four, a listed descendant directly changed the divergent file to its promoted contents. Among the six lacking a promotion declaration, one landing’s entire 33-path result already existed in the preceding release, and another was recorded after the last observed promotion. [Case-by-case audit](evidence/study-two/exception-methods.md).

The status of CI depends on the revision and when it was observed. Of those 39 landings, 16 had a successful main-branch Rust run for both the promotion merge and the exact tag commit by publication. Eighteen had a successful promotion run while tag CI was still running, two had a successful promotion run and a cancelled tag attempt, and three had failed runs on both revisions. Several landings share one CI run. Counting release revisions directly gives nine successes, two failures, six unfinished runs and one cancellation across 18 tag tips at publication. These are source and CI observations. Establishing whether the requested software worked in a released artifact requires a recorded task and a separate acceptance test. [Timing and CI reconstruction](evidence/study-two/trace-timing.md).

For the 44 linked landings, the median interval from landing to promotion merge was 55.3 minutes. At the level of the 20 distinct promotions, the median from merge to publication was 30.4 minutes. The medians have different denominators and cannot be added to estimate team time. Neither interval measures engineering labor or the contribution of coordination. A [separate review of the frozen snapshot](evidence/study-two/follow-up-review.md) reproduced the main counts and timing distributions.

Across the 198 checks, 181 had nonempty input lists. Seven groups repeated the same recorded workspace, check name, command text, ordered inputs and source tree. The 20 observations beyond the first in those groups accounted for 24.2 cumulative check-minutes. These minutes can overlap in wall time. The same recorded command can also be retried deliberately. The records give neither a waste estimate nor an engineering labor cost. The [prospective measurement protocol](evidence/study-two/cost-and-acceptance.md) ties independently accepted requests to human work intervals and billed AI and CI usage.

### A traceable release

On December 2, promotion [#1058](https://github.com/Langspan/LangSpan.dev/pull/1058) opened at 20:44:59 UTC, merged at 21:03:38, release PR [#1059](https://github.com/Langspan/LangSpan.dev/pull/1059) merged at 21:13:03, and [v0.39.0](https://github.com/Langspan/LangSpan.dev/releases/tag/v0.39.0) was published at 21:28:42. This is about 44 minutes from promotion opening to publication, not elapsed time from original agent assignment.

### Counterevidence

A separate controlled, local 10-agent task found that both a plain shared checkout and a LangSpan shared checkout passed 5/5 combined builds. In that task LangSpan used 1.79 times as many tokens per accepted task. The [trial record](https://github.com/Langspan/LangSpan.dev/blob/main/docs/evidence/k1-shared-checkout-n10/README.md) has narrower scope than the repository delivery history. Neither measure establishes production cost savings.

## Threats to validity

- **History and confounding:** Release PR auto-merge changed in [#950](https://github.com/Langspan/LangSpan.dev/pull/950) on November 30; promotion batching, CI gates, test coverage, review procedures and agent operating practices changed throughout.
- **Selection and censoring:** The study begins near the project's first published release, excludes a late unmatched PR, and observes only merged PRs—not all started or abandoned work.
- **Construct validity:** Releases are publications, not deployments; merge-to-next-release is not DORA change lead time or release ancestry; PRs, promotions, and change counts do not measure accepted capabilities.
- **Dependence:** Many PRs share the same subsequent release and CI gate. The two cohorts contain nonexchangeable mixes of individual PRs, batch promotions and release automation.
- **Data durability:** Public GitHub event timestamps and statuses are retrievable, but run attempts can change after reruns. The ancestry extension freezes the merge and tag commits. The CI supplement preserves the retrieved run and attempt records and documents their coverage.
- **Observer bias and generalizability:** LangSpan's maintainer produced the tool and the study. Eight days in one repository cannot establish effects for other companies, teams or repositories.

## Prospective study design

Before future trials, register tasks, acceptance oracles, failure definitions and primary outcomes. Compare identical task families in a plain shared checkout, isolated worktrees and LangSpan, while fixing models, agent counts, permission settings, starting tree, CI, release automation and available compute. Randomize or counterbalance task order, include failed and timed-out attempts, and retain each unit's attempt/retry lineage.

Primary proposed metric: **verified delivery yield** — distinct started work units that satisfy their pre-registered acceptance oracle and are present in a verified release, divided by all started work units. Secondary measures: integration p50/p90, human repair/review minutes, repeated work, CI cost, token cost per accepted change, regressions and work unnecessarily blocked. Independently inspect released Git ancestry and blind-grade functional outcomes where practical.

A subsequent opt-in field study across 3–5 external teams should use repository-safe metadata and avoid copying private source code. Report workflow changes and team selection effects explicitly. The existing [field-study issue #934](https://github.com/Langspan/LangSpan.dev/issues/934) and [cost-comparison issue #935](https://github.com/Langspan/LangSpan.dev/issues/935) track the follow-up.

## Research context

- [DORA metrics](https://dora.dev/guides/dora-metrics/) distinguish throughput and instability, and measure change lead time to production rather than to a GitHub release.
- [2025 DORA research](https://dora.dev/research/2025/dora-report/) discusses how AI magnifies underlying engineering-system conditions.
- [SPACE developer productivity framework](https://doi.org/10.1145/3454122.3454124) cautions against inferring productivity from a single activity counter.

The above context motivates the research questions. None is external validation that LangSpan caused an improvement.

## Path to an arXiv preprint

The correct venue name is **[arXiv](https://arxiv.org/)**. Its [submission guidelines](https://info.arxiv.org/help/submit/index.html) expect topical, original, refereeable scholarly work; first-time category submissions can require [endorsement](https://info.arxiv.org/help/endorsement.html). A self-promotional case study alone is not an appropriate substitute for research. This working document is **not yet arXiv-ready**.

Before considering a preprint, join accepted changes to published tag ancestry, conduct pre-registered matched comparisons, perform an independent reproduction of the data and analysis, add relevant software-engineering literature, and document authorship and conflicts of interest. A potential subject area is software engineering (cs.SE), subject to arXiv's requirements and editorial judgment. Submission requires the author's own review and action; nothing has been submitted.

For immediate public feedback, link the [marketing field notes](../case-study.html) after they are published. Preserve the negative evidence and limitations rather than advertising a causal “54% speedup.”
