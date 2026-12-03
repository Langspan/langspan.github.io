# Public CI runs through December 2, 2026

The [run and attempt ledger](dogfood-2026-12-02-ci-attempts-v1.json) follows the
first delivery study’s two merge cohorts. Each CI observation is a GitHub
Actions workflow run created by a push to `main`. The observation window ends
at 2026-12-02 21:28:42 UTC. A workflow run can contain several attempts, and
an attempt can contain several jobs.

## Collection and verification

The collector lists workflow ID `430516482` (`Rust checks`,
`.github/workflows/check.yml`) separately for each of the eight UTC creation
dates. It paginates the public API, checks the total returned for each date,
and drops runs created after the study cutoff. Each retained row includes the
run ID, head SHA, run number, creation time and latest attempt number returned
at collection. Each numbered attempt retains its conclusion, start and
update timestamps and paginated job records. The latest attempt comes from
the workflow-run listing. Earlier attempts are fetched by number. A missing
attempt or job list is represented by null. An empty returned list means the
API reported zero jobs for that attempt.

Use `python3 marketing/scripts/collect-ci-attempts.py --check marketing/evidence/dogfood-2026-12-02-ci-attempts-v1.json`
to recompute the frozen counts and timing distributions offline. To collect
again, run the same script with `--output NEW-FILE.json` and an authenticated
GitHub CLI. A new collection can differ after reruns or deletions. The ledger
excludes log contents, artifacts and runner identities. See the
[workflow run endpoints](https://docs.github.com/en/rest/actions/workflow-runs)
and [job endpoints](https://docs.github.com/en/rest/actions/workflow-jobs).

## Cutoff reconciliation

| Runs created in the window | Nov 25–28 | Nov 29–Dec 2 cutoff |
| --- | ---: | ---: |
| Retained runs | 322 | 104 |
| Runs with a second attempt | 3 | 1 |
| Failures / successes plus failures, using eventual conclusions | 44/294 (15.0%) | 25/104 (24.0%) |
| Failures / successes plus failures, completed by cutoff | 44/294 (15.0%) | 25/103 (24.3%) |
| Cancelled runs excluded | 28 | 0 |
| Runs still executing at cutoff | 0 | 1 |

The eventual daily counts agree with all eight original rows. The table
counts each run once. Counting individual attempts would give a different
denominator. The 426 retained runs supplied 430 numbered attempts and
4,858 distinct job rows. All 430 attempt metadata records and job lists
were available. Of four reruns, one failed again, two changed from
failure to success, and one changed from cancellation to success.
Consequently, the later cohort includes a cancelled *attempt* although
none of its runs had an eventual cancelled conclusion.

[Run 46971921872](https://github.com/Langspan/LangSpan.dev/actions/runs/46971921872)
started at 21:13:07 UTC on December 2. Its macOS build completed before the
21:28:42 snapshot, but later jobs continued through 21:34:05. GitHub updated
the run to its eventual success at 21:34:06. One successful job before the
cutoff could not establish the final result of that run.

## Reading the numbers

The retrospective fraction uses the latest returned conclusion of each run
created by the cutoff. The as-of fraction uses the latest identifiable attempt
started by the cutoff with completed metadata updated by that time. Both
divide failures by successes plus failures. Cancellations and unfinished
runs have separate counts. When the latest eligible attempt was updated
later and a job was still to complete, the run was unfinished at cutoff.
Without that evidence its historical conclusion remains unknown. Daily rows
retain the original published counts alongside each reconstruction.

Run creation to first-attempt start is a workflow-level elapsed interval.
For a rerun, the public run creation time still refers to the original run,
so the collector omits later attempts from that measure. Job creation to
reported start uses observed timestamps through the cutoff and can include
time waiting on concurrency, scheduling or dependencies. The ledger gives a
separate distribution for jobs with eventual success or failure because
skipped jobs can share creation and start timestamps. Neither measure
identifies runner capacity, user waiting time, compute cost or a causal
effect. At one-second API resolution the first-run interval had median
and p90 of zero seconds in each cohort. Across eligible jobs the median
was two seconds and the nearest-rank p90 was three seconds in both cohorts
(2,891 early and 1,937 later job starts). The same quantiles hold for jobs
with eventual success or failure. The timing distribution omits 13 early
and 12 later jobs reporting a start before creation, and five later job
starts after the cutoff. These jobs remain in the ledger.

GitHub supplies a retained history at retrieval time. Deleted runs and
unavailable attempts cannot be recovered by querying the current workflow
list. A completed run’s update timestamp can also reflect later changes.
The public API does not expose a complete historical stream of queue or
workflow state transitions.
