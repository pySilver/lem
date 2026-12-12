"""`lem session place SLUG`: whether `/lem new` asks the owner where the shape runs, and the line
it asks, before `lem task open` (`docs/plans/2026-12-11-shape-here-or-new-session.md`, task 3).

In a session of agterm that shapes no task it asks, and the line names the slug; when the model of
the newest assistant turn of his transcript is not the model `seats.session` names, the line names
both, and a transcript that does not read gives no model part and says so (criterion 1). A task's
own session, and the session that carries a task in its here shape, are asked nothing
(criterion 6); a session whose here shape ended is his again, and is asked.
"""

from typing import TYPE_CHECKING, NamedTuple

import msgspec
import pytest

from fakes.records import MOMENT
from lem.app.sessions import acts, log, shape_place
from unit.sessions.terminal import CALLER
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

SLUG = "auto-release-on-merge"
OTHER = "export-notes"
TALK = "talk-1"


class Seated(NamedTuple):
    """The models of his transcript's assistant turns, oldest first (none: no transcript reads);
    the seat of `seats.session`; and whether the line names both models."""

    models: tuple[str, ...]
    seat: str
    switch: bool


def workspace(tmp_path: Path, seat: str = "claude/opus:high") -> Here:
    """A workspace whose team's file seats the session on `seat`; the command runs in the
    owner's own session of agterm, `S-MINE`."""
    here = here_of(tmp_path / "checkout")
    (here.where.checkout / ".lem" / "settings.toml").write_text(
        f"[seats]\nsession = '{seat}'\n"
    )
    return here


def transcript(tmp_path: Path, models: tuple[str, ...]) -> dict[str, str]:
    """His Claude Code session's transcript, a prompt of his then one assistant turn for each
    model of `models`, and the environment that names it."""
    config = tmp_path / "claude"
    folder = config / "projects" / "-work"
    folder.mkdir(parents=True)
    prompt = {
        "type": "user",
        "timestamp": "2026-11-25T10:00:00Z",
        "origin": {"kind": "human"},
        "message": {"role": "user", "content": "how do the releases go?"},
    }
    turns = [
        {
            "type": "assistant",
            "timestamp": f"2026-11-25T10:0{index + 1}:00Z",
            "message": {
                "model": model,
                "role": "assistant",
                "content": [{"type": "text", "text": "They go by hand."}],
            },
        }
        for index, model in enumerate(models)
    ]
    lines = (msgspec.json.encode(record) for record in (prompt, *turns))
    (folder / f"{TALK}.jsonl").write_bytes(b"\n".join(lines) + b"\n")
    return {
        "CLAUDE_CODE_SESSION_ID": TALK,
        "CLAUDE_CONFIG_DIR": str(config),
    }


def shaped_here(here: Here, *, ended: bool) -> None:
    """The task auto-release-on-merge, whose shape runs in his session, `S-MINE`; with `ended`,
    the shape ended and its close let his session go."""
    made(here, SLUG, status="shaping")
    opened = acts.Open(
        at=MOMENT,
        session=CALLER.id,
        name=CALLER.name,
        phase="shape",
        why=acts.HERE,
        workspace=CALLER.workspace,
        pane="left",
    )
    log.append(here.folder(SLUG), opened)
    if ended:
        close = acts.Close(at=MOMENT, session=CALLER.id, why="ended")
        log.append(here.folder(SLUG), close)


@pytest.mark.parametrize(
    "seated",
    [
        Seated(models=("claude-sonnet-5-5",), seat="claude/opus:high", switch=True),
        Seated(models=("claude-opus-5-5",), seat="claude/opus:high", switch=False),
        Seated(
            models=("claude-sonnet-5-5", "claude-opus-5-5"),
            seat="claude/opus:high",
            switch=False,
        ),
        Seated(models=("claude-opus-5-5",), seat="claude/opus[1m]:high", switch=False),
        Seated(models=("claude-opus-5-5[1m]",), seat="claude/opus:high", switch=False),
        Seated(models=("claude-sonnet-5-5",), seat="claude:high", switch=False),
        Seated(
            models=("claude-opus-5-5",),
            seat="claude/claude-opus-5-5:high",
            switch=False,
        ),
        Seated(
            models=("claude-opus-5-5",), seat="claude/claude-opus-5:high", switch=True
        ),
        Seated(models=(), seat="claude/opus:high", switch=False),
    ],
    ids=[
        "sonnet-on-an-opus-seat",
        "opus-on-an-opus-seat",
        "the-newest-turn-gives-the-model",
        "a-bracketed-suffix-of-the-seat",
        "a-bracketed-suffix-of-the-transcript",
        "a-seat-that-names-no-model",
        "a-seat-that-names-the-full-id",
        "a-seat-that-names-another-full-id",
        "a-transcript-that-does-not-read",
    ],
)
def test_a_session_that_shapes_no_task_is_asked_with_the_models_when_they_differ(
    tmp_path: Path, seated: Seated
) -> None:
    """Criterion 1: the line names the slug, and names his session's model and the seat's only
    when the two differ; a transcript that does not read gives no model part, and says why."""
    here = workspace(tmp_path, seated.seat)
    environ = transcript(tmp_path, seated.models) if seated.models else {}
    placed = shape_place.place(here, SLUG, {"HOME": str(tmp_path), **environ})
    assert placed.asks is True
    assert placed.line is not None
    assert SLUG in placed.line
    assert placed.switch is seated.switch
    assert (placed.unread is None) is bool(seated.models)
    if seated.models:
        assert (seated.models[-1] in placed.line) is seated.switch
    if seated.switch:
        assert seated.seat.split("/")[1].split(":")[0] in placed.line


class Caller(NamedTuple):
    """What the session that types `/lem new export notes` carries: its environment's
    `LEM_TASK`, and the here shape of auto-release-on-merge on record (None: no such task;
    True: its shape ended); and whether it is asked."""

    task: str | None
    shape_ended: bool | None
    asks: bool


@pytest.mark.parametrize(
    "caller",
    [
        Caller(task=SLUG, shape_ended=None, asks=False),
        Caller(task=None, shape_ended=False, asks=False),
        Caller(task=None, shape_ended=True, asks=True),
    ],
    ids=[
        "a-tasks-own-session",
        "the-session-of-a-here-shape",
        "a-session-whose-here-shape-ended",
    ],
)
def test_a_session_that_shapes_a_task_is_asked_nothing(
    tmp_path: Path, caller: Caller
) -> None:
    """Criterion 6: `/lem new export notes` in a task's own session, or in the session of the
    here shape of auto-release-on-merge, asks no "here or new"; once that shape ended, his
    session is his again."""
    here = workspace(tmp_path)
    if caller.shape_ended is not None:
        shaped_here(here, ended=caller.shape_ended)
    environ = {"HOME": str(tmp_path)}
    if caller.task is not None:
        environ["LEM_TASK"] = caller.task
    placed = shape_place.place(here, OTHER, environ)
    assert placed.asks is caller.asks
