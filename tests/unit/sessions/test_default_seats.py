"""A project that sets no seat starts every seat on Claude Code, as `main` does: the same seat
for each role, the same launch line for the task's session, the builders on Lem's own agents,
and the same rows of `lem doctor`."""

import shlex
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast, get_args

import pytest

from fakes.repo import run_git
from lem.adapters import claude_texts, codex_plugins, harness_claude, harness_codex
from lem.app.harnesses import Harnesses
from lem.app.sessions import seating
from lem.cli.doctor import active
from lem.cli.doctor.machine_parts import MACHINE_PARTS
from lem.cli.doctor.tool_parts import TOOL_PARTS
from lem.kernel import paths
from lem.ports.harness import Seat
from lem.ports.place import Place
from lem.settings.places import DEFAULT

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.doctor.look import Look

# Each role on Lem's one seat by default; the brainstorm's default is Fable, which
# `test_with_no_file_every_value_is_lems_default` of the settings holds.
ROLES = tuple(
    role
    for role in get_args(seating.Role.__value__)
    if role not in {"fallback", "brainstorm"}
)


def checkout_of(tmp_path: Path) -> Path:
    """A main checkout with Lem's folder and no settings file: a real, empty repository on
    `main`, since the reader of the team's file asks git for the base's committed file."""
    checkout = tmp_path / "repo"
    checkout.mkdir(parents=True)
    run_git(checkout, "init", "--quiet", "--initial-branch=main")
    (checkout / ".lem").mkdir()
    return checkout


@pytest.mark.parametrize("role", ROLES)
def test_each_role_of_a_project_that_sets_no_seat_is_claude_code_on_lems_seat(
    tmp_path: Path, role: seating.Role
) -> None:
    shown = seating.seat_of(role, checkout_of(tmp_path), tmp_path / "home")
    assert (shown.agent, shown.model, shown.effort) == ("claude", "opus", "high")
    assert shown.source == DEFAULT


def test_the_session_of_a_project_that_sets_no_seat_has_the_launch_line_of_main(
    tmp_path: Path,
) -> None:
    checkout = checkout_of(tmp_path)
    home = tmp_path / "home"
    brief = checkout / ".lem" / "state" / "tasks" / "gift-note" / "session.md"
    place = Place(checkout=checkout, home=home, environ={"HOME": str(tmp_path)})
    seat = seating.seat_of("session", checkout, home).selected()
    line = Harnesses(place).launch(seat, str(brief), checkout, None)
    texts = claude_texts.file_of(paths.root(), home)
    assert shlex.split(line) == [
        "LEM_PLUGIN_ROOT=",
        "CLAUDE_PLUGIN_ROOT=",
        "LEM_TASK=gift-note",
        "LEM_LAUNCH=1",
        "claude",
        "--model",
        "opus",
        "--effort",
        "high",
        "--allowedTools",
        f"Read(/{paths.root()}/skills/**)",
        f"Read(/{paths.root()}/agents/**)",
        "--append-system-prompt-file",
        str(texts),
        "--exclude-dynamic-system-prompt-sections",
        f"Read {brief} and follow it.",
    ]


def test_each_seat_goes_to_the_harness_of_its_agent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    place = Place(checkout=tmp_path, home=tmp_path / "home", environ={})
    harnesses = Harnesses(place)
    assert isinstance(harnesses.harness("claude"), harness_claude.ClaudeHarness)
    assert isinstance(harnesses.harness("codex"), harness_codex.CodexHarness)
    monkeypatch.setattr(codex_plugins, "installed", lambda *_: tmp_path / "plugin")
    brief = tmp_path / ".lem" / "state" / "tasks" / "gift-note" / "session.md"
    line = harnesses.launch(Seat(agent="codex"), str(brief), tmp_path, None)
    assert "codex" in shlex.split(line)
    assert "claude" not in shlex.split(line)


def test_lem_doctor_of_a_project_that_sets_no_seat_has_the_parts_of_main(
    tmp_path: Path,
) -> None:
    checkout = checkout_of(tmp_path)
    look = SimpleNamespace(folder=checkout, environ={"HOME": str(tmp_path)})
    common = (*TOOL_PARTS, *MACHINE_PARTS)
    assert tuple(active.parts(cast("Look", look), common)) == common
