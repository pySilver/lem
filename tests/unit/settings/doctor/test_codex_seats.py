"""`lem doctor` by the seats a project names: a Mac with only Codex, each part a Codex seat needs
with the line that gets it, and a part a stand-in covers (criteria 8 and 9 of the plan
`2026-12-10-codex-can-drive-a-task`).

Each machine is a test's own: a stand-in `codex` that answers `--version`, `plugin list
--json` and, for the skill rows, its app-server's `skills/list`, a stand-in for Codex's list of
its hooks, and a home of the test's own. No case reads or writes the owner's Codex.

The two cases of criterion 8 import nothing the release before lacks, so that each starts on the
base and fails there on what the Claude row says: the modules this change adds are imported by
the cases and helpers that use them."""

import json
import subprocess
from dataclasses import replace
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.cli.doctor.machine_parts import MACHINE_PARTS
from lem.cli.doctor.rows import gathered
from lem.cli.doctor.tool_parts import TOOL_PARTS
from lem.hooks import versions
from lem.kernel import paths
from unit.settings.doctor.stage import EXECUTABLE, Stage, named, script

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from lem.adapters.codex_plugins import Discovered
    from lem.cli.doctor.look import Look

CODEX_SEAT = "codex/gpt-6.2-sol:high"
# The Codex seat `lem init` writes for a Codex reviewer on `main` at dd5640d6e (Lem 0.4.31).
INIT_CODEX_SEAT = "codex/gpt-6.3-astra:high"
JOBS = ("session", "planner", "builder", "tester", "writer", "reviewer", "merger")
# The rows of a task's session on Claude Code, and of Claude Code itself: the last eight are
# `active.CLAUDE_SESSION`, written out so that the module imports on the base.
CLAUDE_ROWS = frozenset(
    (
        "claude",
        "lem-builder agent",
        "lem-tester agent",
        "lem-writer agent",
        "plannotator@plannotator plugin",
        "permission mode",
        "lem plugin scope",
        "correction hook",
        "hook modules",
        "reads of Lem's files",
        "installed Lem",
        "Lem's versions",
        "hooks/run finds lem-hook",
    )
)
MAILBOX_HOOK = "mailbox-chat.py codex-hook"
RELEASE = versions.version_of(str(paths.root()))


def events() -> tuple[str, ...]:
    """The events of Lem's hooks for Codex, as `hooks/codex.json` names them."""
    path = paths.root() / "hooks" / "codex.json"
    return tuple(json.loads(path.read_text(encoding="utf-8"))["hooks"])


def codex_on(stage: Stage, plugins: Sequence[Mapping[str, object]]) -> Path:
    """A stand-in `codex` that prints its release, `plugins` for `plugin list --json`, and
    an empty list for each question to its app-server (no skill, no tool of an MCP server),
    with the shell's own `printf`, since the stage's PATH holds no other program."""
    listed = json.dumps({"installed": plugins})
    path = stage.bin / "codex"
    path.write_text(
        '#!/bin/sh\nif [ "$1" = app-server ]; then\n'
        "  read -r first\n  printf '%s\\n' '{\"id\": 1, \"result\": {}}'\n"
        '  read -r second\n  printf \'%s\\n\' \'{"id": 2, "result": {"data": []}}\'\n'
        '  exit 0\nfi\nif [ "$1" = plugin ]; then\n'
        f"  printf '%s\\n' '{listed}'\n  exit 0\nfi\necho 'codex-cli 0.176.0'\n",
        encoding="utf-8",
    )
    path.chmod(EXECUTABLE)
    return path


def seated(stage: Stage, seats: Mapping[str, object]) -> Path:
    """A repository whose team file names `seats`, each written as TOML."""
    checkout = stage.repository()
    lines = (f"{job} = {json.dumps(seat)}" for job, seat in seats.items())
    stage.write("repo/.lem/settings.toml", "[seats]\n" + "\n".join(lines) + "\n")
    return checkout


def hooks(*listed: tuple[str, str, str, bool]) -> Discovered:
    """Codex's list of hooks: each one's plugin, event, trust and whether it is on, with the
    command that Lem's or the mailbox recipe's hook runs."""
    from lem.adapters.codex_plugins import Discovered

    entries = [
        {
            "command": "/bin/sh run session-start" if plugin else MAILBOX_HOOK,
            "eventName": event,
            "pluginId": plugin or None,
            "enabled": enabled,
            "trustStatus": trust,
            "sourcePath": "/made/up/hooks.json",
        }
        for plugin, event, trust, enabled in listed
    ]
    return msgspec.json.decode(
        json.dumps({"data": [{"hooks": entries}]}), type=Discovered
    )


def looking(stage: Stage, checkout: Path, listed: Discovered) -> Look:
    """The look of a call from `checkout`, with Codex's list of hooks `listed`."""
    return replace(stage.look(checkout), hooks_of=lambda *_: listed)


def test_a_mac_with_only_codex_and_every_seat_on_codex_has_no_missing_claude_code_row(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    for tool in ("git", "agtermctl", "mailbox-chat.py"):
        stage.tool(tool)
    codex_on(stage, [])
    every: dict[str, object] = dict.fromkeys(JOBS, CODEX_SEAT)
    checkout = seated(
        stage, {**every, "experts": ["codex/gpt-6.2-astra:high"], "fallback": False}
    )
    rows = gathered(stage.look(checkout))
    missing = [row.name for row in rows if not row.found and row.name in CLAUDE_ROWS]
    assert missing == []
    assert named(rows, "mailbox-chat").found is True


def test_with_no_seat_named_and_no_claude_the_claude_row_gives_the_codex_seats_to_name(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    codex_on(stage, [])
    claude = named(gathered(stage.look(stage.repository())), "claude")
    assert (claude.found, claude.need) == (False, "required")
    assert claude.line is not None
    for job in JOBS:
        assert f"lem settings set seats.{job} {INIT_CODEX_SEAT} --home" in claude.line


def test_each_part_a_codex_lead_lacks_is_a_row_whose_line_gets_it_and_lem_writes_no_codex_file(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    stage.tool("agtermctl")
    stage.tool("mailbox-chat.py")
    stage.plannotator()
    codex_on(stage, [])
    codex_home = stage.home / ".codex"
    codex_home.mkdir()
    checkout = seated(stage, {"session": CODEX_SEAT})
    look = looking(stage, checkout, hooks())
    rows = gathered(look)
    assert sorted(codex_home.rglob("*")) == []
    lacking = {
        row.name: row.line or ""
        for row in rows
        if not row.found and row.need == "required"
    }
    plugin_rows = {
        "Lem for Codex",
        *(f"Lem for Codex: {event} hook" for event in events()),
    }
    copied = {
        "lem rule for Codex",
        "Codex mailbox: send rule",
        "Codex mailbox: agterm's message hook",
    }
    inbox = "Plannotator Inbox for Codex"
    lined = {*plugin_rows, *copied, inbox}
    assert {*lined, "Codex mailbox: SessionStart hook"} <= lacking.keys()
    assert all(lacking[name] for name in lined)
    shell = {**look.environ, "PATH": f"{stage.bin}:/bin:/usr/bin"}
    for name in copied:
        subprocess.run(["/bin/sh", "-c", lacking[name]], check=True, env=shell)
    again = gathered(look)
    assert [named(again, name).found for name in sorted(copied)] == [True] * 3


@pytest.mark.parametrize(
    ("selector", "found"), [("agterm-hook", True), ("agterm-hook --codex", False)]
)
def test_a_link_on_path_to_the_file_the_rules_name_is_found_and_no_line_adds_a_second_hook(
    tmp_path: Path, *, selector: str, found: bool
) -> None:
    stage = Stage(tmp_path)
    stage.tool("agtermctl")
    codex_on(stage, [])
    recipe = script(stage.root / "recipe" / "mailbox-chat.py", "mailbox")
    (stage.bin / "mailbox-chat.py").symlink_to(recipe)
    stage.write(
        "home/.codex/rules/default.rules",
        f'host_executable(name="mailbox-chat.py", paths=["{recipe}"])\n'
        'prefix_rule(pattern=["mailbox-chat.py", "say", "--file"], decision="allow")\n',
    )
    stage.write("home/.config/agterm/hooks.conf", f"on message {recipe} {selector}\n")
    checkout = seated(stage, {"session": CODEX_SEAT})
    rows = gathered(looking(stage, checkout, hooks()))
    assert named(rows, "Codex mailbox: send rule").found is True
    message = named(rows, "Codex mailbox: agterm's message hook")
    assert (message.found, message.line) == (found, None)


@pytest.mark.parametrize(
    ("trust", "enabled", "runs"),
    [("trusted", True, True), ("untrusted", True, False), ("trusted", False, False)],
)
def test_a_hook_of_lems_plugin_counts_only_trusted_and_on(
    tmp_path: Path, *, trust: str, enabled: bool, runs: bool
) -> None:
    stage = Stage(tmp_path)
    plugin = {
        "pluginId": "lem@lem",
        "installed": True,
        "enabled": True,
        "version": RELEASE,
    }
    codex_on(stage, [plugin])
    checkout = seated(stage, {"session": CODEX_SEAT})
    codex_events = events()
    listed = hooks(
        *(
            ("lem@lem", event[:1].lower() + event[1:], trust, enabled)
            for event in codex_events
        )
    )
    rows = gathered(looking(stage, checkout, listed))
    assert named(rows, "Lem for Codex").found is True
    found = [named(rows, f"Lem for Codex: {event} hook") for event in codex_events]
    assert [row.found for row in found] == [runs] * len(codex_events)
    assert all("/hooks" in (row.without_it or "") for row in found)


@pytest.mark.parametrize(
    ("fallback", "programs", "need"),
    [
        ("claude/opus:high", ("claude",), "recommended"),
        (False, ("claude",), "required"),
        ("codex/gpt-6.2-astra:high", (), "required"),
    ],
)
def test_a_codex_builder_needs_the_rule_always_and_the_program_unless_a_stand_in_can_start(
    tmp_path: Path, *, fallback: str | bool, programs: tuple[str, ...], need: str
) -> None:
    from lem.cli.doctor import active

    stage = Stage(tmp_path)
    for program in programs:
        stage.tool(program)
    checkout = seated(stage, {"builder": CODEX_SEAT, "fallback": fallback})
    look = stage.look(checkout)
    needs = {
        name: part_need
        for name, part_need, _ in active.parts(look, (*TOOL_PARTS, *MACHINE_PARTS))
    }
    assert (needs["codex"], needs["lem rule for Codex"]) == (need, "required")
    assert {"Lem for Codex", "Lem for Codex hooks"}.isdisjoint(needs)
    assert [row.name for row in gathered(look) if row.name.startswith("Codex")] == []


def test_a_brainstorm_a_settings_file_names_on_codex_needs_the_rule_that_lets_codex_run_lem(
    tmp_path: Path,
) -> None:
    """Its agent runs `lem ask page` and `lem decisions log`
    (`docs/plans/2026-12-17-codex-brainstorm-seat.md`, task 1, criterion 1); at Lem's default
    the brainstorm adds no row, which the first case of this file holds."""
    from lem.cli.doctor import active

    stage = Stage(tmp_path)
    stage.tool("claude")
    codex_on(stage, [])
    checkout = seated(stage, {"brainstorm": INIT_CODEX_SEAT})
    look = stage.look(checkout)
    needs = {
        name: part_need
        for name, part_need, _ in active.parts(look, (*TOOL_PARTS, *MACHINE_PARTS))
    }
    assert "configured seats" not in needs
    assert needs.get("lem rule for Codex") == "required"


def codex_listing(stage: Stage, skills: Mapping[str, str]) -> None:
    """A stand-in `codex` whose app-server answers `skills/list` with `skills`, each name and
    the folder of its SKILL.md, all on; it lists no plugin and prints its release otherwise."""
    listed = [
        {"name": name, "path": f"{folder}/SKILL.md", "enabled": True}
        for name, folder in skills.items()
    ]
    answer = json.dumps({"id": 2, "result": {"data": [{"skills": listed}]}})
    path = stage.bin / "codex"
    path.write_text(
        '#!/bin/sh\nif [ "$1" = app-server ]; then\n'
        "  read -r first\n  printf '%s\\n' '{\"id\": 1, \"result\": {}}'\n"
        f"  read -r second\n  printf '%s\\n' '{answer}'\n  exit 0\nfi\n"
        "if [ \"$1\" = plugin ]; then\n  printf '%s\\n' '{\"installed\": []}'\n"
        "  exit 0\nfi\necho 'codex-cli 0.177.1'\n",
        encoding="utf-8",
    )
    path.chmod(EXECUTABLE)


def test_a_codex_session_finds_a_skill_a_codex_plugin_carries(tmp_path: Path) -> None:
    stage = Stage(tmp_path)
    folder = "/home/.codex/plugins/cache/revmux/revmux/0.6.0/skills/revmux"
    codex_listing(stage, {"revmux:revmux": folder})
    checkout = seated(stage, {"session": CODEX_SEAT})
    row = named(gathered(looking(stage, checkout, hooks())), "revmux skill")
    assert (row.found, row.detail, row.line) == (True, folder, None)


def test_a_skill_a_codex_session_lacks_has_codex_install_line_and_no_claude_line(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    codex_listing(stage, {})
    checkout = seated(stage, {"session": CODEX_SEAT})
    rows = gathered(looking(stage, checkout, hooks()))
    revmux = named(rows, "revmux skill")
    backlog = named(rows, "backlog skill")
    assert revmux.line is not None
    assert backlog.line is not None
    assert "codex plugin marketplace add umputun/revmux" in revmux.line
    assert "codex plugin add revmux@revmux" in revmux.line
    assert "~/.agents/skills/backlog/SKILL.md" in backlog.line
    for row in (revmux, backlog):
        assert not row.found
        assert "claude" not in f"{row.line} {row.without_it}".lower()


@pytest.mark.parametrize(
    ("row_name", "installs"),
    [
        ("mailbox-chat skill", "-o ~/.agents/skills/mailbox-chat/SKILL.md"),
        (
            "plannotator-visual-explainer skill",
            "--global --agent codex --skill plannotator-visual-explainer --yes",
        ),
    ],
)
def test_a_codex_session_lacking_the_mailbox_or_explainer_skill_gets_codex_install_line(
    tmp_path: Path, *, row_name: str, installs: str
) -> None:
    stage = Stage(tmp_path)
    codex_listing(stage, {})
    checkout = seated(stage, {"session": CODEX_SEAT})
    row = named(gathered(looking(stage, checkout, hooks())), row_name)
    assert not row.found
    assert row.line is not None
    assert installs in row.line
    assert "claude" not in f"{row.line} {row.without_it}".lower()
