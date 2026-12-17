"""The plugin and the app of two versions (the plan
live-sessions-take-a-new-release-without-a-stop, task 1; criterion 5): every hook runs its own
work whatever the versions, a task's session goes on record and reads its task back after a
compaction, the reach guard runs whole, and only an app behind its plugin says so, with the
plugin's release and the app's update command (`main.run`, `versions.behind`).

Each case writes the two manifests in `tmp_path`; the cases of `main.run` stand in
`versions.app_root` for the app's folder, and the cases of `versions.behind` name both folders.
A line is checked by what it must carry, never by its words: the folder of the half behind and
its update command, or the manifest of the damaged half and what its fix installs again, and
neither of the other half, so that a line that names the wrong half goes red."""

import json
import re
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.records import MOMENT, noted, record
from hooks.claude_code import SLUG, started, workspace
from lem.hooks import main, precompact, raw, versions
from lem.hooks.session import recorded
from lem.records.decisions import Taken
from lem.store import sessions
from unit.hooks.reach_world import (
    BUILDER,
    answered,
    codex_environ,
    decision,
    edit,
    patch,
    reason,
    session,
)

if TYPE_CHECKING:
    from pathlib import Path

SAID = "the hook's words"


def manifests(tmp_path: Path, plugin: str, app: str) -> tuple[Path, Path]:
    """The plugin's folder and the app's, each with its manifest of the text given."""
    folders = (tmp_path / "plugin", tmp_path / "app")
    for folder, text in zip(folders, (plugin, app), strict=True):
        (folder / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        (folder / ".claude-plugin" / "plugin.json").write_text(text)
    return folders


def version(number: str) -> str:
    """A manifest of the version `number`."""
    return json.dumps({"name": "lem", "version": number})


# The update command of each half, which the line that names it behind carries.
UPDATES = {
    "plugin": "claude plugin update lem@lem",
    "app": "brew upgrade pySilver/tap/lem",
}
# What each half's fix installs again when its manifest does not read, which the line that
# names it damaged carries: the pairing of a half and its fix, held here and not by the app.
INSTALLS = {
    "plugin": "Lem's plugin again",
    "app": "Lem again",
}


def names_behind(line: str | None, half: str, folders: dict[str, Path]) -> None:
    """`line` names `half` behind: its folder and its update command, and neither of the
    other half."""
    assert line is not None
    other = "app" if half == "plugin" else "plugin"
    assert str(folders[half]) in line, line
    assert UPDATES[half] in line, line
    assert str(folders[other]) not in line, line
    assert UPDATES[other] not in line, line


# A plugin's release older than the app's, newer than it, and the same, by the case's id.
PLUGINS = (("older", "0.4.1"), ("newer", "0.4.3"), ("same", "0.4.2"))
APP = "0.4.2"
# What the task's handoff holds, which a session reads back after its compaction.
HANDOFF = "the builder of task 2 runs; its report goes to reports/task-2.md"


def test_criterion_5_every_hook_runs_whatever_the_plugins_version(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each selector, `corrections`, `precompact` and `reach` too, runs its own work with a
    plugin older than the app, newer than it, or of its release."""
    plugin, app = manifests(tmp_path, version(APP), version(APP))
    monkeypatch.setattr(versions, "app_root", lambda: str(app))
    calls: list[str] = []

    def recorder(selector: str) -> object:
        def answer(environ: object, behind: str | None) -> str:
            calls.append(selector)
            return SAID

        return answer

    for selector, module in main.SELECTORS:
        monkeypatch.setattr(f"{module}.answer", recorder(selector))
    environ = {"CLAUDE_PLUGIN_ROOT": str(plugin)}
    for name, number in PLUGINS:
        manifests(tmp_path, version(number), version(APP))
        calls.clear()
        said = {selector: main.run(selector, environ) for selector, _ in main.SELECTORS}
        assert said == {selector: SAID for selector, _ in main.SELECTORS}, name
        assert calls == [selector for selector, _ in main.SELECTORS], name


def on_record(folder: Path) -> list[str]:
    """The Claude Code session of each line of the task folder's sessions, none when it has
    none."""
    path = folder / sessions.SESSIONS
    lines = path.read_text().splitlines() if path.exists() else []
    return [json.loads(line)["claude"] for line in lines if line]


def test_criterion_5_a_task_session_on_another_plugin_is_on_record_and_reads_its_task_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After its compaction, a task's session on a plugin older or newer than the app puts its
    session on record and reads its handoff back; only an app behind its plugin says so, with
    the plugin's release and the app's update command."""
    folder = workspace(tmp_path / "repo")
    (folder / "handoff.md").write_text(f"{HANDOFF}\n")
    event = json.loads(started(tmp_path / "repo", source="compact"))
    monkeypatch.setattr(raw, "event", lambda: event)
    environ = {
        "CLAUDE_ENV_FILE": str(tmp_path / "env"),
        "LEM_TASK": SLUG,
        "PATH": "/usr/bin:/bin",
    }
    kept: list[str] = []
    for name, number in PLUGINS[:2]:
        plugin, app = manifests(tmp_path / name, version(number), version(APP))
        monkeypatch.setattr(versions, "app_root", lambda app=app: str(app))
        said = main.run("session-start", {**environ, "CLAUDE_PLUGIN_ROOT": str(plugin)})
        kept.append(event["session_id"])
        assert on_record(folder) == kept, name
        assert HANDOFF in said, (name, said)
        if name == "older":
            assert versions.APP_UPDATE not in said, said
            assert UPDATES["plugin"] not in said, said
            continue
        shown = json.loads(said)
        assert number in shown["systemMessage"], shown
        assert versions.APP_UPDATE in shown["systemMessage"], shown
        assert HANDOFF in shown["hookSpecificOutput"]["additionalContext"], shown


def compact(checkout: Path, handoff: str | None = None) -> str:
    """The owner chose Careful. Only the decision gives the reason for the choice."""
    folder = workspace(checkout)
    choice = Taken(
        id=1,
        at=MOMENT,
        by="owner",
        what="whether the task is careful",
        chose="careful until its merge",
        why="The change can lose a task's decisions.",
    )
    task = record(SLUG, status="shaping", owner_careful=MOMENT, decisions=(choice,))
    current = noted("The interview is open.")(task)
    (folder / "task.json").write_bytes(msgspec.json.encode(current))
    if handoff is not None:
        (folder / "handoff.md").write_text(handoff)
    event = json.loads(started(checkout, source="compact"))
    return recorded(event, {"LEM_TASK": SLUG})


def assert_record_reads(context: str) -> None:
    commands = re.findall(r"\blem (?:task show|decisions list) [\w-]+", context)
    assert f"lem task show {SLUG}" in commands
    assert f"lem decisions list {SLUG}" in commands


def test_compact_points_to_the_decisions_without_a_handoff(tmp_path: Path) -> None:
    assert_record_reads(compact(tmp_path))


def test_a_review_in_the_worktree_keeps_the_guard_without_the_private_handoff(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = session(tmp_path, monkeypatch)
    (made.folder / "handoff.md").write_text(HANDOFF)
    event = json.loads(started(made.worktree, source="compact"))
    lead = codex_environ(made)
    reviewer = {**lead, "LEM_REVIEW": "1"}
    assert HANDOFF in recorded(event, lead)
    assert recorded(event, reviewer) == ""
    outside = patch(f"*** Add File: {made.main}/export.py\n+x = 1", made.worktree)
    assert decision(answered(monkeypatch, made, outside, reviewer)) == "deny"


def test_a_review_gets_no_task_summary_instructions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    workspace(tmp_path)
    event = {"hook_event_name": "PreCompact", "cwd": str(tmp_path)}
    monkeypatch.setattr(raw, "event", lambda: event)
    assert precompact.answer({"LEM_TASK": SLUG, "LEM_REVIEW": "1"}, None) == ""


def test_compact_puts_the_record_before_a_conflicting_handoff(tmp_path: Path) -> None:
    handoff = (
        "## Open\n\n- Careful still awaits an answer.\n\n"
        "## Next step\n\nRead the criteria."
    )
    context = compact(tmp_path, handoff)
    before, _, after = context.partition("## Open")
    assert "## Next step" in after
    assert re.findall(r"^Conflict authority: (.+)$", before, re.MULTILINE) == [
        "task record"
    ]
    assert_record_reads(before)


def test_the_compaction_summary_has_a_part_for_constraints() -> None:
    assert "Constraints" in precompact.instructions(SLUG, "shape")


def test_criterion_5_the_reach_guard_stops_an_edit_of_the_main_checkout_on_another_plugin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A builder of a task's session whose plugin is older or newer than the app edits a file
    of the main checkout: the reach guard runs whole and refuses it, as with one release
    (`unit/hooks/test_reach.py`, criterion 12 of its plan), and no warning that it did not run
    takes its place."""
    made = session(tmp_path, monkeypatch)
    outside = made.main / "src" / "shop" / "export.py"
    for name, number in PLUGINS[:2]:
        plugin, app = manifests(
            tmp_path / "versions" / name, version(number), version(APP)
        )
        monkeypatch.setattr(versions, "app_root", lambda app=app: str(app))
        environ = {**made.environ(), "CLAUDE_PLUGIN_ROOT": str(plugin)}
        found = edit("Edit", outside, made.worktree, BUILDER)
        shown = answered(monkeypatch, made, found, environ)
        assert decision(shown) == "deny", (name, shown)
        assert str(outside) in reason(shown), (name, shown)


@pytest.mark.parametrize(
    ("plugin_version", "app_version", "half"),
    [
        pytest.param("0.4.1", "0.4.2", "plugin", id="older-plugin"),
        pytest.param("0.4.2", "0.4.1", "app", id="older-app"),
        pytest.param("0.4.2", "0.4.2", None, id="one-version"),
    ],
)
def test_the_line_names_the_half_behind_with_its_update(
    tmp_path: Path, plugin_version: str, app_version: str, half: str | None
) -> None:
    plugin, app = manifests(tmp_path, version(plugin_version), version(app_version))
    line = versions.behind(str(plugin), str(app))
    if half is None:
        assert line is None
        return
    names_behind(line, half, {"plugin": plugin, "app": app})


@pytest.mark.parametrize(
    ("damaged", "whole"),
    [
        pytest.param("plugin", "app", id="plugin"),
        pytest.param("app", "plugin", id="app"),
    ],
)
def test_a_manifest_that_does_not_read_names_its_half_and_the_install_again(
    tmp_path: Path, damaged: str, whole: str
) -> None:
    texts = {"plugin": version("0.4.2"), "app": version("0.4.2"), damaged: "{"}
    plugin, app = manifests(tmp_path, texts["plugin"], texts["app"])
    folders = {"plugin": plugin, "app": app}
    line = versions.behind(str(plugin), str(app))
    assert line is not None
    assert str(folders[damaged] / versions.MANIFEST) in line, line
    assert str(folders[whole] / versions.MANIFEST) not in line, line
    assert INSTALLS[damaged] in line, line
    assert INSTALLS[whole] not in line, line
