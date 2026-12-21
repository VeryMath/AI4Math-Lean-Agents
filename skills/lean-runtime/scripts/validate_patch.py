from __future__ import annotations

import difflib
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

SYNTAX_CHECKER = Path(__file__).with_name("ReviewSyntax.lean")


def review_patch(before_text: str, after_text: str, allow_statement_changes: bool = False) -> dict[str, Any]:
    if not shutil.which("lean"):
        return {
            "ok": False, "status": "syntax_check_failed",
            "findings": [{"kind": "lean_not_found", "message": "Lean 4 is required for review"}],
            "statement_changes": [], "forbidden_findings": [],
        }
    result = subprocess.run(
        ["lean", "--run", str(SYNTAX_CHECKER)],
        input=json.dumps([before_text, after_text], ensure_ascii=False),
        capture_output=True, encoding="utf-8", timeout=120,
    )
    if result.returncode:
        return {
            "ok": False, "status": "syntax_check_failed",
            "findings": [{"kind": "lean_parser_error", "message": result.stdout + result.stderr}],
            "statement_changes": [], "forbidden_findings": [],
        }
    before, after = json.loads(result.stdout.splitlines()[-1])
    # 同名声明可以位于不同的命名空间，每条记录只能匹配一次。
    remaining = list(after["declarations"])
    statement_changes = []
    for original in before["declarations"]:
        if original in remaining:
            remaining.remove(original)
            continue
        candidate = next((d for d in remaining if d["name"] == original["name"]
                          and d["context"] == original["context"]), None)
        statement_changes.append({
            "declaration": original["name"], "context": original["context"],
            "before": original["header"], "after": candidate["header"] if candidate else None,
        })

    findings: list[dict[str, Any]] = []
    lines = after_text.splitlines()
    for entry in after["forbidden"]:
        entry.update(file="after", text=lines[entry["line"] - 1])
        findings.append(entry)
    if statement_changes and not allow_statement_changes:
        findings.append({
            "kind": "statement_changed",
            "changes": statement_changes,
        })

    return {
        "ok": not findings,
        "status": "ok" if not findings else "patch_safety_violation",
        "forbidden_findings": after["forbidden"],
        "statement_changes": statement_changes,
        "diff": "\n".join(difflib.unified_diff(
            before_text.splitlines(),
            after_text.splitlines(),
            fromfile="before",
            tofile="after",
            lineterm="",
        )),
        "findings": findings,
    }


def review_files(before: str | Path, after: str | Path, allow_statement_changes: bool = False) -> dict[str, Any]:
    before_path = Path(before).expanduser().resolve()
    after_path = Path(after).expanduser().resolve()
    if not before_path.exists() or not after_path.exists():
        missing = [str(path) for path in (before_path, after_path) if not path.exists()]
        return {
            "ok": False,
            "status": "file_not_found",
            "errors": [{"severity": "error", "data": f"Missing files: {', '.join(missing)}"}],
        }
    result = review_patch(
        before_path.read_text(encoding="utf-8"),
        after_path.read_text(encoding="utf-8"),
        allow_statement_changes=allow_statement_changes,
    )
    result["before"] = str(before_path)
    result["after"] = str(after_path)
    return result
