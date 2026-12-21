import Mathlib.Data.Real.Basic

theorem squareCharacterization (x : ℝ) : (0 < x ^ 2) ↔ x ≠ 0 := by
  constructor
  · intro h hz
    subst x
    simp at h
  · exact sq_pos_of_ne_zero

theorem endpoint : (0 : ℝ) ≤ 0 ^ 2 ∧ ¬ ((0 : ℝ) < 0 ^ 2) := by
  simp

#print axioms squareCharacterization
#print axioms endpoint
