---
worth: later
where: src/lem/adapters/tool_versions.py:which
added: 2026-12-21
---
# A version manager that fails is refused as naming no installed version

`which` turns any non-zero exit, a timeout or an empty answer of a manager's lookup into the `worker-tool` refusal "MANAGER names no installed version for WORD in FOLDER", with the fix to install the version, and drops the manager's stderr. A manager that fails for another reason gets the wrong fix: mise may refuse a `.mise.toml` it does not trust, and a task's new worktree is a path it has not trusted yet (from mise's trust rule, not tried here), so the developer is told to run `mise install` where `mise trust` is the step. An `OSError` or a `UnicodeDecodeError` of `which`, and the `TimeoutExpired` of `shell_word`, escape as a fault with exit 3 in place of a refusal. Nothing runs on a wrong version: the harm is a wrong fix or a fault where a refusal with the manager's own error was due.

Seen in the change by review rounds 1 to 4 of task hand-off-blocked-tests (2026-12-21), as a should; the landing's Jev read called it over the bar (0.81).
