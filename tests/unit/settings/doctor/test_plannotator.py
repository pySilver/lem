"""The rows of Plannotator: its program at 0.29.17 or newer, whether its Inbox runs, and whether
its Board is on; each on a stand-in `plannotator` in a home of its own, never the owner's. The row
of the skill `plannotator-visual-explainer` is `test_explainer.py`'s."""

import json
from typing import TYPE_CHECKING

import pytest

from lem.cli.doctor.plannotator_rows import plannotator_rows
from lem.cli.doctor.row import reported
from lem.cli.doctor.rows import gathered
from unit.settings.doctor.stage import Stage, named

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.doctor.row import Row

INSTALL = "curl -fsSL https://plannotator.ai/install.sh | bash"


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


def plugin(stage: Stage) -> None:
    """Claude Code's list with Plannotator's plugin, installed for the user."""
    entry = {
        "scope": "user",
        "installPath": str(stage.root / "x"),
        "version": "0.29.17",
    }
    stage.plugins({"plugins": {"plannotator@plannotator": [entry]}})


def test_without_plannotator_its_row_fails_and_names_the_install(stage: Stage) -> None:
    rows = rows_of(stage)
    program = rows["plannotator"]
    assert (program.need, program.found, program.detail) == ("required", False, None)
    assert program.line == INSTALL
    assert f"`{INSTALL}`" in (program.without_it or "")
    assert program.guide == "https://plannotator.ai"
    assert not reported((program,)).ok
    for name in (
        "Plannotator Inbox",
        "Plannotator Board",
        "Plannotator Inbox on the tailnet",
    ):
        row = rows[name]
        assert row.found is False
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
    plugin(stage)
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


def test_with_a_status_it_could_not_read_the_board_row_says_so_and_not_that_the_inbox_stopped(
    stage: Stage,
) -> None:
    stand_in = stage.plannotator()
    plays = json.loads((stand_in.bin / "plays.json").read_text())
    plays["inbox status"] = {"out": '{"status": "running"}\n'}
    stand_in.play(plays)
    board = rows_of(stage)["Plannotator Board"]
    assert board.found is False
    assert board.detail == (
        "the check could not read the Plannotator Inbox's status, so it did not ask it "
        "about the Board (that question could start it): see the Plannotator Inbox row"
    )
    assert (board.without_it, board.line) == (None, None)
    assert "inbox capability" not in asked(stand_in.calls())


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


def tailnet_of(stage: Stage, url: str | None) -> Row:
    """The tailnet row of an Inbox that runs, with the tailnet address `url`."""
    stand_in = stage.plannotator()
    plays = json.loads((stand_in.bin / "plays.json").read_text())
    status = json.loads(plays["inbox status"]["out"])
    plays["inbox status"]["out"] = json.dumps({**status, "tailnet_url": url}, indent=2)
    stand_in.play(plays)
    return rows_of(stage)["Plannotator Inbox on the tailnet"]


def test_an_inbox_with_no_tailnet_address_is_a_warning_that_fails_no_check(
    stage: Stage,
) -> None:
    row = tailnet_of(stage, None)
    assert (row.need, row.found) == ("recommended", False)
    assert row.detail == (
        "the Inbox runs with no address on the tailnet, so the owner's phone cannot reach "
        "it over the tailnet"
    )
    assert "a question still goes to the Inbox" in (row.without_it or "")
    assert "Cloudflare Access" in (row.without_it or "")
    assert reported((row,)).ok


def test_an_inbox_with_a_tailnet_address_passes_its_row(stage: Stage) -> None:
    row = tailnet_of(stage, "https://mac.tail1234.ts.net/")
    assert (row.found, row.detail) == (True, "https://mac.tail1234.ts.net/")


def test_a_stopped_inbox_gives_the_tailnet_row_no_fix_of_its_own(stage: Stage) -> None:
    stage.plannotator(state="stopped")
    row = rows_of(stage)["Plannotator Inbox on the tailnet"]
    assert (row.found, row.without_it) == (False, None)
    assert (
        row.detail
        == "the Plannotator Inbox does not run: see the Plannotator Inbox row"
    )


PLUGIN = "plannotator@plannotator plugin"


def test_without_plannotators_plugin_its_required_row_fails_and_names_the_install(
    stage: Stage,
) -> None:
    stage.plannotator()
    row = rows_of(stage)[PLUGIN]
    assert (row.need, row.found) == ("required", False)
    assert row.detail == "Claude Code has not installed it"
    assert row.lines == (
        "claude plugin marketplace add backnotprop/plannotator",
        "claude plugin install plannotator@plannotator",
    )
    assert "does not come back to the session that asked" in (row.without_it or "")
    assert not reported((row,)).ok


def test_plannotators_plugin_installed_and_on_passes(stage: Stage) -> None:
    stage.plannotator()
    plugin(stage)
    row = rows_of(stage)[PLUGIN]
    assert (row.found, row.detail) == (True, "installed, 0.29.17, and on")


def test_plannotators_plugin_turned_off_fails_and_says_so(stage: Stage) -> None:
    stage.plannotator()
    plugin(stage)
    stage.write(
        "home/.claude/settings.json",
        json.dumps({"enabledPlugins": {"plannotator@plannotator": False}}),
    )
    row = rows_of(stage)[PLUGIN]
    assert row.found is False
    assert row.detail == "installed, and Claude Code's settings turn it off here"
    assert not reported((row,)).ok
