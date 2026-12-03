#!/usr/bin/env python3
"""Aggregate a private, offline coordinator snapshot. Output has no event identifiers."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
import subprocess

CUTOFF = "2026-12-02T21:28:42Z"
START = "2026-11-25T00:00:00Z"
MIGRATION_MS = 1795894248759
EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
FIELDS = {
    "workspace_git_observed": "git", "workspace_registered": "workspace",
    "workspace_moved": "workspace", "session_registered": "session",
    "intent_set": "intent", "operation_observed": "observation",
    "branch_observed": "observation", "check_recorded": "check", "landed": "landing",
}
EVENTS = tuple(FIELDS) + (
    "workspace_removed", "write_refused", "refusal_settled", "message_acknowledged",
)
PUBLIC_EVENT_TYPES = frozenset("""
booted branch_observed briefing_delivered check_recorded checkout_changed
checkout_run_observed clock_anchored conflict_table_loaded context_added disk_observed
example_recorded host_cleared host_not_installed inflight_delivered intent_ended intent_set
interface_alerted interface_changed interface_dependents_found interface_notices_told landed
lease_completed lease_expired lease_granted message_acknowledged message_retracted
message_sent operation_observed presence_observed prompt_targets_set refusal_settled
remembered remote_enabled remote_published reserved scan_coverage_observed scan_failed
scan_recovered session_adopted session_ended session_limited session_liveness_observed
session_prompted session_registered session_seen session_stopped source_observed
told_forgotten tool_batch_observed trail_recorded trail_taken turn_expired turn_queue_joined
turn_queue_left turn_queue_seen turn_released turn_renewed turn_taken uncoordinated_changed
uncoordinated_delivered workspace_git_observed workspace_moved workspace_registered
workspace_removed write_refused
""".split())
OID = re.compile(r"[0-9a-f]{40}\Z")


def utc_ms(value):
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp() * 1000)


def rows(db):
    slots = ",".join("?" for _ in EVENTS)
    return db.execute(f"""
        SELECT seq,recorded_at_ms,event_json FROM events
        WHERE recorded_at_ms <= ? AND json_extract(event_json,'$.type') IN ({slots})
        ORDER BY seq
    """, (utc_ms(CUTOFF), *EVENTS))


def scope(repo, events):
    # A move can change Git's common-directory digest. Accept only digests
    # actually reported for the study checkout while registered there.
    anchors = set()
    identities = set()
    for _, _, event in events:
        kind = event["type"]
        if kind in ("workspace_registered", "workspace_moved"):
            ws = event["workspace"]
            anchors.discard(ws["workspace_id"])
            if Path(ws["root"]).resolve() == repo:
                anchors.add(ws["workspace_id"])
        elif kind == "workspace_removed":
            anchors.discard(event["workspace_id"])
        elif kind == "workspace_git_observed" and event["git"]["workspace_id"] in anchors:
            identities.add(event["git"]["repository_id"])
    if not identities:
        raise ValueError("No Git identity observed for the supplied study checkout")
    return identities


def git(repo, *args, stdin=""):
    return subprocess.run(["git", "--no-replace-objects", "-C", str(repo), *args], input=stdin,
                          capture_output=True, text=True, check=True).stdout


def reachable(repo, ancestry):
    if ancestry["cutoff_utc"] != CUTOFF:
        raise ValueError("Release ledger cutoff differs from this audit")
    tags = set(ancestry["tag_commits"].values())
    if not tags or not all(OID.fullmatch(t) for t in tags):
        raise ValueError("Invalid release commit in public ledger")
    if git(repo, "rev-parse", "--is-shallow-repository").strip() != "false":
        raise ValueError("Full repository history is required for the release join")
    history = git(repo, "log", "--format=%H %T", "--stdin", stdin="\n".join(tags) + "\n")
    pairs = [line.split() for line in history.splitlines()]
    return ({commit for commit, _ in pairs}, {tree for _, tree in pairs},
            {tree for commit, tree in pairs if commit in tags})


def scoped(events, repo, identities):
    members = set()
    for seq, ms, event in events:
        kind = event["type"]
        payload = event.get(FIELDS.get(kind), event)
        ws = payload.get("workspace_id")
        if kind in ("workspace_registered", "workspace_moved"):
            members.discard(ws)
            if Path(payload["root"]).resolve() == repo:
                members.add(ws)
        elif kind == "workspace_git_observed":
            members.discard(ws)
            if payload["repository_id"] in identities:
                members.add(ws)
        elif kind == "workspace_removed":
            members.discard(ws)
        elif ws in members and utc_ms(START) <= ms:
            yield seq, ms, kind, payload


def key_refusal(row, timestamp):
    return (row["workspace_id"], row["session_id"], row["generation"], row["kind"],
            tuple(sorted(row["paths"])), row[timestamp])


def counts(events, published, published_trees, tag_tip_trees, objects):
    tally = Counter()
    results = Counter()
    outcomes = Counter()
    checks = defaultdict(list)
    refused = Counter()
    heads = set()
    sessions = set()
    landings = []
    settled = 0
    matched = 0
    matched_refusals = set()
    for seq, ms, kind, row in events:
        tally[kind] += 1
        if kind == "session_registered":
            sessions.add(row["session_id"])
        elif kind == "check_recorded":
            outcome = row["result"]["type"]
            if outcome not in {"passed", "failed", "inconclusive"}:
                raise ValueError("Unknown check result")
            results[outcome] += 1
            checks[row["workspace_id"], row["check_id"]].append((seq, row))
        elif kind == "landed":
            landings.append((seq, row))
        elif kind == "branch_observed" and row.get("head_oid"):
            heads.add(row["head_oid"])
        elif kind == "write_refused":
            refused[key_refusal(row, "at_ms")] += 1
        elif kind == "refusal_settled":
            result = row["outcome"]
            if result not in {"retried_admitted", "moved_on", "stopped"}:
                raise ValueError("Unknown refusal settlement")
            outcomes[result] += 1
            settled += 1
            key = key_refusal(row, "refused_at_ms")
            if refused[key] == 1:
                matched += 1
                matched_refusals.add(key)

    linked = Counter()
    commits = set()
    trees = set()
    for seq, landing in landings:
        prior = [r for n, r in checks[landing["workspace_id"], landing["check_id"]] if n < seq]
        # Preserve the exact order of Git merge inputs.
        if len(prior) == 1:
            linked["with_unique_prior_check_id"] += 1
            check = prior[0]
            for name, matched_field in (("passed", check["result"]["type"] == "passed"),
                                        ("same_tree", check["tree_oid"] == landing["tree_oid"]),
                                        ("same_ordered_inputs", check["inputs"] == landing["inputs"])):
                linked[name] += int(matched_field)
            if (check["result"]["type"] == "passed" and check["tree_oid"] == landing["tree_oid"]
                    and check["inputs"] == landing["inputs"]):
                linked["with_exact_passed_check"] += 1
                if landing["tree_oid"] in tag_tip_trees:
                    linked["with_exact_passed_check_and_release_tip_tree"] += 1
                if landing["tree_oid"] in published_trees:
                    linked["with_exact_passed_check_and_published_tree"] += 1
                if landing["commit_oid"] in published:
                    linked["with_exact_passed_check_and_published_commit"] += 1
        if objects.get(landing["commit_oid"]) == landing["tree_oid"]:
            linked["with_locally_verified_commit_tree_pair"] += 1
        commits.add(landing["commit_oid"])
        trees.add(landing["tree_oid"])

    # One failure is a unit. Several failures can point to the same later pass.
    later_passes = defaultdict(set)
    retry = Counter()
    for _, r in sorted((pair for group in checks.values() for pair in group), reverse=True):
        if not r["inputs"]:
            continue
        key = (r["workspace_id"], r["name"], r["command"], tuple(r["inputs"]))
        if r["result"]["type"] == "passed":
            later_passes[key].add(r["tree_oid"])
        elif r["result"]["type"] == "failed":
            retry["with_nonempty_inputs"] += 1
            retry["with_later_pass_same_inputs_and_command"] += bool(later_passes[key])
            retry["with_later_pass_same_tree_too"] += r["tree_oid"] in later_passes[key]


    return {
        "events": {k: tally[k] for k in sorted(set(EVENTS) - {
            "workspace_registered", "workspace_moved", "workspace_git_observed", "workspace_removed"})},
        "distinct_registered_session_ids": len(sessions),
        "check_results": {k: results[k] for k in ("passed", "failed", "inconclusive")},
        "refusal_settlement": {"records": settled, "unique_prior_refusal_match": matched,
                               "distinct_refusals_matched": len(matched_refusals),
                               "refusal_event_rows_without_unique_settlement_link": sum(refused.values()) - len(matched_refusals),
                               "outcomes": dict(sorted(outcomes.items()))},
        "landings": {**{k: linked[k] for k in ("with_unique_prior_check_id", "with_exact_passed_check",
                    "with_exact_passed_check_and_published_commit", "with_exact_passed_check_and_published_tree",
                    "with_exact_passed_check_and_release_tip_tree", "with_locally_verified_commit_tree_pair", "passed", "same_tree", "same_ordered_inputs")}, "distinct_commits": len(commits),
                    "distinct_commits_in_published_tags": len(commits & published),
                    "distinct_commit_objects_present_locally": len(commits & objects.keys()),
                    "distinct_trees": len(trees), "distinct_trees_in_published_tags": len(trees & published_trees),
                    "distinct_trees_equal_release_tip": len(trees & tag_tip_trees)},
        "failed_check_followup": {k: retry[k] for k in ("with_nonempty_inputs",
                    "with_later_pass_same_inputs_and_command", "with_later_pass_same_tree_too")},
        "observed_git_heads": {"distinct": len(heads), "in_published_tags": len(heads & published)},
    }


def audit(database, repo, ancestry, recorded_root=None):
    # Read the WAL as part of the frozen snapshot. immutable=1 would ignore it.
    uri = database.resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(uri, uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        first, last, total, ties = db.execute("""
            SELECT MIN(seq), MAX(seq), COUNT(*), SUM(recorded_at_ms=?) FROM events
            WHERE recorded_at_ms BETWEEN ? AND ?""", (MIGRATION_MS, utc_ms(START), utc_ms(CUTOFF))).fetchone()
        raw_counts = db.execute("""SELECT json_extract(event_json,'$.type'), COUNT(*) FROM events
            WHERE recorded_at_ms BETWEEN ? AND ? GROUP BY 1""", (utc_ms(START), utc_ms(CUTOFF)))
        public_counts = Counter()
        for label, count in raw_counts:
            public_counts[label if label in PUBLIC_EVENT_TYPES else "other"] += count
        public_counts.setdefault("other", 0)
        snapshot_rows = db.execute("SELECT COUNT(*) FROM snapshots").fetchone()[0]
        gap_rows = db.execute("SELECT COUNT(*) FROM chain_gaps").fetchone()[0]
        undated = db.execute("SELECT COUNT(*) FROM events WHERE recorded_at_ms IS NULL").fetchone()[0]
        events = [(n, ms, json.loads(raw)) for n, ms, raw in rows(db)]
    repo = repo.resolve()
    root = recorded_root.resolve() if recorded_root else repo
    selected = list(scoped(events, root, scope(root, events)))
    published, published_trees, tag_tip_trees = reachable(repo, ancestry)
    ids = {r["commit_oid"] for _, _, kind, r in selected if kind == "landed"}
    if not all(OID.fullmatch(oid) for oid in ids):
        raise ValueError("Invalid landing commit in audit input")
    present = set()
    if ids:
        for line in git(repo, "cat-file", "--batch-check=%(objectname) %(objecttype)",
                        stdin="\n".join(ids) + "\n").splitlines():
            oid, kind = line.split()
            if kind == "commit":
                present.add(oid)
    objects = {}
    if present:
        pairs = git(repo, "log", "--no-walk=unsorted", "--format=%H %T", "--stdin",
                    stdin="\n".join(present) + "\n")
        objects = dict(line.split() for line in pairs.splitlines())
    return {"schema_version": 1, "window_start_utc": START, "cutoff_utc": CUTOFF,
            "snapshot_coverage": {"all_workspace_rows_in_recording_window": total,
                                  "rows_at_shared_migration_timestamp": ties,
                                  "first_seq": first, "last_seq": last,
                                  "sequence_integers_absent_from_window": last - first + 1 - total,
                                  "undated_event_rows_in_snapshot": undated,
                                  "snapshot_checkpoint_rows": snapshot_rows, "snapshot_chain_gap_rows": gap_rows,
                                  "observed_allowlisted_event_types": sum(public_counts[k] > 0 for k in PUBLIC_EVENT_TYPES),
                                  "migration_timestamp_utc": "2026-11-28T19:30:48.759Z",
                                  "all_workspace_events_by_type": dict(sorted(public_counts.items()))},
            "repository_including_migration_rows": counts(selected, published, published_trees, tag_tip_trees, objects),
            "repository_after_migration_timestamp": counts(
                (r for r in selected if r[1] > MIGRATION_MS), published, published_trees, tag_tip_trees, objects)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, type=Path)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--ancestry", type=Path, default=EVIDENCE / "dogfood-2026-12-02-ancestry-v1.json")
    parser.add_argument("--registered-root", type=Path, help="Study checkout root as registered (defaults to --repo)")
    args = parser.parse_args()
    print(json.dumps(audit(args.database, args.repo, json.loads(args.ancestry.read_text()), args.registered_root), indent=2))
