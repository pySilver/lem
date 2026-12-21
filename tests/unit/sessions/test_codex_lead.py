"""A task's lead on the agent its session seat names: a Codex seat opens Codex off the shared
daemon on the seat's model and effort (criterion 2), and so does the plan talk's Codex defender;
a Claude seat named in the settings opens the line of `main` (criterion 3). The brainstorm's
companion on Codex, or its Codex fallback, gets the same line, its first prompt the task's
`brainstorm-brief.md` (`docs/plans/2026-12-17-codex-brainstorm-seat.md`, task 1, criterion 1)."""

import shlex
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

import msgspec
import pytest

from lem.adapters import claude_texts, codex_launch, codex_plugins
from lem.app.harnesses import Harnesses
from lem.app.sessions import opening, pair_seat, seats
from lem.kernel import paths
from lem.ports.place import Place
from lem.store import tasks
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from fakes.harness import FakeHarness
    from lem.app.sessions.here import Here

SOL = "codex/gpt-6.2-sol:high"
TEAM = ".lem/settings.toml"


def lead_of(tmp_path: Path, seats: str) -> Here:
    """A task whose team file names `seats`, on the real switch of the agents, with Lem's
    Codex plugin installed at `codex-plugin` beside the checkout."""
    place = Place(checkout=tmp_path, home=tmp_path / "home", environ={})
    agents = cast("FakeHarness", Harnesses(place))
    here = here_of(tmp_path, harness=agents)
    made(here)
    (tmp_path / TEAM).write_text(f"[seats]\n{seats}\n")
    return here


def opened(here: Here) -> list[str]:
    """The words of the launch line `lem session open` gives the task's session."""
    task = tasks.read(here.where.state, SLUG).task
    return shlex.split(opening.line_for(here, task, "shape", "new"))


@pytest.fixture
def plugin(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Lem's Codex plugin as Codex lists it."""
    folder = tmp_path / "codex-plugin"
    monkeypatch.setattr(codex_plugins, "installed", lambda *_: folder)
    return folder


def test_a_codex_session_seat_opens_codex_off_the_daemon_on_its_model_and_effort(
    tmp_path: Path, plugin: Path
) -> None:
    here = lead_of(tmp_path, f'session = "{SOL}"')
    brief = here.folder(SLUG) / "session.md"
    assert opened(here) == [
        f"LEM_HOOK_BIN={Path(sys.executable).with_name('lem-hook')}",
        f"LEM_PLUGIN_ROOT={plugin}",
        "LEM_AGENT=codex",
        f"LEM_TASK={SLUG}",
        f"LEM_SEAT={SOL}",
        "LEM_LAUNCH=1",
        "codex",
        "--no-daemon",
        "--cd",
        str(tmp_path),
        "--model",
        "gpt-6.2-sol",
        "-c",
        "model_reasoning_effort=high",
        "-c",
        'shell_environment_policy.set.LEM_LAUNCH=""',
        f"Read {brief} and follow it.",
    ]


def test_the_lead_and_the_plan_talks_defender_on_codex_both_start_off_the_daemon(
    tmp_path: Path, plugin: Path
) -> None:
    """Lem's one interactive Codex line gives both; the mailbox recipe refuses a Codex the
    shared daemon runs, so neither would get Lem's lines or the reviewer's first turn."""
    here = lead_of(tmp_path, f'session = "{SOL}"\nplanner = "{SOL}"')
    lead = opened(here)
    shown = pair_seat.planner_seat(here, SLUG)
    assert shown.command is not None
    defender = shlex.split(shown.command)
    talk = here.folder(SLUG) / pair_seat.TALK_BRIEF
    assert defender == [
        "codex",
        "--no-daemon",
        "--model",
        "gpt-6.2-sol",
        "-c",
        "model_reasoning_effort=high",
        f"Read {talk} and follow it.",
    ]
    for words in (lead, defender):
        start = words.index(codex_launch.AGENT)
        assert words[start + 1] == codex_launch.NO_DAEMON


def test_a_claude_seat_named_in_the_settings_opens_the_launch_line_of_main(
    tmp_path: Path,
) -> None:
    """The project's Claude seat gets the standing texts and reads of the installed
    prompts for its workers. A Claude defender gets no line of Lem's."""
    here = lead_of(
        tmp_path, 'session = "claude/opus:high"\nplanner = "claude/opus:high"'
    )
    brief = here.folder(SLUG) / "session.md"
    texts = claude_texts.file_of(paths.root(), tmp_path / "home")
    assert opened(here) == [
        "LEM_PLUGIN_ROOT=",
        "CLAUDE_PLUGIN_ROOT=",
        f"LEM_TASK={SLUG}",
        "LEM_LAUNCH=1",
        "claude",
        "--model",
        "opus",
        "--effort",
        "high",
        "--plugin-dir",
        str(paths.root()),
        "--allowedTools",
        f"Read(/{paths.root()}/skills/**)",
        f"Read(/{paths.root()}/agents/**)",
        "--append-system-prompt-file",
        str(texts),
        "--exclude-dynamic-system-prompt-sections",
        f"Read {brief} and follow it.",
    ]
    assert pair_seat.planner_seat(here, SLUG).command is None


ASTRA = "codex/gpt-6.3-astra:high"
# The brief the brainstorm's companion reads first (`harness/claude-code/brainstorm.md`, step 2).
BRAINSTORM_BRIEF = "brainstorm-brief.md"


def words_of(command: object) -> list[str] | None:
    """The words of a line `lem seat show` prints, None for a null one."""
    return shlex.split(command) if isinstance(command, str) else None


@pytest.mark.parametrize(
    ("named", "seat", "fallback", "on_codex"),
    [
        (f'brainstorm = "{ASTRA}"', ASTRA, "claude/opus:high", "command"),
        (f'fallback = "{ASTRA}"', "claude/fable:high", ASTRA, "fallback_command"),
    ],
    ids=("codex-seat", "codex-fallback"),
)
def test_a_brainstorm_seat_or_fallback_on_codex_gets_lems_codex_line_with_its_brief(
    tmp_path: Path, *, named: str, seat: str, fallback: str, on_codex: str
) -> None:
    """`lem seat show SLUG brainstorm` of a seat on Codex, or of a Claude seat with a Codex
    fallback: the Codex one gets Lem's one interactive Codex line on Astra at high, off the
    daemon, its first prompt the task's brainstorm brief; the Claude one gets a null line, and
    a fallback of either agent may open the brainstorm in its place."""
    here = lead_of(tmp_path, named)
    found = msgspec.to_builtins(seats.brainstorm_seat(here, SLUG))
    brief = here.folder(SLUG) / BRAINSTORM_BRIEF
    astra = [
        "codex",
        "--no-daemon",
        "--model",
        "gpt-6.3-astra",
        "-c",
        "model_reasoning_effort=high",
        f"Read {brief} and follow it.",
    ]
    assert (found["seat"], found["agent"], found["fallback"]) == (
        seat,
        seat.split("/", maxsplit=1)[0],
        fallback,
    )
    lines = {key: words_of(found.get(key)) for key in ("command", "fallback_command")}
    assert lines == {
        "command": None,
        "fallback_command": None,
        on_codex: astra,
    }
