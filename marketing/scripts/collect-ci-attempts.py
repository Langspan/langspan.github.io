#!/usr/bin/env python3
"""Collect or validate the first delivery study's public Rust workflow attempts."""

import argparse
import json
import math
import statistics
import subprocess
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
ORIGINAL = EVIDENCE / "dogfood-2026-12-02.json"
WORKFLOW = 430516482
REPO = "Langspan/LangSpan.dev"
PREFIX = f"repos/{REPO}/actions/"
ATTEMPT_FIELDS = ("run_attempt", "status", "conclusion", "run_started_at", "updated_at")
JOB_FIELDS = ("id", "name", "status", "conclusion", "created_at", "started_at", "completed_at")


def get(endpoint, optional=False):
    for retry in range(3):
        process = subprocess.run(["gh", "api", PREFIX + endpoint], capture_output=True, text=True)
        if not process.returncode:
            return json.loads(process.stdout)
        if optional and any(f"HTTP {code}" in process.stderr for code in (404, 410)):
            return None
        if not any(f"HTTP {code}" in process.stderr for code in (500, 502, 503, 504)) or retry == 2:
            raise RuntimeError(process.stderr.strip())
        time.sleep(2 ** retry)


def pages(endpoint, field, filters=None, optional=False):
    rows = []
    for page in range(1, 100):
        query = urlencode(dict(filters or {}, per_page=100, page=page))
        result = get(endpoint + "?" + query, optional)
        if result is None:
            return None
        batch = result[field]
        rows.extend(batch)
        if len(batch) < 100:
            if len(rows) != result["total_count"]:
                raise ValueError(f"partial result from {endpoint}")
            return rows
    raise ValueError(f"too many pages at {endpoint}")


def select(row, fields):
    return {key: row[key] for key in fields}


def collect(original):
    cutoff = original["snapshot_cutoff_utc"]
    runs = []
    for day in original["daily_records"]:
        date = day["date_utc"]
        rows = pages(f"workflows/{WORKFLOW}/runs", "workflow_runs",
                     {"branch": "main", "event": "push", "created": date})
        for row in rows:
            if row["created_at"] > cutoff:
                continue
            if (row["workflow_id"], row["name"], row["head_branch"], row["event"],
                    row["created_at"][:10]) != (WORKFLOW, "Rust checks", "main", "push", date):
                raise ValueError(f"unexpected run in filtered response: {row['id']}")
            run = select(row, ("id", "head_sha", "created_at", "run_number", "run_attempt"))
            run["attempts"] = []
            for number in range(1, row["run_attempt"] + 1):
                endpoint = f"runs/{row['id']}/attempts/{number}"
                # The list response holds the latest attempt. Fetch each older attempt by number.
                version = row if number == row["run_attempt"] else get(endpoint, optional=True)
                if version is not None and (version["id"], version["run_attempt"]) != (row["id"], number):
                    raise ValueError(f"unexpected run attempt at {endpoint}")
                jobs = pages(endpoint + "/jobs", "jobs", optional=True)
                if jobs is not None and any((job["run_id"], job["run_attempt"]) != (row["id"], number)
                                            for job in jobs):
                    raise ValueError(f"unexpected job at {endpoint}")
                run["attempts"].append({
                    "number": number, "metadata": select(version, ATTEMPT_FIELDS) if version else None,
                    "jobs": ([select(job, JOB_FIELDS) for job in sorted(jobs, key=lambda j: j["id"])]
                             if jobs is not None else None),
                })
            runs.append(run)
    return {
        "schema_version": 1, "repository": REPO, "workflow_id": WORKFLOW,
        "workflow_path": ".github/workflows/check.yml", "workflow_name": "Rust checks",
        "branch": "main", "event": "push", "cutoff_utc": cutoff,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "runs": sorted(runs, key=lambda r: (r["created_at"], r["id"])),
    }


def seconds(start, end):
    return int((datetime.fromisoformat(end.replace("Z", "+00:00")) -
                datetime.fromisoformat(start.replace("Z", "+00:00"))).total_seconds())


def distribution(values):
    ordered = sorted(values)
    return {"n": len(ordered), "median_seconds": statistics.median(ordered) if ordered else None,
            "nearest_rank_p90_seconds": ordered[math.ceil(.9 * len(ordered)) - 1] if ordered else None}


def summarize(data, original):
    cutoff = data["cutoff_utc"]
    runs = data["runs"]
    if (cutoff != original["snapshot_cutoff_utc"] or len({r["id"] for r in runs}) != len(runs)
            or any(r["created_at"] > cutoff for r in runs)):
        raise ValueError("invalid run coverage or cutoff")
    job_ids = set()
    for run in runs:
        for attempt in run["attempts"]:
            meta = attempt["metadata"]
            if meta and meta["run_attempt"] != attempt["number"]:
                raise ValueError(f"attempt metadata differs for {run['id']}")
            for job in attempt["jobs"] or []:
                if job["id"] in job_ids:
                    raise ValueError(f"duplicate job ID {job['id']}")
                job_ids.add(job["id"])
    daily = {}
    for d in original["daily_records"]:
        day = d["date_utc"]
        current, eventual = Counter(), Counter()
        boundary = []
        subset = [r for r in runs if r["created_at"][:10] == day]
        for r in subset:
            attempts = r["attempts"]
            if [a["number"] for a in attempts] != list(range(1, r["run_attempt"] + 1)):
                raise ValueError(f"missing attempt slot for {r['id']}")
            # Count a conclusion only when the latest attempt started by cutoff and its
            # publicly visible completed metadata already existed at that time. A later
            # rerun does not replace the earlier attempt in this calculation.
            latest = attempts[-1]["metadata"]
            eventual[(latest and latest["conclusion"]) or "unknown"] += 1
            candidates = []
            for a in attempts:
                meta = a["metadata"]
                if meta is None or meta["run_started_at"] is None or meta["run_started_at"] <= cutoff:
                    candidates.append(a)
            attempt = candidates[-1] if candidates else None
            meta = attempt["metadata"] if attempt else None
            if meta and meta["status"] == "completed" and meta["updated_at"] <= cutoff:
                current[meta["conclusion"]] += 1
            else:
                jobs = (attempt or {}).get("jobs") or []
                later = [j["id"] for j in jobs if j["completed_at"] and j["completed_at"] > cutoff]
                state = ("unfinished_at_cutoff" if meta and meta["run_started_at"]
                         and meta["run_started_at"] <= cutoff and later else "unknown_at_cutoff")
                current[state] += 1
                boundary.append({"run_id": r["id"], "attempt": attempt["number"] if attempt else None,
                                 "classification": state, "jobs_completed_after_cutoff": later})
        daily[day] = {"runs": len(subset), "observed_by_cutoff": dict(current),
                      "eventual_latest_outcomes": dict(eventual), "boundary_cases": boundary,
                      "original_counts": d["rust_checks_main_push"]}
    if sum(d["runs"] for d in daily.values()) != len(runs):
        raise ValueError("runs outside original window")
    cohorts = {}
    for c in original["cohorts"]:
        start, end = c["merged_utc_from"][:10], c["merged_utc_through"][:10]
        selected = [r for r in runs if start <= r["created_at"][:10] <= end]
        by_cutoff, eventual = Counter(), Counter()
        for day, d in daily.items():
            if start <= day <= end:
                by_cutoff.update(d["observed_by_cutoff"])
                eventual.update(d["eventual_latest_outcomes"])
        first_wait, job_wait, executed_wait = [], [], []
        counters, attempt_outcomes = Counter(), Counter()
        for r in selected:
            for a in r["attempts"]:
                meta, jobs = a["metadata"], a["jobs"]
                counters["attempt_slots"] += 1
                attempt_outcomes[(meta and meta["conclusion"]) or "unknown"] += 1
                if meta is None:
                    counters["missing_attempt_metadata"] += 1
                elif meta["run_started_at"] and meta["run_started_at"] <= cutoff and a["number"] == 1:
                    first_wait.append(seconds(r["created_at"], meta["run_started_at"]))
                if jobs is None:
                    counters["missing_job_lists"] += 1
                    continue
                counters["jobs_returned"] += len(jobs)
                if not jobs:
                    counters["empty_job_lists"] += 1
                for j in jobs:
                    if j["created_at"] and j["started_at"] and j["started_at"] <= cutoff:
                        gap = seconds(j["created_at"], j["started_at"])
                        if gap >= 0:
                            job_wait.append(gap)
                            if j["conclusion"] in ("success", "failure"):
                                executed_wait.append(gap)
                        else:
                            counters["job_start_before_creation"] += 1
        cohorts[c["id"]] = {
            "runs": len(selected), "rerun_runs": sum(r["run_attempt"] > 1 for r in selected),
            "public_history_counts": dict(counters), "all_attempt_outcomes_at_retrieval": dict(attempt_outcomes), "run_outcomes_by_cutoff": dict(by_cutoff),
            "eventual_latest_outcomes": dict(eventual),
            "eventual_failure_fraction": [eventual["failure"], eventual["failure"] + eventual["success"]],
            "included_failure_fraction": [by_cutoff["failure"], by_cutoff["failure"] + by_cutoff["success"]],
            "run_creation_to_first_attempt_start": distribution(first_wait),
            "job_creation_to_reported_start": distribution(job_wait),
            "job_creation_to_start_eventual_success_or_failure": distribution(executed_wait),
        }
    return {"daily": daily, "cohorts": cohorts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path, help="write a new live collection")
    group.add_argument("--check", type=Path, help="verify the frozen summary offline")
    args = parser.parse_args()
    original = json.loads(ORIGINAL.read_text())
    if args.output:
        data = collect(original)
        data["summary"] = summarize(data, original)
        with args.output.open("x") as output:
            json.dump(data, output, indent=2)
            output.write("\n")
    else:
        data = json.loads(args.check.read_text())
        if data["summary"] != summarize(data, original):
            raise ValueError("summary differs from the retained run, attempt or job rows")
    print(json.dumps(data["summary"]["cohorts"], indent=2))


if __name__ == "__main__":
    main()
