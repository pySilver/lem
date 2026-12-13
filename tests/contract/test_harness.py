"""The Claude Code adapter's rules for the launch line and the plugin's folder.

Every case reads a machine's settings and Claude Code's own files that it writes itself, and a
process table it gives the adapter: never the owner's Claude Code.
"""

import json
import shlex
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import pytest

from fakes import sessions as on_record
from lem.adapters import claude_processes, harness_claude
from lem.kernel import paths
from lem.ports.harness import Seat, Signs, Transcript
from lem.ports.place import Place
from lem.records.sessions import SessionLine
from lem.store import guard

AT = datetime(2026, 11, 25, 10, 0, tzinfo=UTC)
PID = 63868


@dataclass
class FakeTable:
    """A process table the test gives: the children's command lines of each live pid."""

    rows: dict[int, tuple[str, ...]] = field(default_factory=dict)

    def children(self, pid: int) -> tuple[str, ...] | None:
        return self.rows.get(pid)


def place(checkout: Path, path: str = "/usr/bin:/bin", **environ: str) -> Place:
    """The adapter's place for the workspace `checkout`, with a home of its own for Claude
    Code's files."""
    given = {"PATH": path, "HOME": str(checkout / "user"), **environ}
    return Place(checkout=checkout, home=checkout / "home", environ=given)


def bound(
    checkout: Path,
    table: claude_processes.Table | None = None,
    environ: dict[str, str] | None = None,
) -> harness_claude.ClaudeHarness:
    """The adapter for the workspace `checkout`, with the process table `table` and Claude
    Code's folder of `environ`."""
    return harness_claude.ClaudeHarness(
        place(checkout, **(environ or {})), table or FakeTable({PID: ()})
    )


def write(path: Path, *records: object) -> str:
    """A transcript of `records`, one a line: a text is a line as it is."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = (each if isinstance(each, str) else json.dumps(each) for each in records)
    path.write_text("".join(f"{line}\n" for line in lines))
    return str(path)


def prompt(text: object, at: str = "2026-11-25T10:00:00Z", **flags: object) -> dict:
    """A user record of `text`."""
    return {"type": "user", "timestamp": at, "message": {"content": text}, **flags}


def reply(
    reason: str | None = "end_turn",
    *tools: str,
    at: str = "2026-11-25T10:05:00Z",
    **flags: object,
) -> dict:
    """An assistant record that stopped for `reason`, with a call of each of `tools`."""
    parts = [{"type": "tool_use", "name": tool} for tool in tools]
    message = {"stop_reason": reason, "content": parts}
    return {"type": "assistant", "timestamp": at, "message": message, **flags}


def launch(state: Path, slug: str) -> str:
    """The first prompt the launch line gives the session of the task `slug`."""
    return f"Read {state}/tasks/{slug}/session.md and follow it."


def logged(state: Path, slug: str, path: str, claude: str, minute: int) -> None:
    """The line `session-start` appends for a session of `slug`, started at `minute`."""
    guard.writable(state)
    folder = state / "tasks" / slug
    folder.mkdir(parents=True, exist_ok=True)
    at = AT.replace(minute=minute)
    line = SessionLine(
        at=at, source="startup", claude=claude, transcript=path, task=slug
    )
    on_record.append(folder, line)


# ---- the launch line and the plugin's folder ----


def launch_line(
    brief: Path, seat: Seat, plugin: Path | None, environ: dict[str, str] | None = None
) -> list[str]:
    """The words a login shell reads in the launch line."""
    harness = bound(brief.parent, environ=environ)
    said = harness.launch(seat, str(brief), brief.parent, plugin)
    return shlex.split(said)


def machine(tmp_path: Path, text: str) -> Path:
    """The brief of a task in the workspace `tmp_path`, whose machine's settings are `text`."""
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    (home / "machine.toml").write_text(text)
    return tmp_path / ".lem" / "state" / "tasks" / "gift-note" / "session.md"


def compaction_word(tmp_path: Path) -> list[str]:
    """The compaction word of the launch line of the workspace `tmp_path`."""
    brief = tmp_path / ".lem" / "state" / "tasks" / "gift-note" / "session.md"
    harness = bound(tmp_path)
    words = shlex.split(
        harness.launch(Seat(agent="claude"), str(brief), tmp_path, None)
    )
    return [word for word in words if word.startswith("CLAUDE_CODE_AUTO_COMPACT")]


def test_the_launch_line_holds_no_compaction_word_whatever_the_machine_says(
    tmp_path: Path,
) -> None:
    """Lem sets no number for a session's compaction: Claude Code compacts at its own. A
    machine's file that still holds `[handoff]`, under the old floor too, changes nothing."""
    for text in (
        "[load]\nstart = 40\n",
        "[handoff]\ntokens = 250_000\n",
        "[handoff]\ntokens = 5\n",
        "[handoff]\ntokens = 0\n",
    ):
        machine(tmp_path, text)
        assert compaction_word(tmp_path) == [], text


def claude_files(
    tmp_path: Path, *installs: dict[str, str], **settings: dict[str, object]
) -> dict[str, str]:
    """Claude Code's folder with the installs of Lem's plugin and the user's settings; the
    environment that names it."""
    folder = tmp_path / "claude-config"
    (folder / "plugins").mkdir(parents=True, exist_ok=True)
    listed = {"version": 2, "plugins": {"lem@lem": list(installs)}}
    (folder / "plugins" / "installed_plugins.json").write_text(json.dumps(listed))
    (folder / "settings.json").write_text(json.dumps(settings))
    return {"CLAUDE_CONFIG_DIR": str(folder)}


def project_settings(checkout: Path, name: str, *, on: bool) -> None:
    """The checkout's settings file `name`, which turns Lem's plugin on or off."""
    folder = checkout / ".claude"
    folder.mkdir(exist_ok=True)
    said = {"enabledPlugins": {"lem@lem": on, "other@market": False}}
    (folder / name).write_text(json.dumps(said))


def test_the_plugin_folder_is_given_only_where_the_project_loads_no_installed_plugin(
    tmp_path: Path,
) -> None:
    checkout, root = tmp_path / "shop", tmp_path / "lem-data"
    checkout.mkdir()
    (tmp_path / "link").symlink_to(checkout)
    assert bound(checkout).plugin_folder(root) == root
    user = claude_files(tmp_path, {"scope": "user"})
    assert bound(checkout, environ=user).plugin_folder(root) is None
    other = claude_files(tmp_path, {"scope": "project", "projectPath": str(tmp_path)})
    assert bound(checkout, environ=other).plugin_folder(root) == root
    here = claude_files(
        tmp_path, {"scope": "local", "projectPath": str(tmp_path / "link")}
    )
    assert bound(checkout, environ=here).plugin_folder(root) is None
    project_settings(checkout, "settings.json", on=False)
    assert bound(checkout, environ=here).plugin_folder(root) == root
    project_settings(checkout, "settings.local.json", on=True)
    assert bound(checkout, environ=here).plugin_folder(root) is None
    off = claude_files(
        tmp_path, {"scope": "managed"}, enabledPlugins={"lem@lem": False}
    )
    assert bound(tmp_path / "elsewhere", environ=off).plugin_folder(root) == root
    (tmp_path / "claude-config" / "plugins" / "installed_plugins.json").write_text("{")
    assert bound(checkout, environ=off).plugin_folder(root) == root
    # a local opt-out wins over a user install, and over the shared settings' on
    cafe = tmp_path / "cafe"
    cafe.mkdir()
    user = claude_files(tmp_path, {"scope": "user"})
    assert bound(cafe, environ=user).plugin_folder(root) is None
    project_settings(cafe, "settings.local.json", on=False)
    assert bound(cafe, environ=user).plugin_folder(root) == root
    project_settings(cafe, "settings.json", on=True)
    assert bound(cafe, environ=user).plugin_folder(root) == root


def test_the_launch_line_has_no_plugin_dir_where_the_project_loads_the_installed_plugin(
    tmp_path: Path,
) -> None:
    brief = tmp_path / ".lem" / "state" / "tasks" / "gift-note" / "session.md"
    user = claude_files(tmp_path, {"scope": "user"})
    words = launch_line(brief, Seat(agent="claude"), tmp_path / "lem-data", user)
    assert "--plugin-dir" not in words


def test_criterion_6_the_launch_line_names_the_plugin_through_the_link_an_upgrade_moves(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The plan live-sessions-take-a-new-release-without-a-stop, criterion 6: where Homebrew's
    `opt` link holds the app's root, the launch line's `--plugin-dir` and the root its standing
    texts name are that link, which `brew upgrade` moves to the new keg, never the keg the
    upgrade removes. Claude Code keeps a linked `--plugin-dir` as given and runs the hooks by
    it (task 3's probe, Claude Code 2.1.346); here a link stands in for Homebrew's."""
    root = paths.root()
    link = tmp_path / "opt" / "lem"
    link.parent.mkdir()
    link.symlink_to(root, target_is_directory=True)
    monkeypatch.setattr(paths, "OPT", (link,), raising=False)
    brief = tmp_path / ".lem" / "state" / "tasks" / "gift-note" / "session.md"
    words = launch_line(brief, Seat(agent="claude"), root)
    assert words[words.index("--plugin-dir") + 1] == str(link)
    texts = Path(words[words.index("--append-system-prompt-file") + 1])
    assert str(link) in texts.read_text(encoding="utf-8")
    assert str(root.resolve()) not in texts.read_text(encoding="utf-8")


# ---- the signs of one transcript ----


@dataclass
class Folder:
    """A Claude Code folder laid out as Claude Code 2.1.330 lays it out (2026-11-22): a
    transcript `projects/-shop/ID.jsonl`, its `ID/subagents/`, and `sessions/PID.json`."""

    root: Path

    def transcript(self, claude: str, *records: object) -> Transcript:
        path = write(self.root / "projects" / "-shop" / f"{claude}.jsonl", *records)
        return Transcript(path=path, claude=claude)

    def process(self, pid: int, claude: str) -> None:
        write(self.root / "sessions" / f"{pid}.json", {"pid": pid, "sessionId": claude})

    def subagent(self, transcript: Transcript, name: str, *records: object) -> None:
        folder = Path(transcript.path).with_suffix("") / "subagents"
        write(folder / f"{name}.jsonl", *records)


@pytest.fixture
def claude(tmp_path: Path) -> Folder:
    """A Claude Code folder with the process file of the session `f0410fb9` at PID, another
    session's, and one that does not read."""
    folder = Folder(tmp_path / "claude")
    folder.process(PID, "f0410fb9")
    folder.process(3785, "b8927615")
    (folder.root / "sessions" / "3786.json").write_text("not json")
    return folder


def own(claude: Folder, *newest: object) -> Transcript:
    """The session's transcript: a prompt, a reply that ended at 10:15:42, then `newest`."""
    return claude.transcript(
        "f0410fb9",
        prompt("go", "2026-11-22T10:15:37.756Z"),
        reply(at="2026-11-22T10:15:42.728Z"),
        *newest,
    )


def signs(
    transcript: Transcript,
    *children: str,
    table: claude_processes.Table | None = None,
) -> Signs:
    """The signs of `transcript`, with `children` the commands its process at PID runs, or
    with the process table `table`."""
    harness = bound(Path(transcript.path).parent, table or FakeTable({PID: children}))
    return harness.signs(transcript)
