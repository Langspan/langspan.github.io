"""Collect a later public head for every PR in the cohort, without any local event data."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def collect():
    ledger_bytes = (HERE.parent / "dogfood-2026-12-02-ancestry-v1.json").read_bytes()
    ledger = json.loads(ledger_bytes)
    public = json.loads((HERE.parent / "dogfood-2026-12-02-events.json").read_text())
    times = {p["number"]: p["merged_at"] for p in public["merged_prs"]}
    cohort = ledger["merged_prs"]
    heads = []
    for offset in range(0, len(cohort), 30):
        batch = cohort[offset:offset+30]
        fields = " ".join(f"p{r['pr']}:pullRequest(number:{r['pr']}){{headRefOid mergedAt mergeCommit{{oid}}}}"
                          for r in batch)
        query = 'query {repository(owner:"Langspan",name:"LangSpan.dev"){' + fields + '}}'
        data = json.loads(subprocess.check_output(["gh","api","graphql","-f","query=" + query]))
        for r in batch:
            pr = data["data"]["repository"][f"p{r['pr']}"]
            if pr["mergeCommit"]["oid"] != r["sha"] or pr["mergedAt"] != times[r["pr"]]:
                raise ValueError("Later public metadata disagrees with frozen merge identity or time")
            heads.append(pr["headRefOid"])
    return {"schema_version":1, "source":"GitHub pullRequest.headRefOid",
            "retrieved_on_utc":datetime.now(timezone.utc).date().isoformat(),
            "ancestry_ledger_sha256":hashlib.sha256(ledger_bytes).hexdigest(),
            "heads_in_public_ancestry_ledger_order":heads}


if __name__ == "__main__":
    print(json.dumps(collect(),indent=2))
