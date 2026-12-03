# Measuring accepted software per unit of cost

The unit is a requested change with a predeclared, independently evaluated acceptance test. A landing can combine requests, and one request can require several landings. Counting landings as accepted requests would favor teams that split work into smaller commits. Record the intended unit, eligibility rules, baseline revision and acceptance criteria before assigning agents. Retain withdrawals, timeouts and failures in the intake cohort.

## What the retrospective evidence can price

The [coordinator inventory](../dogfood-2026-12-02-local-v1.json) covers all event types in the frozen recording window. It contains zero `usage_recorded` events. The CI attempt ledger contains public job times and outcomes. It lacks billed runner charges, resource utilization and human work intervals. Session registration, a tool invocation and a passing integration check each have a different unit. None provides a defensible dollar cost or an independent verdict on the whole user request. The retrospective ratio of accepted requests to total cost is therefore unmeasured.

## Minimum prospective records

| Record | Fields needed for the study | Measurement it enables |
| --- | --- | --- |
| Intake and acceptance | Random work ID, task family and size assessed before allocation, arm, baseline, acceptance test digest and version, independent verdict, reason and timestamp | All assigned requests form the denominator. An accepted request contributes once. |
| Work and repair | Work ID(s), pseudonymous actor and run IDs, attempt ID, revision read, original and replayed commit, split/combined/superseded edges, reason for repair | Recover rewritten commits and retain abandoned attempts. Separate retries on the same tree from edits that repair a defect. |
| Coordination intervention | Opportunity ID, eligibility, assignment to receive the intervention, delivery, decision time and observed next action | Distinguish assignment, receipt, and a change in approach. Record eligible untreated opportunities as well. |
| Integration and release | Attempt ID, queue ticket, enqueue/start/finish times, oracle identity, tested tree, ordered inputs, result, promotion manifest, release tag and artifact digest | Follow a request through gates, rewrites and batches. Recheck acceptance on the actual release revision or artifact. |
| AI and CI cost | Provider request ID, model and dated price schedule, uncached input/output and cache usage by billing category, credits/discounts or actual invoice, run/attempt/job ID and billed runner units | Deduplicate retries by billed request. Reconcile usage and shared infrastructure charges against invoices. |
| Engineering cost | Pseudonymous person, work IDs, active review/repair/coordination intervals, role-specific cost rate, optional shared-overhead category | Estimate engineering person-hours and cost without counting autonomous waiting as active human effort. |

Use UTC timestamps for cross-system ordering with recorded precision and clock uncertainty. Retain monotonic elapsed time within each process. Record export completeness per host, provider and billing interval. Mark unavailable fields as missing. A zero requires evidence of coverage. Keep raw identifiers and task content in the restricted workspace; publish grouped counts and sensitivity analyses.

## Counting and comparison

1. For a fixed follow-up horizon, count distinct intake units that pass their original acceptance oracle on a verified release. Report assigned, accepted, rejected, withdrawn, abandoned and still pending, plus the number whose outcome cannot be observed. Preserve a changed requirement as a versioned decision.
2. Sum engineering person-hours by taking the union of overlapping intervals for each person, then adding across people. Wall-clock team time is the interval between assignment and outcome. Concurrent model executions and runner jobs each contribute their own billed usage. Report elapsed team time and cumulative billed resources separately.
3. Report accepted units per engineering person-hour, per AI dollar, and per combined engineering, AI and CI dollar. Include the costs of failed and abandoned attempts in the same arm and time horizon. Report the reciprocal cost per accepted unit when defined. If an arm has no acceptances or incomplete cost coverage, publish the component totals and limits. For shared batches, compute arm totals first; show sensitivity to any rule assigning shared costs to individual tasks.
4. Randomize comparable teams or task batches to coordination conditions. Fix model, budget, CI, release policy and acceptance tests across arms. Block on baseline complexity and dependency structure. Keep simultaneously interacting agents in the same assignment unit to limit cross-arm effects. Blind the acceptance evaluator where practical.
5. Pre-register the primary outcome, analysis unit, exclusions and stopping rule. Estimate uncertainty at the randomized team or batch level. Size the experiment from pilot variability. Report false-positive holds, human relay, repairs, release cadence and missingness. An observational link from a notice to a later successful release alone cannot quantify work saved.
