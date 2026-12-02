#!/usr/bin/env python3
"""Recompute the frozen public LangSpan merge-to-release proxy from GitHub.

Read-only. Uses stdlib, optional GITHUB_TOKEN. No claims about production deployment
or which PR commits are contained in a given release artifact.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.github.com"
REPO = "Langspan/LangSpan.dev"
CUTOFF = "2026-12-02T21:28:42Z"
COHORTS = (
    ("early", "2026-11-25", "2026-11-28"),
    ("later", "2026-11-29", "2026-12-02"),
)


def stamp(value: str) -> dt.datetime:
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


def get(path: str, params: dict[str, str | int] | None = None) -> dict | list:
    query = "?" + urllib.parse.urlencode(params) if params else ""
    url = API + path + query
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "langspan-public-delivery-study",
               "X-GitHub-Api-Version": "2022-11-28"}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=25) as response:
        return json.load(response)


def releases_before(cutoff: dt.datetime) -> list[dict]:
    result = []
    for page in range(1, 50):
        batch = get(f"/repos/{REPO}/releases", {"per_page": 100, "page": page})
        if not isinstance(batch, list):
            raise ValueError("Unexpected releases response")
        for item in batch:
            if not item["draft"] and item.get("published_at") and stamp(item["published_at"]) <= cutoff:
                result.append(item)
        if len(batch) < 100:
            break
    return sorted(result, key=lambda x: x["created_at"])


def merged_prs(start: str, end: str, cutoff: dt.datetime) -> list[dict]:
    q = f"repo:{REPO} is:pr is:merged base:main merged:{start}..{end}"
    matches = []
    for page in range(1, 20):
        payload = get("/search/issues", {"q": q, "per_page": 100, "page": page})
        if not isinstance(payload, dict) or "items" not in payload:
            raise ValueError("Unexpected PR-search response")
        if payload.get("incomplete_results"):
            raise ValueError("GitHub returned incomplete PR search results")
        if payload.get("total_count", 0) > 1000:
            raise ValueError("GitHub search is capped at 1,000 results; split the date window")
        for item in payload["items"]:
            merged = item.get("pull_request", {}).get("merged_at")
            if merged and stamp(merged) <= cutoff:
                matches.append({"number": item["number"], "merged_at": merged})
        if len(payload["items"]) < 100:
            break
    return matches


def nearest_rank_p90(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[math.ceil(0.9 * len(ordered)) - 1]


def collect(cutoff: dt.datetime) -> dict:
    releases = releases_before(cutoff)
    results = []
    for name, start, end in COHORTS:
        prs = merged_prs(start, end, cutoff)
        durations = []
        unmatched = []
        for pr in prs:
            merged = stamp(pr["merged_at"])
            next_release = next((r for r in releases if stamp(r["created_at"]) > merged), None)
            if not next_release:
                unmatched.append(pr["number"])
                continue
            durations.append((stamp(next_release["published_at"]) - merged).total_seconds() / 60)
        cohort_releases = [
            r for r in releases
            if start <= r["published_at"][:10] <= end
        ]
        if not durations:
            raise ValueError(f"No matched releases for {name}")
        results.append({
            "id": name,
            "merged_prs_main": len(prs),
            "prs_with_subsequent_release": len(durations),
            "unmatched_pr_numbers": unmatched,
            "published_releases_in_window": len(cohort_releases),
            "median_merge_to_release_minutes": round(statistics.median(durations), 1),
            "p90_merge_to_release_minutes": round(nearest_rank_p90(durations), 1),
        })
    in_window = [
        r for r in releases
        if "2026-11-25" <= r["published_at"][:10] <= "2026-12-02"
    ]
    return {
        "repository": REPO, "snapshot_cutoff_utc": cutoff.isoformat().replace("+00:00", "Z"),
        "published_releases": len(in_window), "cohorts": results,
    }


def check(result: dict, expected: dict) -> None:
    if result["published_releases"] != expected["sample"]["published_releases"]:
        raise AssertionError("Published-release count differs from pinned snapshot")
    for observed, pin in zip(result["cohorts"], expected["cohorts"], strict=True):
        for field in ("id", "merged_prs_main", "prs_with_subsequent_release",
                      "published_releases_in_window", "median_merge_to_release_minutes",
                      "p90_merge_to_release_minutes"):
            if observed[field] != pin[field]:
                raise AssertionError(f"{observed['id']} {field}: {observed[field]} != {pin[field]}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path, help="Check against the frozen JSON evidence record")
    parser.add_argument("--cutoff", default=CUTOFF, help="UTC ISO 8601 snapshot cutoff (default is fixed)")
    args = parser.parse_args()
    try:
        result = collect(stamp(args.cutoff))
        if args.check:
            check(result, json.loads(args.check.read_text(encoding="utf-8")))
            result["check"] = "passed"
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, AssertionError, KeyError, urllib.error.URLError) as exc:
        print(f"Evidence collection failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
