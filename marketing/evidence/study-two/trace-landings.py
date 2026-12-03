"""Aggregate recorded landings against public promotion declarations and immutable Git trees."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("local_audit", HERE.parents[1] / "scripts/audit-local-coordination.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
ZERO = b"000000"
TIERS = ("declared_landing_commit", "declared_change_exact_delta", "promotion_contains_exact_delta",
         "declared_change_stable_patch", "all_input_commits_declared")


class History:
    def __init__(self, repo):
        self.repo = repo

    def git(self, *args, data=None):
        return subprocess.run(["git", "--no-replace-objects", "--literal-pathspecs", "-C", str(self.repo), *args],
                              input=data, capture_output=True, check=True).stdout

    @lru_cache(None)
    def resolve(self, prefix):
        hits = self.git("rev-parse", "--disambiguate=" + prefix).splitlines()
        if len(hits) == 1 and self.git("cat-file", "-t", hits[0]).strip() == b"commit":
            return hits[0].decode()
        return None

    @lru_cache(None)
    def parents(self, oid):
        return self.git("show", "-s", "--format=%P", oid).decode().split()

    @lru_cache(None)
    def delta(self, oid):
        """A first-parent diff, including modes, bytes and literal paths. Renames are delete/add."""
        parents = self.parents(oid)
        if not parents:
            return frozenset()
        raw = self.git("diff-tree", "-r", "--raw", "--no-abbrev", "--no-renames",
                       "--no-commit-id", "-z", parents[0], oid).split(b"\0")
        return frozenset((path, *header[1:].split()[:4]) for header, path in zip(raw[::2], raw[1::2]))

    @lru_cache(None)
    def patch(self, oid):
        if len(self.parents(oid)) != 1 or not self.delta(oid):
            return None
        patch = self.git("diff", "--binary", "--full-index", "--no-renames", "--no-textconv",
                         "--no-ext-diff", self.parents(oid)[0], oid)
        row = self.git("patch-id", "--stable", data=patch).split()
        return row[0] if row else None

    @lru_cache(None)
    def tree(self, oid):
        files = {}
        for entry in self.git("ls-tree", "-r", "-z", oid).split(b"\0"):
            if entry:
                meta, path = entry.split(b"\t", 1)
                mode, _, blob = meta.split()
                files[path] = mode, blob
        return files

    def after_images(self, delta, commit):
        files = self.tree(commit)
        return bool(delta) and all(
            (path not in files if mode == ZERO else files.get(path) == (mode, blob))
            for path, _, mode, _, blob in delta)


def landings(database, root):
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        ev = [(seq, ms, json.loads(raw)) for seq, ms, raw in audit.rows(db)]
    checks = defaultdict(list)
    landings = []
    for _, ms, kind, row in audit.scoped(ev, root, audit.scope(root, ev)):
        if kind == "check_recorded":
            checks[row["workspace_id"], row["check_id"]].append(row)
        elif kind == "landed":
            prior = checks[row["workspace_id"], row["check_id"]]
            matched = (len(prior) == 1 and prior[0]["result"]["type"] == "passed"
                       and prior[0]["tree_oid"] == row["tree_oid"] and prior[0]["inputs"] == row["inputs"])
            landings.append((ms, dict(row, exact_passed_check=matched)))
    return landings


def classify(matches):
    for tier in TIERS:
        if matches[tier]:
            return tier, sorted(matches[tier])
    return "unmatched", []


def study(history, rows, metadata, ledger):
    if metadata["cutoff_utc"] != audit.CUTOFF or ledger["cutoff_utc"] != audit.CUTOFF:
        raise ValueError("Ledger cutoff mismatch")
    if history.git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("Full Git history is required")
    pr_ancestry = {r["pr"]: r for r in ledger["merged_prs"]}
    promotions = {}
    resolved = Counter()
    for row in metadata["promotions"]:
        number, merge = row["pr"], row["merge"]
        if pr_ancestry[number]["sha"] != merge:
            raise ValueError("Public merge identity mismatch")
        tag = ledger["tag_commits"][pr_ancestry[number]["ancestry"]]
        history.git("merge-base", "--is-ancestor", merge, tag)
        listed = set()
        for prefix in row["listed_commit_prefixes"]:
            oid = history.resolve(prefix)
            resolved["listed_prefixes"] += 1
            if oid:
                listed.add(oid)
                resolved["uniquely_resolved"] += 1
        deltas = {history.delta(oid) for oid in listed if len(history.parents(oid)) == 1}
        patches = {history.patch(oid) for oid in listed if len(history.parents(oid)) == 1}
        promotions[number] = (audit.utc_ms(row["merged_at"]), merge, tag, listed, deltas, patches)
    totals = Counter()
    support = Counter()
    classifications = Counter()
    distribution = Counter()
    unmatched = Counter()
    latest_merge = max(v[0] for v in promotions.values())
    for recorded_ms, landing in rows:
        oid = landing["commit_oid"]
        inputs = set(landing["inputs"])
        delta = history.delta(oid)
        patch = history.patch(oid)
        totals["landings"] += 1
        totals["exact_prior_passed_check"] += landing["exact_passed_check"]
        totals["single_parent_landings"] += len(history.parents(oid)) == 1
        totals["landings_with_nonempty_delta"] += bool(delta)
        matches = defaultdict(set)
        for pr, (merged_ms, merge, tag, listed, declared_deltas, patches) in promotions.items():
            if merged_ms + 999 < recorded_ms:
                continue
            if oid in listed:
                matches["declared_landing_commit"].add(pr)
            if delta and delta in declared_deltas:
                matches["declared_change_exact_delta"].add(pr)
            if delta and delta <= history.delta(merge):
                matches["promotion_contains_exact_delta"].add(pr)
            if patch and patch in patches:
                matches["declared_change_stable_patch"].add(pr)
            if inputs and inputs <= listed:
                matches["all_input_commits_declared"].add(pr)
        for name in TIERS:
            support[name] += bool(matches[name])
        tier, candidates = classify(matches)
        if not candidates:
            classifications["unmatched"] += 1
            if recorded_ms > latest_merge + 999:
                unmatched["recorded_after_last_observed_promotion"] += 1
            else:
                unmatched["had_at_least_one_later_promotion"] += 1
                targets = [(merge, tag) for ms, merge, tag, *_ in promotions.values()
                           if ms + 999 >= recorded_ms]
                if any(history.after_images(delta, m) for m, _ in targets):
                    unmatched["all_after_images_at_a_later_merge_without_identity_link"] += 1
                if any(history.after_images(delta, t) for _, t in targets):
                    unmatched["all_after_images_at_a_later_first_release_without_identity_link"] += 1
            continue
        if len(candidates) > 1:
            classifications["ambiguous_at_highest_tier"] += 1
            continue
        classifications[tier] += 1
        pr = candidates[0]
        _, merge, tag, *_ = promotions[pr]
        distribution[pr] += 1
        totals["unique_promotion_in_first_containing_release"] += 1
        if history.after_images(delta, merge):
            totals["unique_promotion_with_all_landing_after_images_at_merge"] += 1
        if history.after_images(delta, tag):
            totals["unique_promotion_with_all_landing_after_images_at_first_release_tip"] += 1
        if history.after_images(delta, merge) and history.after_images(delta, tag):
            totals["unique_promotion_with_all_landing_after_images_at_both"] += 1
            totals["exact_prior_passed_check_and_unique_link_and_all_after_images_at_both"] += landing["exact_passed_check"]
        totals["unique_promotion_with_exact_prior_passed_check"] += landing["exact_passed_check"]
        if delta and delta <= history.delta(merge):
            totals["unique_promotion_with_all_exact_transitions_in_main_delta"] += 1
    return {"schema_version": 1, "cutoff_utc": audit.CUTOFF, "promotion_prs": len(promotions),
            "release_tags": len(ledger["tag_commits"]), "public_list_rows": dict(resolved),
            "counts": dict(sorted(totals.items())), "overlapping_evidence": dict(support),
            "exclusive_highest_tier": {k: classifications[k] for k in (*TIERS, "ambiguous_at_highest_tier", "unmatched")},
            "unmatched_diagnostics": dict(sorted(unmatched.items())),
            "unique_links_by_public_promotion": {str(k): v for k, v in sorted(distribution.items())}}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database", type=Path, required=True)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--registered-root", type=Path)
    args = p.parse_args()
    meta = json.loads((HERE / "public-promotions-v1.json").read_text())
    ledger = json.loads((HERE.parent / "dogfood-2026-12-02-ancestry-v1.json").read_text())
    print(json.dumps(study(History(args.repo), landings(args.database, (args.registered_root or args.repo).resolve()),
                           meta, ledger), indent=2))
