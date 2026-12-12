---
worth: later
where: src/lem/hooks/reach_edit.py:refusal
added: 2026-12-13
---
# A lead's edit tool cannot write the persona panel's criteria.md in the main checkout

A lead in a task's session runs the persona panel, whose step 1 in `skills/lem-panel/SKILL.md`
says "Write `PANEL_DIR/criteria.md`". `lem cast run-dir SLUG` gives `PANEL_DIR` as a folder under
`.lem/state/panels/` of the main checkout. The reach rule refuses every edit tool's write to a
file of the main checkout outside the task's folder, so the lead's `Write` of `criteria.md` is
refused. The lead of the task codex-seats-must-fix-left-open (2026-12-12) met the refusal and wrote
the file with a shell command, which the rule does not see: the skill's step and the guard
disagree, and each lead that runs the panel pays a refused call and a way round it.
