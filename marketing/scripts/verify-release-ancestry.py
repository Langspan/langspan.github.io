#!/usr/bin/env python3
"""Audit the frozen dogfood study against GitHub PRs and public release tags.

Run from any directory with git and an authenticated gh CLI (or GH_TOKEN).
Only commit history is fetched, into a temporary bare Git repository.
"""

import json
import math
import re
import statistics
import subprocess
import tempfile
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
PREFIX = "dogfood-2026-12-02"
REPOSITORY = "Langspan/LangSpan.dev"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, text=True).stdout


def read(suffix):
    return json.loads((EVIDENCE / (PREFIX + suffix)).read_text())


def utc(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def by_id(rows, key):
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows), f"duplicate {key}")
    return result


def public_nodes(fields):
    query = '{repository(owner:"Langspan",name:"LangSpan.dev"){' + fields + '}}'
    return json.loads(run("gh", "api", "graphql", "-f", "query=" + query))["data"]["repository"]


def verify_releases(releases):
    # Dates are inputs to both the PR latency and the hypothetical-minute calculation.
    fields = " ".join(
        f'r{i}:release(tagName:{json.dumps(r["tag"])}){{tagName databaseId createdAt publishedAt isDraft}}'
        for i, r in enumerate(releases)
    )
    nodes = public_nodes(fields)
    for i, r in enumerate(releases):
        release = nodes[f"r{i}"]
        require(release and not release["isDraft"] and release["databaseId"] == r["release_id"]
                and release["tagName"] == r["tag"] and release["createdAt"] == r["created_at"]
                and release["publishedAt"] == r["published_at"], f"public release differs: {r['tag']}")


def verify_pull_requests(events, frozen):
    # Batched GraphQL requests resolve the PR numbers themselves. Object
    # existence in the Git repository alone cannot establish PR identity.
    numbers = sorted(events)
    for offset in range(0, len(numbers), 40):
        batch = numbers[offset:offset + 40]
        fields = " ".join(
            f"pr{n}:pullRequest(number:{n}){{number baseRefName mergedAt mergeCommit{{oid}}}}"
            for n in batch
        )
        nodes = public_nodes(fields)
        for n in batch:
            pr = nodes[f"pr{n}"]
            require(pr and pr["number"] == n and pr["baseRefName"] == "main"
                    and pr["mergedAt"] == events[n]["merged_at"]
                    and pr["mergeCommit"] and pr["mergeCommit"]["oid"] == frozen[n]["sha"],
                    f"public PR #{n} does not match frozen merge identity or time")


def first_tags(releases, tags, shas):
    first = {}
    with tempfile.TemporaryDirectory(prefix="langspan-tag-audit-") as directory:
        git = ("git", "-C", directory)
        run(*git, "init", "--bare", "--quiet")
        refs = []
        for tag in tags:
            require(re.fullmatch(r"v\d+\.\d+\.\d+", tag), f"unexpected tag {tag}")
            refs.append(f"refs/tags/{tag}:refs/tags/{tag}")
        run(*git, "fetch", "--quiet", "--no-tags", "--filter=tree:0",
            f"https://github.com/{REPOSITORY}.git", *refs)
        for release in releases:
            tag = release["tag"]
            sha = run(*git, "rev-parse", f"refs/tags/{tag}^{{commit}}").strip()
            require(sha == tags[tag], f"{tag} target differs from the public tag")
            for ancestor in run(*git, "rev-list", sha).splitlines():
                if ancestor in shas:
                    first.setdefault(ancestor, tag)
    return first


def quantiles(seconds):
    ordered = sorted(seconds)
    def minutes(value):
        return str((Decimal(str(value)) / 60).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    return [minutes(statistics.median(ordered)), minutes(ordered[math.ceil(.9 * len(ordered)) - 1])]


def main():
    events, ledger, summary = read("-events.json"), read("-ancestry-v1.json"), read(".json")
    cutoff = utc(events["snapshot_cutoff_utc"])
    require(utc(ledger["cutoff_utc"]) == cutoff == utc(summary["snapshot_cutoff_utc"]),
            "mismatched snapshot cutoff")
    prs, frozen = by_id(events["merged_prs"], "number"), by_id(ledger["merged_prs"], "pr")
    tags = ledger["tag_commits"]
    releases = sorted(events["releases"], key=lambda r: utc(r["published_at"]))
    require(prs.keys() == frozen.keys() and len(prs) == 442, "PR ledger coverage")
    require(by_id(releases, "tag").keys() == tags.keys() and len(tags) == 53, "tag coverage")
    require(all(utc(r["published_at"]) <= cutoff for r in releases), "release after cutoff")
    verify_releases(releases)
    verify_pull_requests(prs, frozen)
    first = first_tags(releases, tags, {r["sha"] for r in frozen.values()})
    published = {r["tag"]: utc(r["published_at"]) for r in releases}
    created = sorted((utc(r["created_at"]), r["tag"]) for r in releases)

    def proxy(at):
        return next((tag for when, tag in created if when > at), None)

    # Each quantile pair is the median and nearest-rank p90, in minutes.
    expected = {
        "early": (338, 25, ["159.3", "514.2"], 5760, 0, ["224.8", "869.4"]),
        "later": (104, 36, ["30.4", "174.6"], 5594, 15, ["112.0", "290.6"]),
    }
    results = {}
    examined = set()
    for cohort in summary["cohorts"]:
        name = cohort["id"]
        start = utc(cohort["merged_utc_from"])
        end = min(utc(cohort["merged_utc_through"]), cutoff)
        elapsed, changed = [], 0
        for n, pr in prs.items():
            at = utc(pr["merged_at"])
            if not start <= at <= end:
                continue
            row = frozen[n]
            tag = first.get(row["sha"])
            require(tag and tag == row["ancestry"], f"first containing tag for #{n}")
            require(n not in examined and row["cohort"] == pr["cohort"] == name, f"cohort for #{n}")
            examined.add(n)
            proxy_tag = proxy(at)
            require(proxy_tag == row["proxy"] == pr.get("next_release_tag"), f"proxy for #{n}")
            seconds = int((published[tag] - at).total_seconds())
            require(seconds >= 0 and math.isclose(seconds / 60, row["minutes"], rel_tol=0,
                                                  abs_tol=1e-8), f"elapsed time for #{n}")
            elapsed.append(seconds)
            changed += tag != proxy_tag
        cadence, missing = [], 0
        at = start
        while at <= end:
            tag = proxy(at)
            if tag:
                cadence.append(int((published[tag] - at).total_seconds()))
            else:
                missing += 1
            at += timedelta(minutes=1)
        observed = (len(elapsed), changed, quantiles(elapsed), len(cadence), missing, quantiles(cadence))
        require(observed == expected[name], f"{name} summary differs: {observed}")
        results[name] = dict(prs=len(elapsed), reassigned=changed, ancestry_p50_p90_minutes=quantiles(elapsed),
                             cadence_matched=len(cadence), cadence_unmatched=missing,
                             cadence_p50_p90_minutes=quantiles(cadence))
    require(examined == prs.keys() and results.keys() == expected.keys(), "incomplete cohort coverage")
    print(json.dumps({"verified_public_tags": len(tags), "cohorts": results}, indent=2))


if __name__ == "__main__":
    main()
