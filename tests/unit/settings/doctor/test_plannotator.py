"""The rows of Plannotator: its program at 0.29.17 or newer, whether its Inbox runs, whether its
Board is on, and where Claude Code finds the skill `plannotator-visual-explainer`; each on a
stand-in `plannotator` or a home of its own, never the owner's."""

import json
from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor.explainer import explainer_row
from lem.cli.doctor.plannotator_rows import plannotator_rows
from lem.cli.doctor.row import reported
from lem.cli.doctor.rows import gathered
from unit.settings.doctor.stage import Stage, named

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.doctor.row import Row

INSTALL = "curl -fsSL https://plannotator.ai/install.sh | bash"
SKILL = "plannotator-visual-explainer"
LINK = f"ln -s ~/.agents/skills/{SKILL} ~/.claude/skills/{SKILL}"
UNLINK = f"rm ~/.claude/skills/{SKILL}"
ADD = "npx skills add backnotprop/plannotator/apps/skills/extra --global"


@pytest.fixture
def stage(tmp_path: Path) -> Stage:
    """A machine of its own for each case."""
    return Stage(tmp_path)


def rows_of(stage: Stage) -> dict[str, Row]:
    """The rows of Plannotator by name."""
    return {row.name: row for row in plannotator_rows(stage.look())}


def asked(calls: list[dict[str, object]]) -> list[str]:
    """The first two words of each call the stand-in got."""
    found = []
    for call in calls:
        args = call["args"]
        assert isinstance(args, list)
        found.append(" ".join(map(str, args[:2])))
    return found


def tree(stage: Stage) -> list[tuple[str, bool]]:
    """Every path under the stage, and whether it is a link."""
    return sorted((str(path), path.is_symlink()) for path in stage.root.rglob("*"))


def test_without_plannotator_its_row_fails_and_names_the_install(stage: Stage) -> None:
    rows = rows_of(stage)
    program = rows["plannotator"]
    assert (program.need, program.found, program.detail) == ("required", False, None)
    assert program.line == INSTALL
    assert f"`{INSTALL}`" in (program.without_it or "")
    assert program.guide == "https://plannotator.ai"
    assert not reported((program,)).ok
    for name in ("Plannotator Inbox", "Plannotator Board"):
        row = rows[name]
        assert (row.need, row.found) == ("required", False)
        assert row.detail == "plannotator is not on PATH: see the plannotator row"
        assert (row.without_it, row.line) == (None, None)


def test_an_older_plannotator_fails_and_names_the_tested_release_and_the_update(
    stage: Stage,
) -> None:
    stage.plannotator("0.29.3")
    program = rows_of(stage)["plannotator"]
    assert (program.need, program.found) == ("required", False)
    assert program.detail == (
        "plannotator 0.29.3, older than 0.29.17, the release Lem was tested with"
    )
    assert program.line == "plannotator update"
    assert "`plannotator update`" in (program.without_it or "")
    assert not reported((program,)).ok


@pytest.mark.parametrize("version", ["0.29.17", "0.29.20", "0.30.0", "1.0.0"])
def test_the_tested_release_and_every_newer_one_pass(
    stage: Stage, version: str
) -> None:
    stage.plannotator(version)
    program = rows_of(stage)["plannotator"]
    assert (program.found, program.detail, program.line) == (
        True,
        f"plannotator {version}",
        None,
    )


def test_a_version_the_adapter_does_not_read_fails_the_row_with_its_words(
    stage: Stage,
) -> None:
    stage.plannotator().play({"--version": {"out": "Plannotator, a new build\n"}})
    program = rows_of(stage)["plannotator"]
    assert program.found is False
    assert "plannotator --version printed no version" in (program.detail or "")


def test_an_inbox_that_runs_with_its_board_on_passes_both_rows(stage: Stage) -> None:
    stand_in = stage.plannotator()
    rows = rows_of(stage)
    inbox, board = rows["Plannotator Inbox"], rows["Plannotator Board"]
    assert (inbox.found, inbox.detail) == (
        True,
        "runs at http://localhost:4600, version 0.29.17",
    )
    assert (board.found, board.detail) == (True, "on")
    assert reported(tuple(rows.values())).ok
    assert "Plannotator Inbox" in inbox.used_for
    assert inbox.guide == "https://plannotator.ai/inbox/"
    assert "not Lem's board" in board.used_for
    assert board.guide == "https://plannotator.ai/docs/reference/inbox/"
    assert "inbox capability" in asked(stand_in.calls())


def test_a_board_turned_off_fails_and_says_how_to_turn_it_on(stage: Stage) -> None:
    stage.plannotator(board=False)
    rows = rows_of(stage)
    board = rows["Plannotator Board"]
    assert (board.need, board.found) == ("required", False)
    assert board.detail == "off in the Inbox's Settings"
    assert "turns the Board on in the Inbox, in Settings, Capabilities" in (
        board.without_it or ""
    )
    assert rows["Plannotator Inbox"].found


@pytest.mark.parametrize("state", ["stopped", "never_started"])
def test_a_stopped_inbox_fails_and_names_the_command_that_starts_it(
    stage: Stage, state: str
) -> None:
    stage.plannotator(state=state)
    inbox = rows_of(stage)["Plannotator Inbox"]
    assert (inbox.need, inbox.found) == ("required", False)
    assert inbox.detail == f"the Inbox does not run (its state is {state})"
    assert inbox.line == "plannotator inbox"
    assert "starts it with `plannotator inbox`" in (inbox.without_it or "")


@pytest.mark.parametrize(("state", "code"), [("stopped", 1), ("not_answering", 2)])
def test_with_the_inbox_stopped_the_board_row_points_to_the_inbox_row_and_asks_nothing(
    stage: Stage, state: str, code: int
) -> None:
    stand_in = stage.plannotator(state=state)
    plays = json.loads((stand_in.bin / "plays.json").read_text())
    plays["inbox status"]["code"] = code
    stand_in.play(plays)
    board = rows_of(stage)["Plannotator Board"]
    assert board.found is False
    assert board.detail is not None
    assert "the Plannotator Inbox does not run" in board.detail
    assert "see the Plannotator Inbox row" in board.detail
    assert (board.without_it, board.line) == (None, None)
    assert "inbox capability" not in asked(stand_in.calls())
    assert "inbox status" in asked(stand_in.calls())


def test_a_status_that_does_not_decode_is_the_inbox_rows_failure_and_every_row_comes(
    stage: Stage,
) -> None:
    stand_in = stage.plannotator()
    stand_in.play(
        {
            "--version": {"out": "plannotator 0.29.17\n"},
            "inbox status": {"out": '{"status": "running"}\n'},
        }
    )
    rows = gathered(stage.look())
    inbox = named(rows, "Plannotator Inbox")
    assert inbox.found is False
    assert "plannotator inbox status --json printed what Lem does not read" in (
        inbox.detail or ""
    )
    assert "state" in (inbox.detail or "")
    assert named(rows, "Plannotator Board").found is False
    assert named(rows, "plannotator").found
    for name in ("git", "claude", "cronn", "lem on PATH"):
        named(rows, name)


def test_a_board_question_that_fails_is_the_board_rows_failure(stage: Stage) -> None:
    stand_in = stage.plannotator()
    plays = json.loads((stand_in.bin / "plays.json").read_text())
    plays["inbox capability"] = {"err": "inbox_off: the Inbox is off here\n", "code": 1}
    stand_in.play(plays)
    board = rows_of(stage)["Plannotator Board"]
    assert board.found is False
    assert board.detail == (
        "plannotator inbox capability was refused: the Inbox is off here"
    )


def test_the_explainer_only_in_the_shared_folder_names_the_link_and_its_removal(
    stage: Stage,
) -> None:
    stage.write(f"home/.agents/skills/{SKILL}/SKILL.md", "x")
    before = tree(stage)
    row = explainer_row(stage.look())
    assert tree(stage) == before
    assert (row.name, row.need, row.found) == (f"{SKILL} skill", "recommended", False)
    assert row.detail == (
        f"only in ~/.agents/skills/{SKILL}, where Claude Code does not read a skill"
    )
    assert (row.line, row.lines) == (LINK, (LINK, UNLINK))
    assert "merge that comes to the owner" in row.used_for
    assert reported((row,)).ok
    link = stage.home / ".claude" / "skills" / SKILL
    link.parent.mkdir(parents=True)
    link.symlink_to(stage.home / ".agents" / "skills" / SKILL)
    assert explainer_row(stage.look()).found


def test_the_explainer_in_no_folder_names_its_install_then_the_link(
    stage: Stage,
) -> None:
    before = tree(stage)
    row = explainer_row(stage.look())
    assert tree(stage) == before
    assert (row.found, row.detail) == (
        False,
        "in no folder Claude Code reads a skill from",
    )
    assert (row.line, row.lines) == (ADD, (ADD, LINK))
    assert "~/.agents/skills" in (row.without_it or "")


def test_the_explainer_counts_in_claude_codes_own_folder_and_follows_claude_config_dir(
    stage: Stage,
) -> None:
    stage.write(f"home/.claude/skills/{SKILL}/SKILL.md", "x")
    row = explainer_row(stage.look())
    assert (row.found, row.detail) == (
        True,
        str(stage.home / ".claude" / "skills" / SKILL),
    )
    other = stage.root / "claude-config"
    assert not explainer_row(stage.look(CLAUDE_CONFIG_DIR=str(other))).found
    stage.write(f"claude-config/skills/{SKILL}/SKILL.md", "x")
    moved = explainer_row(stage.look(CLAUDE_CONFIG_DIR=str(other)))
    assert (moved.found, moved.detail) == (True, str(other / "skills" / SKILL))


def test_the_explainer_counts_in_the_repositorys_own_skills_folder(
    stage: Stage,
) -> None:
    checkout = stage.repository()
    stage.write(f"repo/.claude/skills/{SKILL}/SKILL.md", "x")
    row = explainer_row(stage.look(checkout))
    assert (row.found, row.detail) == (
        True,
        str(checkout.resolve() / ".claude" / "skills" / SKILL),
    )
    assert not explainer_row(stage.look()).found


def test_the_explainer_counts_in_a_plugin_that_is_on_and_not_in_one_that_is_off(
    stage: Stage,
) -> None:
    folder = stage.write(f"cache/extras/skills/{SKILL}/SKILL.md", "x").parents[2]
    stage.plugins(
        {
            "plugins": {
                "extras@plannotator": [{"scope": "user", "installPath": str(folder)}]
            }
        }
    )
    row = explainer_row(stage.look())
    assert (row.found, row.detail) == (True, "the plugin extras@plannotator")
    stage.write(
        "home/.claude/settings.json",
        json.dumps({"enabledPlugins": {"extras@plannotator": False}}),
    )
    off = explainer_row(stage.look())
    assert off.found is False
    assert off.detail == (
        "in no folder Claude Code reads a skill from; the plugin extras@plannotator "
        "carries it, and the settings turn it off here"
    )
    assert off.line == ADD
