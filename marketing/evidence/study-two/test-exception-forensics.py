"""Check the forensic path classifications against synthetic before and after images."""
import importlib.util
from pathlib import Path
import unittest
import subprocess
import tempfile

spec = importlib.util.spec_from_file_location("forensics", Path(__file__).with_name("exception-forensics.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class PathStates(unittest.TestCase):
    def test_state_categories_do_not_export_paths_and_account_for_deletions(self):
        mode, xmode, zero = b"100644", b"100755", audit.trace.ZERO
        old_blob, new_blob, other = b"old", b"new", b"other"
        changes = [(b"private-added",zero,mode,b"0",new_blob),
                   (b"private-modified",mode,mode,old_blob,new_blob),
                   (b"private-deleted",mode,zero,old_blob,b"0")]
        self.assertEqual(audit.path_state(changes,{}),
                         {"added_path_absent":1, "modified_path_absent":1, "exact_after":1})
        first = {b"private-added":(xmode,new_blob), b"private-modified":(mode,old_blob),
                 b"private-deleted":(mode,old_blob)}
        self.assertEqual(audit.path_state(changes,first),
                         {"mode_only_difference":1, "exact_before":1, "deleted_path_at_before":1})
        second = {b"private-added":(mode,new_blob), b"private-modified":(mode,other),
                  b"private-deleted":(mode,other)}
        self.assertEqual(audit.path_state(changes,second),
                         {"exact_after":1, "different_blob_at_path":1, "deleted_path_present_other":1})

    def test_three_way_replay_matches_independent_edit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample"
            def git(*args):
                return subprocess.check_output(["git", "-C", directory, *args], text=True).strip()
            git("init", "-q")
            git("config", "user.name", "fixture")
            git("config", "user.email", "fixture@example.invalid")
            base_text = "one\ntwo\nthree\nfour\nfive\n"
            path.write_text(base_text)
            git("add", "sample")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")
            path.write_text(base_text.replace("one", "landing"))
            git("commit", "-qam", "land")
            landing = git("rev-parse", "HEAD")
            git("checkout", "-q", "-b", "main-changes", base)
            path.write_text(base_text.replace("five", "main"))
            git("commit", "-qam", "independent")
            path.write_text(base_text.replace("one", "landing").replace("five", "main"))
            git("commit", "-qam", "promotion")
            head = git("rev-parse", "HEAD")
            h = audit.trace.History(Path(directory))
            replay = audit.diverging_paths(h, landing, {"merge": head})
            self.assertEqual(replay["replay_bytes_equal_merge_blob"], 1)
            self.assertEqual(replay["unchanged_from_main_parent"], 0)
            public = {"merged_prs":[{"number":1, "merged_at":audit.trace.audit.CUTOFF}]}
            ledger = {"merged_prs":[{"pr":1, "sha":head, "ancestry":"v1"}], "tag_commits":{"v1":head}}
            changes = audit.ordinary_changes(h, public, ledger, set())
            self.assertEqual(changes[0][1], h.delta(head))


if __name__ == "__main__":
    unittest.main()
