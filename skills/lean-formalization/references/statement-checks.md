# Theorem search and statement checks

## lean-theorem-search

Freeze the project's Lean version and Mathlib revision. Enter the project and import the same modules as the target. Copy the actual local hypotheses into a scratch example. Run `exact?` for a closed goal or `apply?` for subgoals. Inspect every suggested name with `#check` (use `@name` to expose implicit binders). If search fails, search the checked-out Mathlib source by the goal's head symbol and type. Keep the names, imports and proof terms that compile. Mark untested hits as candidates.

> Find the Mathlib result proving that a nonzero real has positive square. Contrast it with a result for arbitrary reals.

Use [Search.lean](../examples/Search.lean). A match proving only nonnegativity leaves strictness open. Search suggestions can vary across releases. A proof using the candidate must elaborate in the target context.

## informal-to-formal

Record the source sentence and match quantifiers, domains, assumptions, coercions, exception sets and endpoint inequalities to binders. Translate the Lean type back to prose independently. Test zero, empty and degenerate cases. Where possible prove both implications with an independently specified predicate. Ask for a decision if distinct interpretations survive. Show `#print axioms` for final checks, including inherited dependencies.

> Formalize “every nonzero real has strictly positive square”. Would replacing the conclusion with nonnegativity preserve the statement at the predicate level?

[Meaning.lean](../examples/Meaning.lean) proves the characterization and exhibits zero as a separating input for the two conclusions without the nonzero hypothesis. The two conditional theorems are both true. Their wording still differs. Do not infer fidelity from truth alone.

From a configured Mathlib project set `PKG` to this package's absolute path.

```bash
lake env lean "$PKG/examples/Search.lean"
lake env lean "$PKG/examples/Meaning.lean"
```

## 中文示例

> 检索能证明非零实数平方为正的 Mathlib 引理，再核对自然语言中的非零条件和严格不等号。

在已有 Mathlib 项目中将 PKG 设为技能目录的绝对路径，运行上面两条命令。第一份文件检查引理类型和证明项，第二份证明平方为正与非零等价，并用零区分两个结论。保留原假设时，两条条件命题都成立，因此还应逐项核对原文和 Lean 类型。
