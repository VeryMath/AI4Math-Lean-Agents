from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from validate_patch import review_files, review_patch  # noqa: E402


FIXTURES = Path(__file__).resolve().parent / "fixtures"
TWO_THEOREMS = (
    "theorem add_zero_nat (n : Nat) : n + 0 = n := by simp\n"
    "theorem zero_add_nat (n : Nat) : 0 + n = n := by simp\n"
)


class ValidatePatchTests(unittest.TestCase):
    def test_rejects_sorry(self) -> None:
        result = review_files(FIXTURES / "before.lean", FIXTURES / "after_bad.lean")
        self.assertFalse(result["ok"])
        self.assertTrue(result["forbidden_findings"])

    def test_rejects_statement_change(self) -> None:
        result = review_files(FIXTURES / "before.lean", FIXTURES / "after_statement_changed.lean")
        self.assertFalse(result["ok"])
        self.assertTrue(result["statement_changes"])

    def test_rejects_removed_declarations(self) -> None:
        for after in (TWO_THEOREMS.splitlines()[0] + "\n", ""):
            with self.subTest(after=after):
                result = review_patch(TWO_THEOREMS, after)
                self.assertFalse(result["ok"])
                self.assertEqual(result["status"], "patch_safety_violation")
                self.assertFalse(result["forbidden_findings"])
                removed = next(
                    change for change in result["statement_changes"]
                    if change["declaration"] == "zero_add_nat"
                )
                self.assertIsNone(removed["after"])
                self.assertEqual(result["findings"][0]["kind"], "statement_changed")

    def test_reports_renamed_declaration_as_missing_old_name(self) -> None:
        result = review_patch(TWO_THEOREMS, TWO_THEOREMS.replace("zero_add_nat", "renamed_zero_add"))
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["statement_changes"]), 1)
        self.assertEqual(result["statement_changes"][0]["declaration"], "zero_add_nat")
        self.assertIsNone(result["statement_changes"][0]["after"])

    def test_explicit_override_allows_deletion_but_keeps_report(self) -> None:
        result = review_patch(TWO_THEOREMS, TWO_THEOREMS.splitlines()[0] + "\n", allow_statement_changes=True)
        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], "ok")
        self.assertFalse(result["findings"])
        self.assertEqual(len(result["statement_changes"]), 1)
        self.assertEqual(result["statement_changes"][0]["declaration"], "zero_add_nat")
        self.assertIsNone(result["statement_changes"][0]["after"])

    def test_unchanged_declarations_and_proof_only_edits_remain_allowed(self) -> None:
        for after in (TWO_THEOREMS, TWO_THEOREMS.replace("by simp", "by\n  simp")):
            with self.subTest(after=after):
                result = review_patch(TWO_THEOREMS, after)
                self.assertTrue(result["ok"])
                self.assertFalse(result["statement_changes"])

    def test_adding_a_declaration_preserves_existing_behavior(self) -> None:
        before = TWO_THEOREMS.splitlines()[0] + "\n"
        result = review_patch(before, TWO_THEOREMS)
        self.assertTrue(result["ok"])
        self.assertFalse(result["statement_changes"])


if __name__ == "__main__":
    unittest.main()
