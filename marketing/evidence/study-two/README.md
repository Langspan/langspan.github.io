# Can a recorded landing be traced through a squash promotion?

This retrospective pilot follows 50 landing records from a private coordinator through December 2, 2026 at 21:28:42 UTC. The public comparison set is the 38 previously identified main-branch promotion PRs and 53 published tags in the study window. It covers a single repository. It measures the traceability of a recorded landing through this workflow; it does not measure task completion, the correctness of a change, or any benefit of coordination.

## Results

| Question | Result |
| --- | ---: |
| Did one promotion explicitly list the original landing commit? | 44/50 |
| Did that promotion’s main-branch merge reach a published release tag? | 44/44 |
| Did every touched path have the landing's resulting contents and mode at both the promotion merge and its first containing release tip? | 40/44 |
| Did every touched path also start from the landing’s original contents and mode in that promotion’s main-parent diff? | 25/44 |
| Did a unique prior passing check match the landing tree and ordered inputs? | 49/50 overall; 43/44 declared; 39/40 with preserved after-images |
| Did multiple promotions tie at the strongest applicable evidence tier? | 0/50 |
| Did any evidence tier identify a promotion for the other six? | 0/6 |

The 44 declarations span 20 promotion PRs. All 342 publicly listed commit prefixes in the 38 promotions resolve uniquely against the supplying repository. Content-based comparisons independently found matching full change sets and stable patch IDs for 44 landings. Those comparisons added no landing outside the explicitly listed 44. The promotion's published list can include a change even when later edits in the same batch alter one or more of its paths. Zero original landing commits appear as ancestors of a release tag, consistent with this workflow's squashing of trunk history onto main.

One of the six unmatched landings arrived after the last observed promotion. Five had at least one later promotion before cutoff. Among those five, four had identical after-images somewhere in a later promotion; two had identical after-images at a later promotion’s first containing release tip. These content coincidences lack a supported identity link. A missing link neither proves that work was abandoned nor establishes that a release omitted it.

The [aggregate](landing-trace-v1.json) includes overlapping evidence counts, mutually exclusive highest-tier classifications, the number of matches per public PR and the unmatched diagnostics. The [frozen public metadata](public-promotions-v1.json) omits free text and retains the publicly listed prefixes, head and merge commit, merged time and batch size.

## Follow-up on the same frozen cohort

The [eleven exception records](exception-methods.md) distinguish a missing promotion identity from changed inputs, later edits and a landing recorded too late for a subsequent promotion. The [activity, timing and CI reconstruction](trace-timing.md) tracks the local checked tree, promotion merge, first-containing source tag and CI verdict available at publication. The [turn ledger](landing-turns.md) identifies the session holding the integration turn where possible and measures queue waits. It cannot assign authorship of the inputs.

The [cost and acceptance protocol](cost-and-acceptance.md) specifies what a future study needs to count accepted work units per engineering hour and per AI dollar. The retrospective cohort starts at landing and has no denominator for all attempted work.

## Reconstruction rules

1. Reuse the [offline repository scope](../local-coordination-methods.md) and coordinator cutoff. Count landing records. A unique earlier check must share workspace, check ID, passed result, complete Git tree and ordered input list to count as exact.
2. Retrieve each promotion PR's public metadata, validate the main base and frozen merge SHA, and parse its change list. Two bodies warn that the preceding promotion head could not be placed. Their explicit lists are evidence of what they declared. The bodies were retrieved retrospectively and may have been edited. GitHub's PR commit lists can include inherited history and reach its 250-commit REST response limit. They do not define batch membership here.
3. For each landing consider only promotions that merged at or after its recording. Treat GitHub's integer-second timestamp as the whole second. Rank candidates by the first applicable tier below. Multiple promotion candidates at the strongest tier remain ambiguous. Never choose the nearest PR by time.
4. Follow each unique match's main merge to the first containing release from the frozen [tag ancestry ledger](../dogfood-2026-12-02-ancestry-v1.json). Verify the merge's ancestry against the tag commit with Git. Separately compare all locally changed paths at both the merge tree and the tag-tip tree. A file's after-image includes its mode and blob identity; deletion requires absence. A match does not establish the absence of semantic regressions elsewhere in the tree.

| Rank | Evidence for a promotion association |
| --- | --- |
| 1 | The promotion lists the original landing commit by an unambiguous Git object prefix. |
| 2 | A listed single-parent change has exactly the same full set of path transitions as the landing. Each transition includes the path, before/after modes and before/after blob IDs. |
| 3 | Every original landing transition occurs in the promotion’s main-parent-to-merge delta. The promotion may also change other paths. |
| 4 | A listed single-parent change and a single-parent landing share a stable Git patch ID. This can survive replay and ignores whitespace. It is weaker than exact blob transitions. |
| 5 | The public list explicitly includes every recorded input commit in a nonempty landing batch. This associates the input batch; it does not establish exact output content. |

The comparison uses first-parent diffs for landing and promotion changes, including two multi-parent landings. Empty landing changes cannot produce a content match. Rename detection is disabled, so a rename consists of a deletion and an addition. Independent edits can converge on the same content, and patches can overlap or cancel. A tag containing the squash commit establishes ancestry; matching after-images establish unchanged bytes only on the touched paths at that revision. Neither verifies binary artifact contents or provides a delivery-yield denominator.

## What to record in a prospective study

Give a study work unit a random identifier at intake and record its acceptance oracle before work begins. Keep the private mapping to the actual task separately. Record split, combined, superseded and abandoned work explicitly so each intake unit receives one terminal outcome. Track repair attempts and elapsed human time separately from automated retries.

At a verified landing, retain the run/check ID, command-oracle version, ordered input commits, tested tree, resulting integration commit and tree, and linked work-unit IDs. When cherry-picking or rebasing, record each original-to-new commit edge and the resulting tree. When conflicts change a patch, retain the new verification result alongside that edge.

For a promotion, freeze the selected landed inputs in a versioned manifest before the squash. Record the tested head/tree, main parent, actual squash commit/tree, and manifest digest after merge. A release record can then name its tag commit and those promotion manifests; if binaries are the outcome, also retain artifact digests and build provenance. A many-to-many manifest can represent combined and split work directly. Store private checkout/session details separately and publish only aggregate outcomes or explicitly public commit references.

For a subsequent pilot, freeze the observation window, evidence tiers and task-level acceptance rule before collection. Check for missing edges, many-to-many mappings, reverts and amendments; keep ambiguous, absent and unverified outcomes visible. The retrospective 39 fully connected content-and-check cases are a feasibility result, not a target or an estimate of accepted task yield.

## Reproduce

From the website repository, use the frozen metadata for an offline replay.

```sh
python3 -B marketing/evidence/study-two/trace-landings.py \
  --database "$OFFLINE_DATABASE" --repo "$CORE_REPO" > "$REGENERATED_JSON"
cmp "$REGENERATED_JSON" marketing/evidence/study-two/landing-trace-v1.json
python3 -B marketing/evidence/study-two/test-trace-landings.py
```

The script reads the frozen SQLite snapshot and the local Git object database. An operator relocating the Git clone can supply the study checkout’s original mapping with `--registered-root`. Reproduction requires the study’s local Git objects as well as the public release history. The public metadata collector can be rerun separately with `python3 -B marketing/evidence/study-two/promotion-metadata.py` and authenticated GitHub CLI access. The fixture constructs a cherry-pick, an intervening release edit and competing matches using a temporary Git repository.
