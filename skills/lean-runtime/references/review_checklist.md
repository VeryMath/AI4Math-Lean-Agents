# Review Checklist

Before accepting a Lean patch:

1. Run `review` on the original and final files with Lean 4 on PATH. It parses
   declarations with the core Lean grammar and a `lemma` alias. It checks the
   complete signature, imports, namespace and section variables without executing
   submitted commands. It rejects missing targets. If project-specific notation
   prevents parsing, treat the review as incomplete. The separate `detect-sorry`
   command is a text scan only.
2. Confirm no `sorry`, `admit`, or newly introduced `axiom`.
3. Confirm theorem/lemma declarations were not weakened unless approved.
4. In the trusted project run `lake env lean <file>` and inspect `#print axioms`
   for each target. Compare elaborated types and definitions used by the
   statement against the original context. A syntax check alone cannot verify
   a proof or its transitive dependencies.
5. If validation fails, run `minimize-failure`.
6. Report remaining errors and exact next action.
