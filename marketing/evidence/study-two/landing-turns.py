"""Trace queue and operator receipts for the frozen landing cohort. Emit only aggregates."""
import argparse
from collections import Counter, defaultdict
import importlib.util
import json
from math import ceil
from pathlib import Path
import sqlite3
from statistics import median

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("local_audit", HERE.parents[1] / "scripts/audit-local-coordination.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

SCOPE = ("workspace_registered", "workspace_moved", "workspace_removed", "workspace_git_observed")
TURN_TYPES = ("turn_queue_joined", "turn_taken", "turn_released", "turn_queue_left", "landed", "session_registered")


def timeline(database, root):
    kinds = SCOPE + TURN_TYPES
    sql = f"""SELECT seq,recorded_at_ms,event_json FROM events WHERE recorded_at_ms<=?
              AND json_extract(event_json,'$.type') IN ({','.join('?' for _ in kinds)}) ORDER BY seq"""
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        rows = []
        for seq, ms, raw in db.execute(sql, (audit.utc_ms(audit.CUTOFF), *kinds)):
            event = json.loads(raw)
            # The baseline scope function reads top-level workspace IDs for new event types.
            for field in ("turn", "waiter"):
                if field in event:
                    event["workspace_id"] = event[field]["workspace_id"]
            rows.append((seq, ms, event))
    for seq, ms, kind, payload in audit.scoped(rows, root, audit.scope(root, rows)):
        if ms > audit.MIGRATION_MS:
            yield seq, ms, kind, payload


def duration(values):
    values = sorted(values)
    if not values:
        return {"n": 0}
    return {"n": len(values), "median_ms": median(values), "nearest_rank_p90_ms": values[ceil(.9 * len(values)) - 1]}


def summarize(rows):
    joins, takes, candidates = defaultdict(list), defaultdict(list), defaultdict(list)
    sessions, attempt_groups = defaultdict(list), defaultdict(list)
    landings, waits = [], []
    released_count = 0
    departures = Counter()
    for seq, ms, kind, event in rows:
        if kind == "session_registered":
            sessions[event["workspace_id"], event["session_id"]].append(seq)
        elif kind == "landed":
            landings.append((seq, event))
        elif kind == "turn_queue_joined":
            w = event["waiter"]
            joins[w["workspace_id"], w["onto"], w["ticket"], w["generation"]].append((seq, w))
        elif kind == "turn_queue_left":
            reason = event["reason"]
            if reason not in ("cancelled", "stopped", "timed_out"):
                raise ValueError("Unexpected queue exit reason")
            departures[reason] += 1
        elif kind == "turn_taken":
            t = event["turn"]
            key = t["workspace_id"], t["onto"], t["turn_id"]
            takes[key].append((seq, t))
            earlier = [(n, w) for n, w in joins[(*key, t["generation"])] if n < seq]
            if len(earlier) == 1:
                waited = t["taken_ms"] - earlier[0][1]["joined_ms"]
                if waited < 0:
                    raise ValueError("Negative same-generation queue interval")
                waits.append(waited)
        elif kind == "turn_released":
            key = event["workspace_id"], event["onto"], event["turn_id"]
            released_count += 1
            for a in event["attempts"]:
                outcome = a["result"]["type"]
                attempt_groups[(*key[:2], a["target_oid"], a["commit_oid"])].append(outcome)
                if outcome == "landed":
                    candidates[(*key[:2], a["commit_oid"])].append((key, seq))

    linked = Counter()
    cohort_waits = []
    for seq, landing in landings:
        # An identical SHA in another workspace or branch is insufficient.
        key = landing["workspace_id"], landing["onto"], landing["commit_oid"]
        matches = [(turn_seq, take) for turn_key, released_seq in candidates[key]
                   for turn_seq, take in takes[turn_key] if turn_seq < seq < released_seq]
        if len(matches) != 1:
            continue
        linked["one_enclosing_successful_turn"] += 1
        turn_seq, t = matches[0]
        sid = t.get("session_id")
        if sid:
            linked["with_named_operator"] += 1
            if any(n < turn_seq for n in sessions[t["workspace_id"], sid]):
                linked["with_previously_registered_operator_in_workspace"] += 1
        queue_key = t["workspace_id"], t["onto"], t["turn_id"], t["generation"]
        before = [w for n, w in joins[queue_key] if n < turn_seq]
        if len(before) == 1:
            cohort_waits.append(t["taken_ms"] - before[0]["joined_ms"])
    outcome_counts = Counter(v for group in attempt_groups.values() for v in group)
    allowed = {"landed", "check_failed", "moved", "nothing_to_land", "error"}
    if set(outcome_counts) - allowed:
        raise ValueError("Unexpected attempt result; review before exporting")
    return {
        "landing_records": len(landings),
        "landing_links": {k: linked[k] for k in ("one_enclosing_successful_turn", "with_named_operator",
                          "with_previously_registered_operator_in_workspace")},
        "all_explicit_queue_join_to_take": duration(waits),
        "linked_landings_with_explicit_queue_join_to_take": duration(cohort_waits),
        "queue_join_records": sum(map(len, joins.values())),
        "queue_departure_records_by_reason": dict(sorted(departures.items())),
        "released_turn_records": released_count,
        "recorded_attempts_by_result": dict(sorted(outcome_counts.items())),
        "distinct_workspace_branch_target_candidate_keys": len(attempt_groups),
        "keys_with_multiple_attempts": sum(len(v) > 1 for v in attempt_groups.values()),
        "attempt_rows_beyond_first_per_key": sum(len(v) - 1 for v in attempt_groups.values()),
        "keys_with_failure_then_landed_on_same_target_and_candidate": sum(
            any(o == "landed" and "check_failed" in v[:i] for i, o in enumerate(v))
            for v in attempt_groups.values()),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database", type=Path, required=True)
    p.add_argument("--registered-root", type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(summarize(timeline(a.database, a.registered_root.resolve())), indent=2))
