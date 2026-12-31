"""Regression tests for the review and mutation replay boundaries."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from grade import HERE, SANDBOX, node
from mutation import evaluate_suite

ROOT = HERE.parent


class MutationReplay(unittest.TestCase):
    def setUp(self):
        location = TemporaryDirectory()
        self.addCleanup(location.cleanup)
        self.workspace = Path(location.name)
        self.record = {"task": "test1", "id": "T-astra-1"}
        self.subject = self.workspace / "subject.mjs"
        self.subject.write_bytes((ROOT / "inputs/test1/subject.mjs").read_bytes())
        self.suite = self.workspace / "test.mjs"
        changes = json.loads((ROOT / "attempts/T-astra-1/changes.json").read_text())
        self.suite.write_text(changes["test.mjs"])

    def assert_rejected(self):
        with patch("mutation.run") as run, self.assertRaises(ValueError):
            evaluate_suite(self.workspace, self.record, SANDBOX)
        run.assert_not_called()

    def test_reject_modified_suite(self):
        self.suite.write_text("// changed")
        self.assert_rejected()

    def test_reject_modified_subject(self):
        self.subject.write_text("// changed")
        self.assert_rejected()

    def test_reject_link_to_approved_suite(self):
        original = self.suite.rename(self.workspace / "copy.mjs")
        self.suite.symlink_to(original)
        self.assert_rejected()

    def test_reference_failure_gives_no_credit(self):
        with patch("mutation.run", return_value=42) as run:
            score = evaluate_suite(self.workspace, self.record, SANDBOX)
        run.assert_called_once()
        self.assertFalse(score["reference_passed"])
        self.assertEqual((score["passed"], len(score["failed"])), (0, 10))


@unittest.skipUnless(Path(SANDBOX[0]).exists(), "Requires macOS sandbox-exec")
class ReviewReplay(unittest.TestCase):
    def score(self, decision, example):
        answer = {"defect": decision, "example": example, "reason": "unscored explanation"}
        with TemporaryDirectory() as tmp:
            return node(tmp, "review.mjs", "01", payload=json.dumps(answer))

    def test_only_boolean_scores_and_verdict_returned(self):
        self.assertEqual(self.score(True, [[1, 5], [2, 3]]), {
            "defect": True, "decision": True, "correct": True,
            "demonstrated": True, "verdict": "pass",
        })

    def test_invalid_example_gets_no_credit(self):
        self.assertEqual(self.score(True, [[5, 1]])["verdict"], "fail")

    def test_decision_must_be_boolean(self):
        with self.assertRaises(RuntimeError):
            self.score("true", [])


if __name__ == "__main__":
    unittest.main()
