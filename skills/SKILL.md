---
name: lean-agents-eduwork
description: Use when a coding agent needs to set up or check Lean 4, elan, Lake, or a mathlib workspace, or needs Lean formalization, proof repair, theorem transcription, sorry completion, patch review, or local proof validation.
---


## Skill Version Check

Before using this Skill for a research task, resolve this SKILL.md to its actual source file (follow installation symlinks). The shared checker is `../scripts/check_skill_version.py` relative to this file's directory. Run it with Python 3.10+ and Git; use one absolute task-record directory outside the installed repository for the entire research task:

    python "<absolute checker path>" --skill "<absolute SKILL.md path>" --task-dir "<absolute task record directory>"

If `pinned=true`, use that version and keep it unchanged; repeat this check when reloading the Skill. For `update_available`, `different_version`, `local_ahead`, `stale`, or `locally_modified`, briefly show the upstream status and available change summary, then ask whether to keep the current version or update. Never overwrite local modifications or automatically update. After the user chooses the version, rerun with `--pin` and the same task directory. An approved update must be checked again from the updated checkout before pinning. For `unknown`, report the reason; if a local Git snapshot is available and the user chooses to proceed, pin it without claiming it is current. If the checker or Git checkout is unavailable, report that version verification is unavailable. On `task_version_changed`, stop using the changed Skill for the current task. Never delete or replace an existing task record to bypass this check.

# VeryMath Lean Setup and Formalization

Select the directory containing this file to import the Lean workflows as one
Skill in EduWork.

- For installation or environment checks, read [Lean Setup](lean-setup/SKILL.md).
- For formalization, proof repair, `sorry` completion, review, or proof
  validation, read [Lean Formalization](lean-formalization/SKILL.md).

Once a workflow is selected, resolve its relative paths from that workflow's
own `SKILL.md`. Both workflows use the files in [lean-runtime](lean-runtime/).
