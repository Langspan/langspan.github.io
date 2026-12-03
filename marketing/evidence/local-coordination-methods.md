# Local coordinator evidence through December 2, 2026

The [aggregate](dogfood-2026-12-02-local-v1.json) describes one privately operated coordinator and one development repository. A row is an event. A check may be retried, a session may register more than once, and a landing can combine several inputs. None supplies a count of distinct requested tasks.

## Source and time

The audit reads the coordinator’s offline SQLite event ledger and its frozen write-ahead log in one read-only transaction. The separate 24,394,747,904-byte archive holds a derived source graph of files, symbols, references and calls. The profiling manifest lists that graph separately from coordinator state. The event counts come entirely from coordinator state.

The recording window begins at 00:00:00 UTC on November 25 and ends at exactly 21:28:42 UTC on December 2, inclusive. The timestamps are the ledger's wall-clock recording times. An archived migration checkpoint explains why 270,253 events have the same November 28 timestamp, 19:30:48.759 UTC. Their original dates cannot be recovered from that timestamp. Those events may include activity from before the study window. The aggregate therefore reports repository counts both with the tied rows included and with them excluded. Neither series supports a before/after comparison of local activity.

Across all workspaces, the recording interval contains 541,706 rows, with consecutive sequence numbers 1 through 541,706 and 65 observed event types. The frozen database has zero undated event rows, zero state-checkpoint rows and zero recorded hash-chain gaps. Contiguous sequence numbers and empty metadata tables describe this copy's retained ledger. They cannot establish whether hosts emitted every event or whether other coordinators had additional history.

## Repository scope and privacy

The study checkout's historical registrations and moves establish the repository identities that its Git observer actually reported. During sequential replay, a workspace qualifies after registration at the study checkout or after the observer reports one of those identities. A move, removal, new registration, or different observed identity changes membership. The audit makes no assignment to earlier events in a worktree before it can identify the worktree. A coordinator-wide count includes every workspace, including work unrelated to this project.

The original checkout root and any historical filesystem aliases affect this mapping. Reproduction requires the frozen registered-root mapping, a complete copy of the Git object history, and the [frozen tag ledger](dogfood-2026-12-02-ancestry-v1.json). A later clone can lack locally retained landing commits. The script accepts a separate registered-root argument for a relocated Git checkout. Historical symbolic-link aliases must still resolve as they did for this audit.

Event, session, workspace, command, check, path, notice, operation, and Git identifiers stay local. The published JSON contains aggregate integers, fixed study dates and schema labels. The all-workspace event table uses a fixed list of public event types, placing additional types in `other`. The audit exports no commands, file content, messages, paths, usernames or event rows.

## What the joins establish

The following figures use the repository-scoped rows recorded after the migration timestamp.

| Unit and join | Observed result |
| --- | --- |
| Recorded check, classified by the command result | 83 passed, 112 failed, 3 inconclusive |
| Landing record with one earlier check sharing its workspace and check ID | 50/50 |
| Landing whose matched check passed on the same tree | 50/50 |
| Landing whose matched check also lists the same input commits in the same order | 49/50 |
| Distinct landing commit objects found in the local Git copy, each with its recorded landing tree | 50/50 |
| Original landing commits reachable from any of the 53 cutoff release tags | 0/50 |
| Landing trees identical to a whole tree in any tagged commit's history, including its tip | 9/50 |
| Landing trees identical to a whole tree at a release tag tip | 0/50 |
| Distinct observed branch heads reachable from a release tag | 19/1,112 |

Git commit identity includes ancestry and metadata. A squash or other rewrite can preserve changes while giving them a different commit ID. A matching tree establishes identical tracked source at that historical revision. Later commits can alter it. Neither zero exact tip matches nor nine historical tree matches determine the number of delivered tasks, inclusion of individual patches, or binary artifact contents.

Of 162 recorded write refusals, 105 had a later settlement with the same workspace, session, generation, refusal time, refusal kind and set of paths. The audit requires one earlier key match, then deduplicates the matched refusal keys. Of the 105 distinct matches, the coordinator classified 77 as `retried_admitted`, 27 as `moved_on` and one as `stopped`. The 57 remaining refusals have no uniquely linked settlement. Neither missing follow-up nor a session moving on identifies abandoned project work. The ledger supplies no accepted-task oracle for these events.

Of 112 failed checks, 107 name input commits. One of those 107 had a later passing check with the same workspace, check name, command text and ordered input commits. The tree was also identical. Each failed check is counted at most once, even if multiple later checks pass. Different inputs could represent a repair, a changed batch, or an unrelated task. Elapsed time, similar filenames and nearby Git commits cannot distinguish those cases. The records do not provide a stable repair/work-unit ID, abandoned-task denominator or human-repair duration. A message acknowledgement measures receipt; a successful check records the command's verdict.

## Reproduce

Run these commands from the website repository with an offline copy of the database and its associated WAL and shared-memory files.

```sh
python3 -B marketing/scripts/audit-local-coordination.py \
  --database "$OFFLINE_DATABASE" --repo "$CORE_REPO" > "$REGENERATED_JSON"
cmp "$REGENERATED_JSON" marketing/evidence/dogfood-2026-12-02-local-v1.json
python3 -B marketing/scripts/test-audit-local-coordination.py
```

The fixture uses a real Git commit, a read-only view of a database with an uncheckpointed WAL, a foreign workspace, an unknown event type, a cutoff exclusion, a migration-time row, and a landing with different check inputs. The full reproduction also requires access to the private snapshot. A public reader can inspect the calculation and test it against the fixture.
