# Timing from a recorded source check to publication

The [landing pilot](README.md) found 50 local landing records. Forty-four
had a unique declared landing-commit match in 20 promotion PRs, which
first appeared in 18 published release tags. Of the 44, 43 had an exact
prior passed check. For 39, the landed files’ after-images also matched at
the promotion merge and first containing tag. The [timing
aggregate](trace-timing-v1.json) keeps inputs, landings, promotions,
release tips and CI attempts as separate units.

## Elapsed time

| Interval | Unit | Count | Median | Nearest-rank p90 |
| --- | --- | ---: | ---: | ---: |
| First recorded observation of an input head to passing check record | Input occurrence with earlier observation | 30 | 27.0 min | 78.1 min |
| Reported duration of the passing check | Exact checked landing | 49 | 11.4 min | 22.3 min |
| Passing check record to landing record | Exact checked landing | 49 | 2.62 s | 3.88 s |
| Landing record to promotion merge | Linked landing | 44 | 55.3 min | 160.2 min |
| Landing record to first containing release publication | Linked landing | 44 | 106.7 min | 234.4 min |
| Passing check record to first containing release publication | Linked, exact checked landing | 43 | 106.1 min | 200.8 min |
| Promotion merge to CI run creation | Distinct promotion | 20 | 4 s | 5 s |
| Promotion merge to first containing release publication | Distinct promotion | 20 | 30.4 min | 140.2 min |

The local intervals use the ledger’s wall-clock recording time and the
check’s separately reported duration. Cross-system intervals use GitHub’s
UTC merge and publication timestamps. The script excludes backfilled
migration timestamps from local elapsed-time and activity measurements.
It allows up to 999 ms when comparing second-resolution merge timestamps
with millisecond-resolution landings, retains the sign of every interval,
and counts negative values. The time of the first observed Git head is
the first *retained observation*, not the start of work. Distinct
denominators and batching prevent adding these medians into a project
timeline. Six landings lack a declared promotion match; their downstream
elapsed times are unknown.

## What had passed when a release was published?

Each of the 20 promotion merge commits matched one public main-branch
`Rust checks` push run by exact commit identity. All 20 final updates came
before publication. Seventeen succeeded and three failed. Weighting by
the 44 linked landings gives 41 exposures to a successful run and three
to a failed run. Among the 39 with an exact prior pass and matching
after-images at both tips, the split was 36 and three. Several landings
share the same public CI observation.

We separately matched the exact tip of each of the 18 first-containing
release tags. Each tip matched one run. At publication nine had succeeded,
two had failed, six were unfinished, and one had cancelled. All six
unfinished attempts later succeeded. The cancelled run’s second attempt
started after publication and succeeded. Job records place at least one
completion after publication for all seven delayed successes. Thus a
reported green result on the promotion commit, a green result on the
release-tip commit, and a built artifact satisfying a task’s acceptance
test are three different observations. The study measured the first two.
See the [CI timestamp and cutoff method](../ci-attempt-methods.md).

For the 39 landings that met the pilot’s strongest content-and-check rule,
the two CI results intersect as follows. Each status is evaluated at
publication. Each column counts distinct units within that row.

| Promotion CI | Release-tip CI | Landings | Promotions | Tags |
| --- | --- | ---: | ---: | ---: |
| Success | Success | 16 | 9 | 9 |
| Success | Unfinished | 18 | 7 | 6 |
| Success | Cancelled | 2 | 1 | 1 |
| Failure | Failure | 3 | 3 | 2 |

The 16 in the first row combine a prior local pass, retained file
after-images and both public CI successes at publication. Task-level
acceptance was unmeasured in every row.

## Input and activity coverage

The 50 landings list 100 ordered input occurrences representing 70 distinct
Git commits. We looked for a prior exact input head before each landing’s
matched check record, or before the landing when an exact check was
unavailable. Thirty input occurrences across 29 landings had such a branch
observation. No occurrence matched a prior observed checkout ending at
that head with a session ID. None matched a full 40-character input ID in
an earlier retained intent summary. Short hashes and inferred authorship
are outside that last test.

For each prior matching branch observation, we looked back five minutes
in the same registered workspace and coordinator generation. An earlier
intent was present for 19 input occurrences and an earlier logged operation
for four. The union of the session-bearing observations covered 35 distinct
session IDs. Those counts are contextual. An operation may concern
unrelated files, multiple sessions can share the workspace, and a commit
can appear repeatedly. Session-name prefixes are self-reported labels.
These observations cannot assign authorship, generation time or task
ownership to the individual source changes.

## Refusal to admitted retry

Of 105 scoped refusal settlement records, 77 identified a retry that was
admitted. Each joined to one distinct prior refusal on workspace, session,
generation, refusal kind, paths and refusal timestamp. All 77 pairs had
usable wall-clock times. The elapsed interval from the refusal record to
the admitted-retry settlement record had median 6.534 seconds and p90
29.629 seconds. The independent within-generation event-clock differences
had median 6.494 seconds and p90 29.627 seconds. Neither calculation
produced a negative interval. The other settlement types and refusals
without an observed settlement do not enter this distribution. These
intervals include whatever the session did between the two events and
cannot measure delay caused by coordination.

## Repeated checks and resource use

The 198 recorded checks include 17 with empty input lists. The other 181
records formed 161 distinct groups defined by workspace, check name,
recorded command text, ordered input commits and tree. The check records do not carry a full argument-vector digest, so equality here is limited to the stored fields. Seven groups repeated. The 20
records after the first in those groups reported 1,452.082 seconds of
combined check duration. That is elapsed check time counted per record;
overlap, deliberate retries and useful confirmation can all contribute.

Among 107 failures with nonempty inputs, one had a later pass with the
same group identity. Among the 49 exact-passed landings, none had an
earlier failed check with the same workspace, check name, command and
ordered inputs. Eighteen shared at least one input with an earlier failure
on the same workspace, check name and command. Sharing a base commit
could suffice, so these 18 do not establish repairs or avoided work.
A revised input list or different workspace can also conceal genuine
follow-up work. The data lack task-intake time, human minutes, attributable
tokens, billing and an independent acceptance test on the published
artifact. The [cost and acceptance protocol](cost-and-acceptance.md)
specifies those additional observations.

## Reproduction

Use the frozen offline database and the original registered checkout
mapping described in the [landing pilot](README.md). The companion
[script](trace-timing.py) reads that database, the Git object store and
the frozen public promotion, ancestry, release and CI ledgers. It checks
the linked landing counts against the existing pilot and emits only
aggregates. From the website checkout run the script with `--database`
and `--repo`; add `--registered-root` if the checkout moved. Compare its
standard output with `trace-timing-v1.json`. No network request is needed.
