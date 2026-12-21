import Mathlib.Data.Real.Basic

#check @sq_nonneg
#check @sq_pos_of_ne_zero

example (x : ℝ) (hx : x ≠ 0) : 0 < x ^ 2 := by
  exact?

theorem verifiedSquare (x : ℝ) (hx : x ≠ 0) : 0 < x ^ 2 :=
  sq_pos_of_ne_zero hx

#print axioms verifiedSquare
