from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from validate_patch import review_files, review_patch  # noqa: E402


FIXTURES = Path(__file__).resolve().parent / "fixtures"


class ValidatePatchTests(unittest.TestCase):
    def test_multiline_proof_completion(self) -> None:
        result = review_patch(
            "theorem add_zero_nat (n : Nat) :\n  n + 0 = n := by sorry",
            "/- sorry -/\ntheorem add_zero_nat (n : Nat) : n + 0 = n := by\n  exact Nat.add_zero n",
        )
        self.assertTrue(result["ok"], result)

    def test_weakened_statement_and_deleted_target(self) -> None:
        before = ("namespace A\ntheorem step (n : Nat) :\n  n <= n + 1 := by omega\nend A\n"
                  "namespace B\ntheorem step : True := by trivial\nend B")
        after = "namespace A\ntheorem step (n : Nat) :\n  True := by trivial\nend A"
        result = review_patch(before, after)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["statement_changes"]), 2, result)
        self.assertIn("True", result["statement_changes"][0]["after"])
        self.assertIsNone(result["statement_changes"][1]["after"])

    def test_approved_change_still_checks_forbidden_terms(self) -> None:
        result = review_patch("theorem step : True := by trivial",
                              "axiom h : False\ntheorem step : False := by admit",
                              allow_statement_changes=True)
        self.assertFalse(result["ok"])
        self.assertEqual([f["kind"] for f in result["forbidden_findings"]], ["axiom", "admit"])

    def test_rejects_sorry(self) -> None:
        result = review_files(FIXTURES / "before.lean", FIXTURES / "after_bad.lean")
        self.assertFalse(result["ok"])
        self.assertTrue(result["forbidden_findings"])

    def test_unchanged_proof_header_cannot_hide_sorry_ax(self) -> None:
        result = review_patch("theorem demo : True := by trivial",
                              "theorem demo : True := sorryAx True true")
        self.assertFalse(result["ok"])
        self.assertEqual(result["forbidden_findings"][0]["kind"], "sorryAx")

    def test_deleted_lemma(self) -> None:
        result = review_patch("lemma demo : True := by trivial", "")
        self.assertFalse(result["ok"])
        self.assertIsNone(result["statement_changes"][0]["after"])

    def test_parser_errors_block_approval(self) -> None:
        result = review_patch("theorem demo : True := by trivial", "theorem demo :=")
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "syntax_check_failed")

    def test_rejects_statement_change(self) -> None:
        result = review_files(FIXTURES / "before.lean", FIXTURES / "after_statement_changed.lean")
        self.assertFalse(result["ok"])
        self.assertTrue(result["statement_changes"])


if __name__ == "__main__":
    unittest.main()
