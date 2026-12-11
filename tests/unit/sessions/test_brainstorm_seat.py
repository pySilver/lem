"""The seat of a task's brainstorm and its fallback, as `lem seat show SLUG brainstorm` gives
them: the settings' fallback when its agent is `claude` and it is not the brainstorm's own seat,
else null, by the rule the other roles' stand-ins keep (`app/sessions/seats.py`;
`docs/plans/2026-12-10-brainstorm-before-the-interview.md`, criteria 5 and 6)."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.app.sessions import seats
from lem.kernel.errors import Refusal
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

TEAM = ".lem/settings.toml"


def with_seats(tmp_path: Path, lines: str) -> Here:
    """A workspace whose team's file writes `lines` under `[seats]`, with one task."""
    here = here_of(tmp_path / "checkout")
    (here.where.checkout / TEAM).write_text(f"[seats]\n{lines}")
    made(here, status="shaping")
    return here


def test_the_brainstorm_sits_on_fable_with_opus_as_its_fallback_by_default(
    tmp_path: Path,
) -> None:
    shown = seats.brainstorm_seat(with_seats(tmp_path, ""), SLUG)
    said = msgspec.json.decode(msgspec.json.encode(shown))
    assert said == {
        "agent": "claude",
        "model": "fable",
        "effort": "high",
        "seat": "claude/fable:high",
        "source": "Lem's default",
        "fallback": "claude/opus:high",
    }


def test_the_brainstorm_takes_the_seat_and_the_fallback_the_files_name(
    tmp_path: Path,
) -> None:
    lines = "brainstorm = 'claude/opus:max'\nfallback = 'claude/sonnet:high'\n"
    shown = seats.brainstorm_seat(with_seats(tmp_path, lines), SLUG)
    assert (shown.seat, shown.source, shown.fallback) == (
        "claude/opus:max",
        TEAM,
        "claude/sonnet:high",
    )


@pytest.mark.parametrize(
    "lines",
    [
        "fallback = false\n",
        "fallback = 'codex/gpt-6.2-sol:high'\n",
        "brainstorm = 'claude/opus:high'\nfallback = 'claude/opus:high'\n",
    ],
    ids=["off", "codex", "the-brainstorms-own-seat"],
)
def test_the_brainstorm_has_no_fallback_when_none_of_claude_can_stand_in(
    tmp_path: Path, lines: str
) -> None:
    shown = seats.brainstorm_seat(with_seats(tmp_path, lines), SLUG)
    said = msgspec.json.decode(msgspec.json.encode(shown))
    assert said["fallback"] is None


def test_a_brainstorm_seat_of_codex_is_refused_inside_a_task(tmp_path: Path) -> None:
    here = with_seats(tmp_path, "brainstorm = 'codex/gpt-6.2-astra:high'\n")
    with pytest.raises(Refusal) as caught:
        seats.brainstorm_seat(here, SLUG)
    assert "the brainstorm runs in Claude Code only" in caught.value.why
