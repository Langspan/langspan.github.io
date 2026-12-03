# Where eleven retrospective landing traces break

The [landing pilot](README.md) found 39 complete source-and-check chains among 50 recorded landings. This follow-up examines the other eleven through the same cutoff. The six U cases have no eligible promotion association under any pilot tier. Each P case has one declared association and lacks one part of the full chain. The labels are ordinals within each group, in ledger sequence. They carry no work-unit, person or session identity.

## Six unmatched cases

Every U case passed a check on the exact tree and ordered input list. No earlier promotion satisfies a pilot association tier for these landings either. The cases differ in what can be established about the recorded contents.

| Case | At the preceding promotion or release | At eligible promotions and releases |
| --- | --- | --- |
| U1 | The preceding release lacked all three modified paths. The frozen set contains no preceding promotion. | The first eligible merge and its first containing release match one of the three resulting files. No later promotion or release matches the full set. |
| U2 | All eight modified files differed from the landing at the preceding promotion and release. | All eight match at the first eligible promotion and its first release. Three eligible promotions match all eight. Four later release tips do. The last release matches one of eight. |
| U3 | The preceding promotion and release both have the one file’s exact pre-edit contents. | All 20 eligible promotion merges and all 19 later release tips have its exact resulting contents. Content alone cannot select a promotion or distinguish independently applied edits. |
| U4 | All 33 resulting paths already match at the preceding release, including 18 additions relative to the landing’s own first parent. The preceding promotion matches 12. | The first eligible promotion matches all 33. Its first containing release matches 18 and has other blobs at 15. No later release tip matches all 33. |
| U5 | At the preceding release, 20 of 21 resulting paths already match. The preceding promotion matches none. | The first eligible promotion matches all 21. Its first containing release matches six and has other blobs at 15. No later release tip matches all 21. |
| U6 | Neither touched path exists at the preceding promotion or release. | The landing was recorded after the final observed promotion. No promotion was eligible to link by cutoff. |

The original U1, U3, U4 and U5 commits are ancestors of 18, 20, 18 and 17 eligible PR source heads, respectively. U2 is absent from all 20 eligible head histories despite the eight-path matches. U4 and U5 are both two-parent landings. In each, just one of two distinct inputs appears in an eligible promotion’s declaration. First-parent changes for such a landing can include synchronization with another history. Neither case's full tree equals its other parent's tree. These observations narrow the missing link without attributing intent.

### Two ordinary main PRs

Among 404 ordinary merged main PRs in the public cohort, U2 and U3 each match exactly one merge whose first-parent diff contains every one of the landing's before-and-after path transitions. Both ordinary PRs merged after their respective landing records and before the first eligible promotion. Both merges also changed other paths. Both merges are ancestors of a published release by cutoff, and their first containing release tips retain all eight U2 after-images and the single U3 after-image. None of the other nine exceptions has an ordinary PR merge containing its full set of transitions.

A [separate head cross-check](ordinary-head-crosscheck-v1.json) distinguishes identity from the matching content. U3’s landing commit equals the ordinary PR head but differs from its squash commit. U2’s landing equals neither head nor squash and is not an ancestor of that head. All eight U2 after-images match at the head, but its full tree differs. Thus U3 has a direct ordinary-PR source identity; U2 has a unique exact-transition match with a different source history. These alternative routes leave the pilot's original 44/50 declared **promotion** associations unchanged.

## Five partial chains

| Case | First missing link | Evidence at the declared promotion and its first containing release |
| --- | --- | --- |
| P1 | The matched check passed on the same tree, but only one commit is common to its two inputs and the landing’s two inputs. Reordering cannot explain this. | Both touched files match exactly at the promotion source head, squash merge and first containing release. |
| P2 | Two of six resulting paths already have different blobs at the promotion source head. | Four match at the merge and its first containing release. On both divergent paths, a clean three-way replay of the landing edit onto the main-parent contents reproduces the exact promoted bytes. |
| P3 | Two of seven resulting paths already have different blobs at the promotion source head. | Five match at the merge and its first containing release. On both divergent paths, a clean three-way replay of the landing edit onto the main-parent contents reproduces the exact promoted bytes. |
| P4 | One of twelve resulting paths has a different blob at the promotion source head. | One publicly listed descendant directly changes its landing blob to the exact blob at the promotion merge. Eleven paths match at both the merge and its first containing release. |
| P5 | One of five resulting paths has a different blob at the promotion source head. | One publicly listed descendant directly changes its landing blob to the exact blob at the promotion merge. Four paths match at both the merge and its first containing release. |

In P2 and P3, the four replayed blobs show how a landing edit can survive even though its whole-file bytes differ. No listed descendant of either landing changed the divergent paths. In P4 and P5, simple replay onto the main parent produces different bytes from the promoted blob. The listed descendants establish later edits to those paths on the same history. Their motivation and effect on acceptance remain unknown. No touched path changed from the promotion source head to the main merge in any of the five cases. From the merge to the first containing release, two already-divergent paths changed again in P2 and two in P3. None became or ceased to be an exact landing after-image. P1, P4 and P5 had no touched-path change in that interval.

### Confidence and remaining uncertainty

The source-head, merge and release comparisons are direct Git object observations. For P1 the two input sets are known; the records do not explain why they differ. For P2 and P3 content replay is positive, but the actual integration procedure was not recorded. For P4 and P5 the subsequent path transition is directly recorded; the reason for the edit is unknown. U3 has direct ordinary-PR head identity. U2 has exact path transitions through an ordinary PR without that identity. U1, U4 and U5 retain incomplete promotion provenance despite source ancestry or content matches. U6 is right-censored at the last observed promotion. None of these classifications establishes semantic acceptance or an abandoned task.

## Evidence rules

The [machine-readable cases](exceptions-v1.json) retain counts and fixed categories only. The script reuses the frozen private SQLite copy, repository binding, public declarations and tag ledger. It applies the original time eligibility and five matching tiers to all 50 landing records before selecting exceptions. A separate pass checks earlier promotions for association evidence. All joins stop at the original cutoff.

A path’s before and after states include its mode and complete Git object identity. Missing paths and deletions are represented explicitly. Each comparison counts exact resulting state, exact prior state, changed blob, mode-only difference, and missing or differently restored paths as applicable. Absence after a deletion qualifies as a state match even when that path was also absent at an earlier revision. The previous promotion and previous release are chosen separately, so they can represent different source states. A later release count uses distinct published releases; several promotion PRs can map to the same first containing release.

For a partial case, the source head is the public PR head. The main parent is the squash commit’s first parent. A verified subsequent edit requires a listed commit descending from the landing, with a first-parent path transition from the landing's resulting state directly to the merge state. This test cannot rule out changes in unlisted history. Where regular text differs, the script also replays the landing edit onto the main-parent blob with Git’s three-way file merge. A clean result equal to the promoted blob establishes byte-level compatibility with that replay; it cannot prove which editing procedure produced it.

For unmatched cases the audit tests declared input overlap and original-commit ancestry of promotion source heads. It also searches the frozen ordinary main PR merges outside the 38 promotions for all exact before-to-after transitions of the landing. Overlap on one input, content coincidence, and inclusion in accumulated trunk history remain weaker than an explicit promotion association. The audit cannot determine who made an edit, task correctness, or whether a task was abandoned.

## Reproduce

```sh
python3 -B marketing/evidence/study-two/exception-forensics.py \
  --database "$OFFLINE_DATABASE" --repo "$CORE_REPO" > "$REGENERATED_JSON"
cmp "$REGENERATED_JSON" marketing/evidence/study-two/exceptions-v1.json
python3 -B marketing/evidence/study-two/test-exception-forensics.py
```

The optional PR-head cross-check is an offline replay of a later public observation. On December 3, 2026 UTC a collector read the public head OID of **all 442 merged study PRs**, verifying each public merge SHA and merge time against the original ledgers. The [public-only head snapshot](public-pr-heads-v1.json) follows the public ancestry ledger's order and includes its checksum. It contains no mapping from a local case to a PR. The underlying merged-PR heads were retrieved later; they were not observed prospectively at the study cutoff. The public-only collector can be refreshed separately with GitHub CLI access.

```sh
python3 -B marketing/evidence/study-two/exception-forensics.py --verify-ordinary-heads \
  --database "$OFFLINE_DATABASE" --repo "$CORE_REPO" > "$HEAD_CROSSCHECK_JSON"
cmp "$HEAD_CROSSCHECK_JSON" marketing/evidence/study-two/ordinary-head-crosscheck-v1.json
python3 -B marketing/evidence/study-two/public-pr-heads.py > "$FRESH_PUBLIC_HEADS_JSON"
```

The offline snapshot and local Git objects are required. The per-case output contains no raw paths, local commit hashes, commands from the coordinator, commit messages, personal timestamps or actor IDs.
