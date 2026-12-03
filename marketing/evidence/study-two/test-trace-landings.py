"""Exercise explicit provenance and competing change matches against a small Git history."""
from collections import defaultdict
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("trace", Path(__file__).with_name("trace-landings.py"))
trace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trace)


class TraceTests(unittest.TestCase):
    def test_commits_trees_and_ambiguity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.check_output(["git", "-C", directory, *args], text=True).strip()

            git("init", "-q")
            git("config", "user.name", "fixture")
            git("config", "user.email", "fixture@example.invalid")
            (root / "obsolete").write_text("delete me\n")
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")
            (root / "new").write_text("first\n")
            (root / "obsolete").unlink()
            git("add", "-A")
            git("commit", "-qm", "land")
            landed = git("rev-parse", "HEAD")
            git("checkout", "-q", "-b", "promotion", base)
            (root / "other").write_text("unrelated\n")
            git("add", ".")
            git("commit", "-qm", "independent")
            git("cherry-pick", landed)
            picked = git("rev-parse", "HEAD")
            (root / "new").write_text("changed after promotion\n")
            git("commit", "-qam", "release")
            tag = git("rev-parse", "HEAD")

            h = trace.History(root)
            self.assertNotEqual(landed, picked)
            self.assertEqual(h.delta(landed), h.delta(picked))
            self.assertEqual(h.patch(landed), h.patch(picked))
            self.assertTrue(h.after_images(h.delta(landed), picked))
            self.assertFalse(h.after_images(h.delta(landed), tag))
            row = {"pr": 1, "merge": picked, "merged_at": trace.audit.CUTOFF,
                   "listed_commit_prefixes": [picked[:10]]}
            local = [(trace.audit.MIGRATION_MS + 1, {"commit_oid": landed, "inputs": [],
                                                      "exact_passed_check": True})]
            def run(promotions):
                return trace.study(h, local, {"cutoff_utc": trace.audit.CUTOFF, "promotions": promotions},
                                   {"cutoff_utc": trace.audit.CUTOFF, "tag_commits": {"v1": tag},
                                    "merged_prs": [{"pr": p["pr"], "sha": picked, "ancestry": "v1"}
                                                   for p in promotions]})
            result = run([row])
            self.assertEqual(result["exclusive_highest_tier"]["declared_change_exact_delta"], 1)
            self.assertEqual(result["counts"]["unique_promotion_with_all_landing_after_images_at_merge"], 1)
            self.assertEqual(result["counts"].get("unique_promotion_with_all_landing_after_images_at_first_release_tip", 0), 0)
            repeated = run([row, dict(row, pr=2)])
            self.assertEqual(repeated["exclusive_highest_tier"]["ambiguous_at_highest_tier"], 1)
            self.assertEqual(repeated["unique_links_by_public_promotion"], {})
            self.assertEqual(trace.classify(defaultdict(set)), ("unmatched", []))


if __name__ == "__main__":
    unittest.main()
