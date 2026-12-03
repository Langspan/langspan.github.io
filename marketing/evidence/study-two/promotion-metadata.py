"""Freeze public promotion inputs for the pilot, excluding prose, names and paths."""
import concurrent.futures
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
REPO = "Langspan/LangSpan.dev"
BODY_ROW = re.compile(r"^(?:[ \t]+|[-*][ \t]+)`?([0-9a-f]{7,40})\b`?[ \t]+", re.M)


def get(row):
    number = int(re.search(r"\(#(\d+)\)$", row["subject"])[1])
    fields = "state,baseRefName,headRefOid,mergeCommit,mergedAt,body"
    pr = json.loads(subprocess.check_output(["gh", "pr", "view", str(number), "-R", REPO, "--json", fields]))
    if pr["state"] != "MERGED" or pr["baseRefName"] != "main" or pr["mergeCommit"]["oid"] != row["sha"]:
        raise ValueError("Promotion metadata and frozen merge disagree")
    return {"pr": number, "merge": row["sha"], "merged_at": pr["mergedAt"], "head": pr["headRefOid"],
            "reported_changes": row["reported_changes"], "listed_commit_prefixes": BODY_ROW.findall(pr["body"]),
            "previous_head_unplaced_warning": "previous promotion's head could not be placed" in pr["body"]}


if __name__ == "__main__":
    events = json.loads((HERE.parent / "dogfood-2026-12-02-events.json").read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        promotions = list(pool.map(get, events["promotion_commits"]))
    print(json.dumps({"schema_version": 1, "cutoff_utc": events["snapshot_cutoff_utc"],
                      "promotions": promotions}, indent=2))
