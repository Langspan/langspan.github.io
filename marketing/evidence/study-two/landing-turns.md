# Who held the integration turn, and how long did they wait?

This analysis uses the same frozen SQLite snapshot, repository scope and UTC cutoff as the [local audit](../local-coordination-methods.md). It excludes the tied migration timestamp. A turn is the coordinator's permission to attempt an integration push. A named operator may be running a landing on behalf of several contributors.

For each landing, the [analysis](landing-turns.py) requires a successful attempt naming the same workspace, integration branch and landing commit. It joins the released turn ID to its acquisition and requires the landing sequence to fall between acquisition and release. This located a unique enclosing turn for 49 of 50 landings. Of those, 46 named an operator and 42 had a prior registration for that session in the same workspace. A registration identifies a coordinator participant. It does not establish who wrote the input changes, whether a person delegated the work, or which intervention led to the landing.

A queued acquisition uses the queue ticket as the turn ID. The timing join requires the same workspace, branch, ticket and coordinator generation. It subtracts the ticket's monotonic join time from its acquisition time. Among 46 explicit joins followed by acquisition, the median wait was 13.68 minutes and p90 was 37.32 minutes. Among the 14 such waits linked to the 50 landing records, the median was 8.38 minutes and p90 was 22.63 minutes. These distributions condition on acquisition. The ledger also contains 109 join records and departure records for 25 cancellations, 22 stops and 16 timeouts. Assigning zero wait to unmatched or unqueued landings would answer a different question.

The 149 turn release records reported 124 attempts. Of these, 69 reported a failed check, 49 a landing, four an error, one a moved target and one nothing to land. Grouping by workspace, integration branch, target commit and candidate commit yielded 121 distinct keys. One key accounted for all three attempts beyond the first. No such exact key had a failed check followed by a landing. A changed target or a revised candidate changes the key, so this method misses repaired work that returns under a different identity. Attempt counts and check counts have different denominators.

The [aggregate](landing-turns-v1.json) keeps counts and durations without identifiers. Reproduce it from the website checkout with an offline WAL-consistent copy:

```sh
python3 -B marketing/evidence/study-two/landing-turns.py \
  --database "$OFFLINE_DATABASE" --registered-root "$REGISTERED_ROOT" > "$REGENERATED_JSON"
cmp "$REGENERATED_JSON" marketing/evidence/study-two/landing-turns-v1.json
```
