"""Aggregate timing and repeated checks for the frozen landing pilot. Emits no local identities."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import json
import math
import re
from pathlib import Path
import runpy
import sqlite3
from statistics import median

HERE = Path(__file__).resolve().parent
pilot = runpy.run_path(str(HERE / "trace-landings.py"))
audit = pilot["audit"]


def load(path):
    return json.loads(path.read_text())


def describe(values):
    ordered = sorted(values)
    return {"n": len(ordered), "negative": sum(v < 0 for v in ordered),
            "median_s": round(median(ordered), 3) if ordered else None,
            "p90_s": round(ordered[math.ceil(.9 * len(ordered)) - 1], 3) if ordered else None}


def scoped_rows(database, root):
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        events = [(seq, ms, json.loads(raw)) for seq, ms, raw in audit.rows(db)]
        for seq, ms, raw in db.execute("""
            SELECT seq, recorded_at_ms, event_json FROM events
            WHERE recorded_at_ms<=? AND json_extract(event_json,'$.type')='checkout_run_observed'
        """, (audit.utc_ms(audit.CUTOFF),)):
            event = json.loads(raw)
            # This extra observation stores workspace membership inside the run.
            event["workspace_id"] = event["run"]["workspace_id"]
            events.append((seq, ms, event))
    events.sort(key=lambda e: e[0])
    return audit.scoped(events, root, audit.scope(root, events))


def repeated_checks(all_checks):
    groups, failure_followup = defaultdict(list), Counter()
    repeated_gate_ms = 0
    for s, t, record in all_checks:
        if record["inputs"]:
            key = (record["workspace_id"], record["name"], record["command"], tuple(record["inputs"]), record["tree_oid"])
            groups[key].append((s, t, record))
    for group in groups.values():
        later_pass = False
        for _, _, record in reversed(group):
            outcome = record["result"]["type"]
            if outcome == "failed":
                failure_followup["failed_nonempty_inputs"] += 1
                failure_followup["failed_then_later_pass_exact_tree_inputs_and_check"] += later_pass
            later_pass |= outcome == "passed"
        if len(group) > 1:
            failure_followup["repeated_exact_groups"] += 1
            failure_followup["additional_records_for_repeated_exact_groups"] += len(group) - 1
            repeated_gate_ms += sum(r["duration_ms"] for _, _, r in group[1:])
    failure_followup["checks_with_empty_inputs"] = sum(not r["inputs"] for _, _, r in all_checks)
    failure_followup["check_records"] = len(all_checks)
    failure_followup["distinct_nonempty_exact_groups"] = len(groups)
    return failure_followup, repeated_gate_ms


def public_ci(per_promotion, complete, linked, tags, ancestry, first, runs, published, times):
    promotion_state, tag_state, coverage = {}, {}, Counter()
    for number, (p, at, release) in per_promotion.items():
        times["promotion_merge_to_publication_per_distinct_promotion"].append((release - at) / 1000)
        matches = runs[p["merge"]]
        coverage["promotions_with_exact_merge_sha_run"] += bool(matches)
        coverage["exact_merge_sha_runs"] += len(matches)
        flags = set()
        for r in matches:
            for a in r["attempts"]:
                meta, jobs = a["metadata"], a["jobs"]
                if not meta or not meta["updated_at"] or meta["status"] != "completed":
                    flags.add("missing_complete_metadata")
                    continue
                done = audit.utc_ms(meta["updated_at"])
                side = "before_or_at_publication" if done <= release else "after_publication"
                outcome = meta["conclusion"]
                flags.add(outcome + "_" + side)
                coverage["attempts_" + outcome + "_" + side] += 1
                if jobs is not None and any(j["completed_at"] and audit.utc_ms(j["completed_at"]) > release for j in jobs):
                    flags.add("job_finished_after_publication")
                times["promotion_ci_attempt_update_minus_publication"].append((done - release) / 1000)
            times["promotion_merge_to_ci_run_creation"].append((audit.utc_ms(r["created_at"]) - at) / 1000)
        for flag in flags:
            coverage["promotions_" + flag] += 1
        if len(matches) == 1:
            latest = matches[0]["attempts"][-1]["metadata"]
            if latest and latest["status"] == "completed" and latest["updated_at"]:
                side = "by_publication" if audit.utc_ms(latest["updated_at"]) <= release else "after_publication"
                suffix = latest["conclusion"] + "_" + side
                promotion_state[number] = latest["conclusion"] if side == "by_publication" else "unresolved"
                coverage["promotions_latest_attempt_" + suffix] += 1
                coverage["linked_landings_latest_attempt_" + suffix] += linked[number]
                coverage["content_and_check_landings_latest_attempt_" + suffix] += complete[number]
        coverage["promotions_without_recorded_success_by_publication"] += "success_before_or_at_publication" not in flags
    # Count each first-containing tag tip once. It can differ from the promotion merge.
    tag_ci = Counter()
    for tag in tags:
        release = published[tag]
        matches = runs[ancestry["tag_commits"][tag]]
        tag_ci["tags_with_exact_tip_run"] += bool(matches)
        tag_ci["exact_tip_runs"] += len(matches)
        states = set()
        for run in matches:
            for attempt in run["attempts"]:
                meta = attempt["metadata"]
                if not meta or meta["status"] != "completed":
                    states.add("missing_completion")
                    continue
                updated = audit.utc_ms(meta["updated_at"])
                side = "by_publication" if updated <= release else "updated_after_publication"
                states.add(meta["conclusion"] + "_" + side)
                jobs = attempt["jobs"] or []
                if any(j["completed_at"] and audit.utc_ms(j["completed_at"]) > release for j in jobs):
                    states.add("job_completed_after_publication")
                times["tag_tip_ci_attempt_update_minus_publication"].append((updated - release) / 1000)
        if len(matches) == 1:
            attempts = [a for a in matches[0]["attempts"] if a["metadata"] and a["metadata"]["run_started_at"]
                        and audit.utc_ms(a["metadata"]["run_started_at"]) <= release]
            if attempts:
                last = attempts[-1]
                meta = last["metadata"]
                if meta["status"] == "completed" and audit.utc_ms(meta["updated_at"]) <= release:
                    tag_state[tag] = meta["conclusion"]
                    tag_ci["as_of_publication_" + meta["conclusion"]] += 1
                elif any(j["completed_at"] and audit.utc_ms(j["completed_at"]) > release for j in (last["jobs"] or [])):
                    tag_state[tag] = "unfinished"
                    tag_ci["as_of_publication_unfinished"] += 1
                else:
                    tag_ci["as_of_publication_unknown"] += 1
            else:
                tag_ci["as_of_publication_no_known_attempt_started"] += 1
        for state in states:
            tag_ci["tags_" + state] += 1
        tag_ci["tags_without_recorded_success_by_publication"] += "success_by_publication" not in states
    intersection = {}
    for number, n in complete.items():
        tag = first[number]["ancestry"]
        key = promotion_state.get(number, "unknown") + "_promotion__" + tag_state.get(tag, "unknown") + "_tag"
        cell = intersection.setdefault(key, {"landings": 0, "promotions": 0, "tags": set()})
        cell["landings"] += n
        cell["promotions"] += 1
        cell["tags"].add(tag)
    for cell in intersection.values():
        cell["tags"] = len(cell["tags"])
    return coverage, tag_ci, intersection


def analyze(database, root, repo):
    history = pilot["History"](repo)
    promotions = load(HERE / "public-promotions-v1.json")["promotions"]
    ancestry = load(HERE.parent / "dogfood-2026-12-02-ancestry-v1.json")
    first = {r["pr"]: r for r in ancestry["merged_prs"]}
    public = load(HERE.parent / "dogfood-2026-12-02-events.json")
    published = {r["tag"]: audit.utc_ms(r["published_at"]) for r in public["releases"]}
    ci = load(HERE.parent / "dogfood-2026-12-02-ci-attempts-v1.json")
    reference = load(HERE / "landing-trace-v1.json")
    if reference["cutoff_utc"] != audit.CUTOFF or ci["cutoff_utc"] != audit.CUTOFF:
        raise ValueError("cutoffs differ")
    gate, branches, checkout = defaultdict(list), defaultdict(list), defaultdict(list)
    operations, intents, named_inputs = defaultdict(list), defaultdict(list), defaultdict(list)
    landings = []
    refused, settled = defaultdict(list), set()
    retry_times, monotonic_retry_times = [], []
    retry_counts = Counter()
    for seq, ms, kind, row in scoped_rows(database, root):
        if kind == "write_refused":
            refused[audit.key_refusal(row, "at_ms")].append(ms)
        elif kind == "refusal_settled":
            retry_counts["settlement_records"] += 1
            if row["outcome"] == "retried_admitted":
                retry_counts["retried_admitted_records"] += 1
                key = audit.key_refusal(row, "refused_at_ms")
                prior = refused[key]
                if len(prior) == 1 and key not in settled:
                    settled.add(key)
                    retry_counts["distinct_unique_prior_refusals_retried_admitted"] += 1
                    monotonic_retry_times.append((row["at_ms"] - row["refused_at_ms"]) / 1000)
                    if audit.MIGRATION_MS not in (prior[0], ms):
                        retry_times.append((ms - prior[0]) / 1000)
        elif kind == "landed":
            landings.append((seq, ms, row))
        elif kind == "check_recorded":
            gate[row["workspace_id"], row["check_id"]].append((seq, ms, row))
        elif ms != audit.MIGRATION_MS:
            if kind == "branch_observed":
                branches[row["head_oid"]].append((seq, ms, row))
            elif kind == "checkout_run_observed":
                run = row["run"]
                checkout[run["to_head"]].append((seq, ms, run))
            elif kind == "operation_observed":
                operations[row["workspace_id"], row["generation"]].append((ms, seq, row["session_id"]))
            elif kind == "intent_set":
                intents[row["workspace_id"], row["generation"]].append((ms, seq, row["session_id"]))
                # Only a full, bounded Git OID in an explicit intent can connect
                # that session to a named input here. Do not export the intent.
                for oid in set(re.findall(r"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])", row.get("summary", ""))):
                    named_inputs[oid].append((seq, ms, row["session_id"]))
    for index in (operations, intents):
        for observations in index.values():
            observations.sort()
    declared = defaultdict(list)
    for pr in promotions:
        for prefix in set(pr["listed_commit_prefixes"]):
            oid = history.resolve(prefix)
            if oid:
                declared[oid].append(pr)
    runs = defaultdict(list)
    for r in ci["runs"]:
        runs[r["head_sha"]].append(r)
    times = defaultdict(list)
    counts, input_occurrences = Counter(), Counter()
    host_hints, distinct_sessions = Counter(), set()
    linked, complete, tags, rejection_ids = Counter(), Counter(), set(), set()
    per_promotion, repeated_ms = {}, 0
    all_checks = sorted(e for group in gate.values() for e in group)
    failure_followup, repeated_gate_ms = repeated_checks(all_checks)
    for seq, ms, row in landings:
        counts["landings"] += 1
        ws, checked_inputs = row["workspace_id"], tuple(row["inputs"])
        prior = [e for e in gate[ws, row["check_id"]] if e[0] < seq]
        exact = (len(prior) == 1 and prior[0][2]["result"]["type"] == "passed"
                 and prior[0][2]["tree_oid"] == row["tree_oid"] and tuple(prior[0][2]["inputs"]) == checked_inputs)
        counts["landings_exact_check"] += exact
        input_occurrences.update(checked_inputs)
        counts["landings_with_explicit_inputs"] += bool(checked_inputs)
        # Input linkage must precede the check record when it exists, else the landing.
        stop_seq, stop_ms = prior[0][:2] if exact else (seq, ms)
        has_branch, has_session, has_write = False, False, False
        for oid in checked_inputs:
            candidate = [(s, t, b) for s, t, b in branches[oid] if s < stop_seq and t <= stop_ms]
            direct = [r for s, t, r in checkout[oid] if s < stop_seq and t <= stop_ms and r.get("session_id")]
            named = {sid for s, t, sid in named_inputs[oid] if s < stop_seq and t <= stop_ms}
            counts["input_slots_explicitly_named_in_prior_intent_summary"] += bool(named)
            counts["input_slots_with_checkout_session_at_input_head"] += bool(direct)
            counts["input_slots_with_observed_input_head"] += bool(candidate)
            has_branch |= bool(candidate)
            has_session |= bool(direct)
            # The branch event carries no author. Count nearby logged session activity
            # only as context, in the same workspace and coordinator generation.
            recent_operations, recent_intents = set(), set()
            for head_seq, t, b in candidate:
                key = b["workspace_id"], b["generation"]
                for index, observed in ((operations, recent_operations), (intents, recent_intents)):
                    window = index[key]
                    lo, hi = bisect_left(window, (t - 300000,)), bisect_left(window, (t + 1,))
                    observed.update(sid for _, observation_seq, sid in window[lo:hi] if observation_seq < head_seq)
            counts["input_slots_with_nearby_operation"] += bool(recent_operations)
            counts["input_slots_with_nearby_intent"] += bool(recent_intents)
            has_write |= bool(recent_operations)
            session_ids = {r["session_id"] for r in direct} | recent_operations | recent_intents | named
            distinct_sessions.update(session_ids)
            for label in {sid.split(".", 1)[0] for sid in session_ids}:
                host_hints[label if label in ("codex", "claude-code", "cursor", "gemini") else "other"] += 1
            if exact and candidate and stop_ms != audit.MIGRATION_MS:
                times["first_observed_input_head_to_pass_record_per_input_slot"].append(
                    (stop_ms - min(t for _, t, _ in candidate)) / 1000)
        counts["landings_with_prior_input_head"] += has_branch
        counts["landings_with_prior_checkout_session_at_input_head"] += has_session
        counts["landings_with_nearby_operation"] += has_write
        if exact:
            cseq, cms, check = prior[0]
            times["passed_check_duration_per_exact_landing"].append(check["duration_ms"] / 1000)
            if audit.MIGRATION_MS not in (cms, ms):
                times["pass_record_to_land_record_per_exact_landing"].append((ms - cms) / 1000)
            failures = [(s, t, r) for s, t, r in all_checks if s < cseq and checked_inputs
                        and r["workspace_id"] == ws and tuple(r["inputs"]) == checked_inputs
                        and (r["name"], r["command"]) == (check["name"], check["command"])
                        and r["result"]["type"] == "failed"]
            counts["exact_landings_with_prior_failed_same_check_inputs"] += bool(failures)
            counts["exact_landings_with_prior_failed_same_check_inputs_and_tree"] += any(
                r["tree_oid"] == row["tree_oid"] for _, _, r in failures)
            overlap = [r for s, _, r in all_checks if s < cseq and r["workspace_id"] == ws
                       and (r["name"], r["command"]) == (check["name"], check["command"])
                       and r["result"]["type"] == "failed" and set(r["inputs"]) & set(checked_inputs)]
            counts["exact_landings_with_prior_failure_sharing_any_input"] += bool(overlap)
            for s, _, r in failures:
                if s not in rejection_ids:
                    rejection_ids.add(s)
                    repeated_ms += r["duration_ms"]
            if failures:
                last = max(failures, key=lambda f: f[0])[1]
                if audit.MIGRATION_MS not in (cms, last):
                    times["last_same_inputs_failure_record_to_pass_record_per_affected_landing"].append(
                        (cms - last) / 1000)
        matches = [p for p in declared[row["commit_oid"]] if audit.utc_ms(p["merged_at"]) + 999 >= ms]
        if len(matches) != 1:
            counts["multiple_declared_matches" if matches else "no_declared_match"] += 1
            continue
        p = matches[0]
        number = p["pr"]
        linked[number] += 1
        at = audit.utc_ms(p["merged_at"])
        tag = first[number]["ancestry"]
        release = published[tag]
        tags.add(tag)
        delta = history.delta(row["commit_oid"])
        if exact and history.after_images(delta, p["merge"]) and history.after_images(delta, ancestry["tag_commits"][tag]):
            complete[number] += 1
        if ms != audit.MIGRATION_MS:
            times["land_record_to_promotion_merge_per_linked_landing"].append((at - ms) / 1000)
            times["land_record_to_publication_per_linked_landing"].append((release - ms) / 1000)
            if exact and cms != audit.MIGRATION_MS:
                times["pass_record_to_publication_per_linked_exact_landing"].append((release - cms) / 1000)
        per_promotion[number] = (p, at, release)
    if (len(landings) != reference["counts"]["landings"]
            or {str(k): v for k, v in linked.items()} != reference["unique_links_by_public_promotion"]):
        raise ValueError("direct declared matches no longer reproduce the reference pilot")
    if sum(complete.values()) != reference["counts"]["exact_prior_passed_check_and_unique_link_and_all_after_images_at_both"]:
        raise ValueError("content and exact-check subset differs from reference")
    coverage, tag_ci, intersection = public_ci(per_promotion, complete, linked, tags, ancestry, first,
                                               runs, published, times)
    times["refusal_record_to_retried_admitted_settlement_record"] = retry_times
    times["refusal_to_retried_admitted_within_generation_monotonic"] = monotonic_retry_times
    return {"schema_version": 1, "cutoff_utc": audit.CUTOFF, "landing_and_input_counts": dict(counts),
            "content_and_check_intersection_as_of_publication": intersection,
            "refusal_timing_coverage": dict(retry_counts),
            "input_slots": sum(input_occurrences.values()), "distinct_input_oids": len(input_occurrences),
            "distinct_session_ids_direct_or_context": len(distinct_sessions),
            "input_slots_by_allowlisted_session_prefix": dict(host_hints),
            "repeated_checks_repository_window": dict(failure_followup),
            "reported_additional_check_seconds_for_repeated_exact_groups": round(repeated_gate_ms / 1000, 3),
            "distinct_prior_failed_same_inputs_checks": len(rejection_ids),
            "reported_duration_seconds_of_those_failed_checks": round(repeated_ms / 1000, 3),
            "distinct_linked_promotions": len(linked), "content_and_check_landings": sum(complete.values()),
            "distinct_promotions_with_content_and_check_landing": len(complete), "distinct_first_containing_tags": len(tags),
            "promotion_ci": dict(coverage), "first_containing_tag_tip_ci": dict(tag_ci), "timing_seconds": {k: describe(v) for k, v in sorted(times.items())}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--registered-root", type=Path)
    args = parser.parse_args()
    result = analyze(args.database, (args.registered_root or args.repo).resolve(), args.repo)
    print(json.dumps(result, indent=2, sort_keys=True))
