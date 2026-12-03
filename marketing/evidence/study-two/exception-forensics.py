"""Audit the bounded pilot's exceptions without exporting local names, dates, paths or OIDs."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("trace", HERE / "trace-landings.py")
trace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)


def images(change):
    path, before_mode, after_mode, before_blob, after_blob = change
    before = None if before_mode == trace.ZERO else (before_mode, before_blob)
    after = None if after_mode == trace.ZERO else (after_mode, after_blob)
    return path, before, after


def path_state(delta, tree):
    counts = Counter()
    for change in delta:
        path, before, after = images(change)
        actual = tree.get(path)
        if actual == after:
            key = "exact_after"
        elif actual is None:
            key = "added_path_absent" if before is None else "modified_path_absent"
        elif after is None:
            key = "deleted_path_at_before" if actual == before else "deleted_path_present_other"
        elif actual == before:
            key = "exact_before"
        elif actual[1] == after[1]:
            key = "mode_only_difference"
        else:
            key = "different_blob_at_path"
        counts[key] += 1
    return dict(sorted(counts.items()))


def earlier_checks(database, root):
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        events = [(seq, ms, json.loads(raw)) for seq, ms, raw in trace.audit.rows(db)]
    checks = defaultdict(list)
    for _, when, kind, row in trace.audit.scoped(events, root, trace.audit.scope(root, events)):
        if kind == "check_recorded":
            checks[row["workspace_id"], row["check_id"]].append(row)
        elif kind == "landed":
            prior = checks[row["workspace_id"], row["check_id"]]
            if len(prior) != 1:
                raise ValueError("Pilot cohort changed: expected one earlier check per landing")
            item = prior[0]
            a, b = item["inputs"], row["inputs"]
            summary = {"passed": item["result"]["type"] == "passed", "same_tree": item["tree_oid"] == row["tree_oid"],
                       "ordered_inputs_equal": a == b}
            if a != b:
                summary.update(checked_inputs=len(a), landing_inputs=len(b),
                               common_distinct_inputs=len(set(a) & set(b)), equal_multiset=Counter(a) == Counter(b))
            yield when, row, summary


def promotions(h, meta, ledger):
    prs = {r["pr"]: r for r in ledger["merged_prs"]}
    result = []
    for info in sorted(meta["promotions"], key=lambda p: (p["merged_at"], p["pr"])):
        release = prs[info["pr"]]
        if release["sha"] != info["merge"]:
            raise ValueError("Frozen merge disagreement")
        merge = info["merge"]
        tag = ledger["tag_commits"][release["ancestry"]]
        h.git("merge-base", "--is-ancestor", merge, tag)
        listed = {h.resolve(prefix) for prefix in info["listed_commit_prefixes"]}
        if None in listed:
            raise ValueError("A public declaration no longer resolves uniquely")
        result.append({"ms": trace.audit.utc_ms(info["merged_at"]), "merge": merge, "tag": tag, "head": info["head"],
                       "listed": listed, "deltas": {h.delta(o) for o in listed if len(h.parents(o)) == 1},
                       "patches": {h.patch(o) for o in listed if len(h.parents(o)) == 1}})
    return result


def candidate_evidence(h, landing, promotion):
    oid = landing["commit_oid"]
    delta, patch = h.delta(oid), h.patch(oid)
    inputs, listed = set(landing["inputs"]), promotion["listed"]
    return [k for k, ok in zip(trace.TIERS, (
        oid in listed, bool(delta) and delta in promotion["deltas"],
        bool(delta) and delta <= h.delta(promotion["merge"]), patch is not None and patch in promotion["patches"],
        bool(inputs) and inputs <= listed)) if ok]


@lru_cache(None)
def is_ancestor(h, old, new):
    try:
        h.git("merge-base", "--is-ancestor", old, new)
        return True
    except subprocess.CalledProcessError as err:
        if err.returncode == 1:
            return False
        raise


def descendant_edits(h, landing, promotion):
    oid = landing["commit_oid"]
    divergent = {path: after for path, _, after in map(images, h.delta(oid))
                 if h.tree(promotion["merge"]).get(path) != after}
    touched, direct = set(), set()
    for candidate in promotion["listed"] - {oid}:
        if not is_ancestor(h, oid, candidate):
            continue
        for path, before, after in map(images, h.delta(candidate)):
            if path in divergent:
                touched.add(path)
                if before == divergent[path] and after == h.tree(promotion["merge"]).get(path):
                    direct.add(path)
    return {"divergent_paths_touched_by_listed_descendants": len(touched),
            "divergent_paths_with_direct_landing_to_merge_transition_in_listed_descendant": len(direct)}


def ordinary_changes(h, public, ancestry, promotion_numbers):
    # Batch the first-parent deltas for the frozen non-promotion PR merges.
    times = {p["number"]: trace.audit.utc_ms(p["merged_at"]) for p in public["merged_prs"]}
    by_oid = {p["sha"]: times[p["pr"]] for p in ancestry["merged_prs"] if p["pr"] not in promotion_numbers}
    raw = h.git("log", "--no-walk=unsorted", "--format=PUBLIC %H", "--raw", "--no-abbrev",
                "--no-renames", "-r", "-z", "--diff-merges=first-parent", "--stdin",
                data="\n".join(by_oid).encode() + b"\n")
    parsed = {}
    pieces = iter(raw.split(b"\0"))
    for piece in pieces:
        if piece.startswith(b"PUBLIC "):
            oid = piece[7:].decode()
            parsed[oid] = set()
        elif piece:
            header = piece.lstrip(b"\n")
            if not header.startswith(b":"):
                raise ValueError("Unexpected Git change header")
            parsed[oid].add((next(pieces), *header[1:].split()[:4]))
    if set(by_oid) != set(parsed):
        raise ValueError("Incomplete main merge history")
    tags = {p["sha"]: ancestry["tag_commits"][p["ancestry"]] for p in ancestry["merged_prs"]}
    return [(by_oid[o], diff, o, tags[o]) for o, diff in parsed.items()]


def diverging_paths(h, landing_oid, pr):
    # For a regular text file, replay the local before->after edit onto the
    # main parent's contents using Git's ordinary three-way file merge.
    result = Counter()
    base, merged = h.tree(h.parents(pr["merge"])[0]), h.tree(pr["merge"])
    for path, before, after in map(images, h.delta(landing_oid)):
        start, end = base.get(path), merged.get(path)
        if end == after:
            continue
        result["unchanged_from_main_parent"] += start == end
        if not all(entry and entry[0] in (b"100644",b"100755") for entry in (start,before,after,end)):
            continue
        blobs = [h.git("cat-file","blob",entry[1]) for entry in (start,before,after,end)]
        if any(b"\0" in b for b in blobs):
            continue
        with tempfile.TemporaryDirectory() as directory:
            files = [Path(directory) / str(i) for i in range(3)]
            for f, data in zip(files, blobs):
                f.write_bytes(data)
            replay = subprocess.run(["git","merge-file","--stdout", *files], capture_output=True)
            if replay.returncode == 0:
                result["clean_three_way_text_replay"] += 1
                result["replay_bytes_equal_merge_blob"] += replay.stdout == blobs[3]
            elif 1 <= replay.returncode <= 127:
                result["three_way_text_replay_conflict"] += 1
            else:
                raise ValueError("Git text replay failed")
    return dict(sorted(result.items()))


def examine(h, ms, row, check, all_prs, tags, ordinary):
    delta = h.delta(row["commit_oid"])
    prior = [p for p in all_prs if p["ms"] + 999 < ms]
    eligible = [p for p in all_prs if p["ms"] + 999 >= ms]
    by_tier = defaultdict(set)
    for index, pr in enumerate(eligible):
        for tier in candidate_evidence(h, row, pr):
            by_tier[tier].add(index)
    tier, matches = trace.classify(by_tier)
    if len(matches) > 1:
        raise ValueError("Pilot cohort changed: newly ambiguous highest tier")
    linked = eligible[matches[0]] if matches else None
    if linked and check["passed"] and check["same_tree"] and check["ordered_inputs_equal"] and h.after_images(delta, linked["merge"]) and h.after_images(delta, linked["tag"]):
        return None
    changes = Counter("added" if before is None else "deleted" if after is None else "modified"
                      for _, before, after in map(images, delta))
    previous_tags = [o for t, o in tags if t + 999 < ms]
    later_tags = [o for t, o in tags if t + 999 >= ms]
    case = {"association": tier, "changes": dict(sorted(changes.items())), "check": check,
            "eligible_promotion_count": len(eligible),
            "eligible_candidate_counts_by_tier": {tier: len(by_tier[tier]) for tier in trace.TIERS},
            "prior_promotions_with_any_identity_or_delta_evidence": sum(bool(candidate_evidence(h, row, p)) for p in prior),
            "previous_promotion_state": path_state(delta, h.tree(prior[-1]["merge"])) if prior else None,
            "previous_release_state": path_state(delta, h.tree(previous_tags[-1])) if previous_tags else None,
            "prior_promotions_with_all_after_images": sum(h.after_images(delta,p["merge"]) for p in prior),
            "eligible_promotions_with_all_after_images": sum(h.after_images(delta,p["merge"]) for p in eligible),
            "eligible_promotions_with_all_after_images_at_first_release": sum(h.after_images(delta,p["tag"]) for p in eligible),
            "later_release_tips_with_all_after_images": sum(h.after_images(delta,t) for t in later_tags),
            "later_release_tip_count": len(later_tags),
            "last_release_by_cutoff": path_state(delta,h.tree(tags[-1][1]))}
    inputs = set(row["inputs"])
    listed_across = set().union(*(p["listed"] for p in eligible))
    oid = row["commit_oid"]
    parents = h.parents(oid)
    case["git_context"] = {
        "landing_parent_count": len(parents),
        "landing_tree_equals_any_nonfirst_parent": any(h.tree(oid) == h.tree(parent) for parent in parents[1:]),
        "distinct_input_commits": len(inputs),
        "input_commits_listed_across_eligible_promotions": len(inputs & listed_across),
        "eligible_promotions_listing_any_input": sum(bool(inputs & p["listed"]) for p in eligible),
        "prior_promotion_heads_containing_landing": sum(is_ancestor(h,oid,p["head"]) for p in prior),
        "eligible_promotion_heads_containing_landing": sum(is_ancestor(h,oid,p["head"]) for p in eligible),
    }
    if linked:
        case["linked"] = {name: path_state(delta,h.tree(commit)) for name,commit in [
            ("source_head",linked["head"]), ("main_parent",h.parents(linked["merge"])[0]),
            ("merge",linked["merge"]), ("first_containing_release",linked["tag"])]}
        head_tree, merge_tree, tag_tree = (h.tree(linked[k]) for k in ("head","merge","tag"))
        case["linked"]["paths_changed_from_source_head_to_merge"] = sum(
            head_tree.get(path) != merge_tree.get(path) for path,*_ in delta)
        case["linked"]["paths_changed_from_merge_to_first_release"] = sum(
            merge_tree.get(path) != tag_tree.get(path) for path,*_ in delta)
        case["linked"]["paths_losing_exact_landing_state_at_first_release"] = sum(
            merge_tree.get(path) == after and tag_tree.get(path) != after for path,_,after in map(images,delta))
        case["linked"]["paths_regaining_exact_landing_state_at_first_release"] = sum(
            merge_tree.get(path) != after and tag_tree.get(path) == after for path,_,after in map(images,delta))
        case["linked"].update(descendant_edits(h,row,linked))
        case["linked"]["divergent_path_replay"] = diverging_paths(h,oid,linked)
    elif eligible:
        case["earliest_eligible_promotion"] = path_state(delta,h.tree(eligible[0]["merge"]))
        case["earliest_eligible_promotions_first_release"] = path_state(delta,h.tree(eligible[0]["tag"]))
    case["ordinary_main_prs_with_all_exact_transitions"] = {
        label: sum(bool(delta) and delta <= diff for t,diff,_,_ in ordinary if (t + 999 < ms) == earlier)
        for label,earlier in (("before_recording",True),("at_or_after_recording",False))}
    ordinary_matches = [(t,diff,merge,tag) for t,diff,merge,tag in ordinary if t + 999 >= ms and delta and delta <= diff]
    if ordinary_matches:
        source = Counter()
        for t, diff, merge, tag in ordinary_matches:
            h.git("merge-base", "--is-ancestor", merge, tag)
            source["reachable_from_first_containing_release"] += 1
            source["whole_main_merge_delta_equals_landing_delta"] += delta == diff
            source["all_after_images_at_first_containing_release_tip"] += h.after_images(delta,tag)
            source["merged_before_first_eligible_promotion"] += bool(eligible) and t < eligible[0]["ms"]
        case["later_ordinary_merge_evidence"] = dict(sorted(source.items()))
    return case


def public_head_evidence(h, row, ms, ordinary, heads_by_merge):
    """Optional later public lookup; compare only against matches from the offline pass."""
    original = row["commit_oid"]
    delta = h.delta(original)
    results = []
    for merged_ms, main_diff, merge, tag in ordinary:
        if merged_ms + 999 < ms or not delta or not delta <= main_diff:
            continue
        head = heads_by_merge[merge]
        if not head:
            raise ValueError("Public head unavailable for an ordinary-PR match")
        results.append({"landing_equals_public_pr_head": original == head,
                        "landing_is_ancestor_of_public_pr_head": is_ancestor(h,original,head),
                        "landing_equals_main_merge": original == merge,
                        "head_has_same_complete_tree": h.tree(head) == h.tree(original),
                        "head_has_all_landing_after_images": h.after_images(delta,head),
                        "all_after_images_at_first_containing_release_tip": h.after_images(delta,tag)})
    return results


def run(args):
    read = lambda path: json.loads(path.read_text())
    public = read(HERE.parent / "dogfood-2026-12-02-events.json")
    ancestry = read(HERE.parent / "dogfood-2026-12-02-ancestry-v1.json")
    metadata = read(HERE / "public-promotions-v1.json")
    if {metadata["cutoff_utc"], ancestry["cutoff_utc"], public["snapshot_cutoff_utc"]} != {trace.audit.CUTOFF}:
        raise ValueError("Study cutoff mismatch")
    tags = sorted((trace.audit.utc_ms(r["published_at"]), ancestry["tag_commits"][r["tag"]]) for r in public["releases"])
    h = trace.History(args.repo)
    prs = promotions(h, metadata, ancestry)
    ordinary = ordinary_changes(h,public,ancestry,{p["pr"] for p in metadata["promotions"]})
    groups = {"unmatched": [], "partial": []}
    head_evidence = {}
    heads_by_merge = {}
    if args.verify_ordinary_heads:
        heads = read(HERE / "public-pr-heads-v1.json")
        ledger_bytes = (HERE.parent / "dogfood-2026-12-02-ancestry-v1.json").read_bytes()
        if hashlib.sha256(ledger_bytes).hexdigest() != heads["ancestry_ledger_sha256"]:
            raise ValueError("Public PR heads belong to another ancestry ledger")
        heads_by_merge = {r["sha"]: head for r, head in zip(ancestry["merged_prs"],
                          heads["heads_in_public_ancestry_ledger_order"], strict=True)}
    rows = list(earlier_checks(args.database, (args.registered_root or args.repo).resolve()))
    for ms, landing, check in rows:
        case = examine(h, ms, landing, check, prs, tags, ordinary)
        if case:
            group = "unmatched" if case["association"] == "unmatched" else "partial"
            case["case"] = group[0].upper() + str(len(groups[group]) + 1)
            groups[group].append(case)
            if args.verify_ordinary_heads and case.get("later_ordinary_merge_evidence"):
                head_evidence[case["case"]] = public_head_evidence(h,landing,ms,ordinary,heads_by_merge)
    if (len(rows),len(groups["unmatched"]),len(groups["partial"])) != (50,6,5):
        raise ValueError("Exception cohort differs from frozen pilot")
    if args.verify_ordinary_heads:
        return {"schema_version":1, "cutoff_utc":trace.audit.CUTOFF, "public_head_crosscheck":head_evidence}
    return {"schema_version":1, "cutoff_utc":trace.audit.CUTOFF, "cases":groups}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--registered-root",type=Path)
    parser.add_argument("--verify-ordinary-heads", action="store_true",
                        help="Emit a separate corroboration from the later public PR-head snapshot")
    print(json.dumps(run(parser.parse_args()),indent=2))
