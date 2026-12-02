# Dogfooding evidence, November 25–December 2, 2026

The public report is [Building LangSpan with LangSpan](../../case-study.html). The machine-readable, **time-bounded** record is [dogfood-2026-12-02.json](dogfood-2026-12-02.json). The script is [collect-delivery-evidence.py](../scripts/collect-delivery-evidence.py).

## Claim ledger

| Type | Evidence | Allowed interpretation |
| --- | --- | --- |
| Observed | 53 public releases between Nov 25 and Dec 2 (UTC) | Active release pipeline, not 53 independent customer capabilities |
| Observed | 338 and 104 PRs merged into main in the two four-day windows | Workflow changed; volume is not a comparable measure of productivity |
| Observed | Merge → next release: 172.3 minutes vs. 79.7 minutes (median), 535.5 vs. 234.8 (nearest-rank p90) | Shorter interval across a changing pipeline; not a LangSpan treatment effect |
| Observed with prior analysis | Rust checks on main: 44/294 vs. 25/104 failed completed push runs | CI instability did not improve monotonically; failures are not production incidents |
| Reported, **not independently reconciled here** | 38 promotion batches and 342 changes in promotion messages | Message counts, not verified distinct features |
| Product evidence | Held writes, before-write notices, exact-tree landing checks | Technical behavior, not delivery ROI |
| Counterexample | Plain shared checkout and LangSpan checkout both 5/5 on the 10-agent interface-change task; LangSpan used 1.79× tokens/accepted task | LangSpan is not a universal performance win |
| Hypothesis | Verified delivery yield and lower integration rework | Requires cohort experiment and external adoption data |

## Exact interval calculation

1. Query GitHub for PRs merged to **main** in each UTC calendar window. Freeze records at the snapshot cutoff, **2026-12-02T21:28:42Z**.
2. Query public, non-draft releases with publication timestamps no later than the cutoff.
3. For each PR, take the **first release whose GitHub release record was created strictly after the PR merge**; measure **from PR merged_at to that release's published_at**.
4. Exclude unmatched PRs. One in the later cohort, release PR [#1059](https://github.com/Langspan/LangSpan.dev/pull/1059), has no later release created before cutoff. Its PR merge was one second after the v0.39.0 release object was created, even though publication followed the merge.
5. Report the median over matched PRs and the 90th percentile using the **nearest-rank** convention. This yields 172.3 → 79.7 minutes, 535.5 → 234.8 minutes, and a relative median reduction of about 53.7% (rounded to 54%).

**Limit of the proxy:** matching the next release by time does *not* prove a PR was in that release's Git ancestry or binary artifacts. Release Please automation, changing batch sizes, CI and review behavior all changed. This is **not** DORA change lead time (commit to running in production), a user-facing feature count, or a causal experiment.

## Reproduce and extend

Requires Python 3.10+ and GitHub API access. No third-party Python packages:

```sh
python3 marketing/scripts/collect-delivery-evidence.py --check marketing/evidence/dogfood-2026-12-02.json
```

Set `GITHUB_TOKEN` when needed for API rate limits. The script only reads public GitHub metadata and prints an independently recomputed timing summary. It checks the pinned study's historical counts and quantiles without silently changing them. If GitHub metadata changes, inspect and explain the discrepancy rather than rewriting the report unnoticed.

CI counts are recorded from the prior completed-run analysis. Failed *push*-triggered Rust-check run counts were rechecked independently against the Actions API. The Python tool does **not** claim to recalculate the completed-run denominator; adding that audit is a separate step because Actions includes multiple workflow types, schedules, cancellations and reruns.

The live project may have continued releasing **after** this cutoff. The report must retain the original frozen window even if the product now has more releases.

## Confounders and counterevidence

- [PR #950](https://github.com/Langspan/LangSpan.dev/pull/950) changed release PR auto-merge on November 30. That can shorten merge-to-publication time independently of agent coordination.
- Trunk-to-main batching changed both the unit of review and the number of PRs.
- CI gates, retry policy, test coverage, review, release automation, and number of active agents changed.
- [The ten-agent local benchmark](https://github.com/Langspan/LangSpan.dev/blob/main/docs/evidence/k1-shared-checkout-n10/README.md) showed **no combined-build success advantage** for LangSpan over the plain shared checkout, with a higher token cost.

## What to instrument next

Assign a durable ID to each work unit. Store **attempted**, **accepted**, **rejected**, **repaired**, **merged**, **released**, and (only with a production deployment integration) **deployed** transitions. Deduplicate attempts for a single work unit; keep retries and human repair as separate counters. Join accepted commits to an actual release's Git ancestry rather than to the next timestamp. Preserve task size, agent count, model, repository, gate, and human-review exposure.

Research metric (not a shipped feature): **verified delivery yield** = distinct pre-registered work units that satisfy their acceptance oracle and reach a verified release / distinct pre-registered work units started. Report coverage, exclusions, rework, cost and latency beside it. Do not reward splitting work into tiny units or ignore failures.

Run matched tasks with fixed automation in plain checkouts, worktrees and LangSpan; preregister task families and oracles. Then run an opt-in field study across 3–5 teams without collecting their source code. An external reviewer should be able to reproduce the analysis.

## Sources

- [GitHub releases](https://github.com/Langspan/LangSpan.dev/releases) and [PR history](https://github.com/Langspan/LangSpan.dev/pulls?q=is%3Apr+is%3Amerged+base%3Amain)
- [PR #1058: 26 reported changes](https://github.com/Langspan/LangSpan.dev/pull/1058), [PR #1059](https://github.com/Langspan/LangSpan.dev/pull/1059), [v0.39.0](https://github.com/Langspan/LangSpan.dev/releases/tag/v0.39.0)
- [Release auto-merge PR #950](https://github.com/Langspan/LangSpan.dev/pull/950) and [Rust checks](https://github.com/Langspan/LangSpan.dev/actions/workflows/check.yml)
- [2025 DORA report](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report), [DORA metrics](https://dora.dev/guides/dora-metrics/), and [SPACE paper](https://doi.org/10.1145/3454122.3454124)

No claim here is an independently established time saving, production improvement, sales outcome or customer ROI.

## Competitive and enterprise context

The [market research note](../competitive-positioning.md) compares published claims cautiously with the closest documented competitor, Cork, and spells out the difference between a hypothetical capacity model and observed LangSpan value. The field study and cost experiments already have [issue #934](https://github.com/Langspan/LangSpan.dev/issues/934) and [issue #935](https://github.com/Langspan/LangSpan.dev/issues/935).
