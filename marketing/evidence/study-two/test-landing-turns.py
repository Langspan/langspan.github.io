"""Counterexamples to linking turns by commit or timestamp alone."""
import runpy
import unittest
from pathlib import Path

summarize = runpy.run_path(str(Path(__file__).with_name("landing-turns.py")))["summarize"]


class TestTurnEvidence(unittest.TestCase):
    def test_only_enclosing_turn_and_matching_queue_generation_count(self):
        base = {"workspace_id": "w", "onto": "branch"}
        ticket = {**base, "ticket": "ticket", "joined_ms": 1}
        turn = {**base, "turn_id": "ticket", "generation": 2, "taken_ms": 30, "session_id": "actor"}
        landing = {**base, "commit_oid": "candidate"}
        attempt = {"commit_oid": "candidate", "target_oid": "target", "result": {"type": "landed"}}
        end = {**base, "turn_id": "ticket", "attempts": [attempt]}
        rows = [
            ("session_registered", {**base, "session_id": "actor"}),
            ("turn_queue_joined", {"waiter": {**ticket, "generation": 1}}),
            ("landed", landing),  # Same commit, observed before acquisition.
            ("turn_queue_joined", {"waiter": {**ticket, "generation": 2, "joined_ms": 20}}),
            ("turn_taken", {"turn": turn}),
            ("landed", {**landing, "onto": "other"}),
            ("landed", landing),
            ("turn_released", end),
            ("landed", landing),  # Same commit, observed after release.
        ]
        summary = summarize((seq, 0, kind, event) for seq, (kind, event) in enumerate(rows))
        self.assertEqual(summary["landing_records"], 4)
        self.assertEqual(summary["landing_links"]["one_enclosing_successful_turn"], 1)
        self.assertEqual(summary["landing_links"]["with_previously_registered_operator_in_workspace"], 1)
        self.assertEqual(summary["linked_landings_with_explicit_queue_join_to_take"]["median_ms"], 10)


if __name__ == "__main__":
    unittest.main()
