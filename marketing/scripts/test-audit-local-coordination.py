"""An offline audit fixture with a real Git tree, an uncheckpointed WAL and two workspaces."""
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("audit-local-coordination.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class LocalAuditTest(unittest.TestCase):
    def test_scoped_joins_and_output_privacy(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary).resolve()
            def git(*args):
                return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()

            git("init", "-q")
            git("-c", "user.name=test", "-c", "user.email=test@example.invalid",
                "commit", "--allow-empty", "-qm", "fixture")
            commit, tree = git("rev-parse", "HEAD"), git("rev-parse", "HEAD^{tree}")
            path = repo / "private-audit.sqlite"
            with sqlite3.connect(path) as db:
                db.executescript("""
                    PRAGMA journal_mode=WAL;
                    PRAGMA wal_autocheckpoint=0;
                    CREATE TABLE events(seq INTEGER PRIMARY KEY, recorded_at_ms INTEGER, event_json TEXT);
                    CREATE TABLE snapshots(seq INTEGER);
                    CREATE TABLE chain_gaps(seq INTEGER);
                """)
                ms = audit.MIGRATION_MS + 1000

                def put(event_type, at=ms, **fields):
                    db.execute("INSERT INTO events(recorded_at_ms,event_json) VALUES (?,?)",
                               (at, json.dumps({"type": event_type, **fields})))

                workspace = "private-project"
                sess = dict(session_id="private-session", workspace_id=workspace)
                check = dict(workspace_id=workspace, name="private-check", command="private-command",
                             tree_oid=tree, inputs=[commit])
                stop = dict(**sess, generation=7, kind="conflict", paths=["private-file"])
                put("workspace_registered", workspace=dict(workspace_id=workspace, root=str(repo)))
                put("workspace_git_observed", git=dict(workspace_id=workspace, repository_id="private-repo"))
                put("session_registered", at=audit.MIGRATION_MS, session=sess)
                put("session_registered", session=dict(session_id="other", workspace_id="foreign"))
                put("write_refused", at_ms=50, **stop)
                put("refusal_settled", refused_at_ms=50, outcome="moved_on", **stop)
                put("check_recorded", check=dict(**check, check_id="a", result={"type": "failed"}))
                put("check_recorded", check=dict(**check, check_id="b", result={"type": "passed"}))
                landing = dict(workspace_id=workspace, commit_oid=commit, tree_oid=tree, check_id="b")
                put("landed", landing=dict(**landing, inputs=[commit]))
                put("landed", landing=dict(**landing, inputs=[]))
                put("private-future-event")
                put("session_registered", at=audit.utc_ms(audit.CUTOFF) + 1, session=sess)
                db.commit()
                result = audit.audit(path, repo, {"cutoff_utc": audit.CUTOFF, "tag_commits": {"v1": commit}})

            self.assertNotIn("private-", json.dumps(result))
            coverage = result["snapshot_coverage"]
            self.assertEqual(coverage["all_workspace_events_by_type"]["other"], 1)
            self.assertEqual(coverage["all_workspace_rows_in_recording_window"], 11)
            observed = result["repository_after_migration_timestamp"]
            self.assertEqual(observed["distinct_registered_session_ids"], 0)
            self.assertEqual(result["repository_including_migration_rows"]["distinct_registered_session_ids"], 1)
            self.assertEqual(observed["landings"]["with_locally_verified_commit_tree_pair"], 2)
            self.assertEqual(observed["landings"]["with_unique_prior_check_id"], 2)
            self.assertEqual(observed["landings"]["with_exact_passed_check_and_published_commit"], 1)
            self.assertEqual(observed["landings"]["with_exact_passed_check_and_published_tree"], 1)
            self.assertEqual(observed["refusal_settlement"]["distinct_refusals_matched"], 1)
            self.assertEqual(observed["failed_check_followup"]["with_later_pass_same_tree_too"], 1)


if __name__ == "__main__":
    unittest.main()
