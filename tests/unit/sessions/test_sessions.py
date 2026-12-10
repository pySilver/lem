"""The table test `sessions` of the merged list: a hand-over that refuses a stale, wrong-phase,
same-phase or other task's file (C180), one session while it lives (C181), no focus and no
select or close from the server (C182), no close of a session that is not the task's or that the
owner looks at (C184), a tree with no result that is "cannot read" (X100), and a close that never
takes an entry with no selected mark as unselected (the plan's criterion 2). And X079: the
copied talk writes only `talk.md` in the state folder, whose ignore file holds `*`.

The rows of the agterm adapter run it against the stand-in of `agtermctl`
(`tests/contract/agterm_standin.py`), so the tree is decoded as Lem decodes agterm's own.
"""

import dataclasses
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from contract.agterm_standin import Standin, install
from fakes import sessions as on_record
from fakes.records import MOMENT
from lem.adapters import terminal_agterm
from lem.adapters.agterm_tree import nodes_of
from lem.adapters.claude_talk import Turn
from lem.app.sessions import acts, closing, closing_job, handing, log, opening, talking
from lem.board.acts import going
from lem.board.duties import runner
from lem.board.duties.memory import Kept
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.ports.harness import Signs, Transcript
from lem.ports.place import Place
from lem.ports.terminal import Opening, Pane, Unreadable
from lem.records.journal.task import OwnerAct
from lem.records.sessions import SessionLine
from lem.store import tasks
from unit.board.duties.world import duty_of
from unit.sessions.harness import SigningHarness
from unit.sessions.terminal import LookingTerminal, with_caller
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from lem.app.sessions.here import Here

LATER = MOMENT + timedelta(minutes=5)
QUIET = MOMENT + timedelta(minutes=45)
EXPORT = "export-notes"
HANDOFF = """task: gift-note · from shape · written: 2026-11-25T10:07Z

## Settled

- the criteria

## Open

none

## Next step

Plan the column.

## Failed

none

## Changed files

none
"""
OWNER = {"id": "S-MINE", "name": "main", "workspace": "W-1", "active": True}
# The words of a refusal of a close whose session agterm gave no selected mark.
NO_MARK = "agterm gave no selected mark for the session"


def never_waits(every: float) -> None:
    """A pause of a close that must not wait: the case fails when the close waits."""
    message = f"the close waited {every} s"
    raise AssertionError(message)


def owner_selects(terminal: LookingTerminal, session: str) -> None:
    """The owner selects `session` in agterm, which no call of Lem's makes."""
    for name, pane in terminal.panes.items():
        terminal.panes[name] = replace(pane, selected=name == session)


def closes_of(here: Here, slug: str = SLUG) -> list[tuple[str, str]]:
    """Each close of the task on record: its session and why."""
    found = log.read(here.folder(slug))
    return [(act.session, act.why) for act in found if isinstance(act, acts.Close)]


def opened_in(tmp_path: Path, terminal: LookingTerminal | None = None) -> Here:
    """`gift-note` in its shape, with its first session `session-1` open at MOMENT."""
    here = here_of(tmp_path, terminal or with_caller())
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    return here


def building(here: Here) -> Here:
    """The task's record after the owner's yes: the build, with its lead; the command runs in
    the shape's session `session-1`."""
    current = tasks.read(here.where.state, SLUG)
    task = replace(current.task, status="building", lead="session")
    tasks.update(
        here.where.state,
        SLUG,
        lambda before: replace(before, task=task),
        current.revision,
    )
    return dataclasses.replace(here, caller="session-1")


def handed_with(tmp_path: Path, text: str, *, build: bool = True) -> str:
    """The code of the refusal of `lem session next` with `text` as `handoff.md`, after the
    shape (`build`) or in it; no second session opened."""
    terminal = with_caller()
    here = opened_in(tmp_path, terminal)
    here = building(here) if build else dataclasses.replace(here, caller="session-1")
    (here.folder(SLUG) / "handoff.md").write_text(text)
    with pytest.raises(Refusal) as refused:
        handing.hand_on(here, SLUG, same=False, now=LATER)
    assert len(terminal.openings) == 1
    return refused.value.code


def row_c180_stale(tmp_path: Path) -> None:
    """A handoff written before the leaving session opened is an older session's."""
    stale = HANDOFF.replace("10:07Z", "09:07Z")
    assert handed_with(tmp_path, stale) == "handoff-old"


def row_c180_phase(tmp_path: Path) -> None:
    """A handoff from another phase than the one that ends."""
    other = HANDOFF.replace("from shape", "from build")
    assert handed_with(tmp_path, other) == "handoff-phase"


def row_c180_same(tmp_path: Path) -> None:
    """A hand-over while the record still gives the phase of the session that leaves."""
    assert handed_with(tmp_path, HANDOFF, build=False) == "same-phase"


def row_c180_other(tmp_path: Path) -> None:
    """A handoff whose first line names another task."""
    other = HANDOFF.replace("task: gift-note", "task: other-task")
    assert handed_with(tmp_path, other) == "handoff-form"


def row_c181_open(tmp_path: Path) -> None:
    """A second open while the first session lives gives that session and opens none."""
    terminal = with_caller()
    here = opened_in(tmp_path, terminal)
    again = opening.open_session(here, SLUG, "dead", None, LATER)
    assert (again.session, again.already) == ("session-1", True)
    assert len(terminal.openings) == 1


def owner_acts(here: Here) -> int:
    """How many of the owner's acts the task's journal holds."""
    journal = tasks.read(here.where.state, SLUG).journal
    return sum(isinstance(entry, OwnerAct) for entry in journal)


def row_c181_board(tmp_path: Path) -> None:
    """The board's click opens a session for a task none carries, and the next click goes to
    it, with no second open and no second act of the owner on record."""
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, status="shaping")
    first = going.gone_to(here, SLUG, "local", MOMENT)
    assert "A session of the task opened in agterm" in first
    assert len(terminal.openings) == 1
    assert going.gone_to(here, SLUG, "local", LATER) == going.SWITCHED
    assert len(terminal.openings) == 1
    assert owner_acts(here) == 1


def agterm_of(standin: Standin) -> terminal_agterm.AgtermTerminal:
    """The agterm adapter on the stand-in, as `lem` binds it for a place."""
    place = Place(
        checkout=standin.folder,
        home=standin.folder / "home",
        environ=standin.environ(),
    )
    return terminal_agterm.bind(place)


def row_c182_flag(tmp_path: Path) -> None:
    """The adapter opens a session with `--no-select`, and the owner's session stays the
    selected one."""
    standin = install(tmp_path / "agterm", [OWNER])
    opening_of = Opening(name=SLUG, cwd=str(tmp_path), command=("claude",))
    made_id = agterm_of(standin).open(opening_of)
    news = [call for call in standin.calls() if call[:2] == ["session", "new"]]
    assert len(news) == 1
    assert "--no-select" in news[0]
    selected = [node["id"] for node in standin.sessions() if node.get("active")]
    assert (selected, made_id) == (["S-MINE"], "S-1")


def signing(here: Here, harness: SigningHarness, slug: str) -> None:
    """The task's session `session-1` with one transcript whose turn ended at MOMENT."""
    line = SessionLine(
        at=MOMENT,
        source="startup",
        claude="c1",
        transcript="t",
        pane="session-1",
        task=slug,
    )
    on_record.append(here.folder(slug), line)
    harness.by_task[slug] = (Transcript(path="t", claude="c1"),)
    harness.signs_of["t"] = Signs(sign=MOMENT, turn="ended")


def row_c182_tick(tmp_path: Path) -> None:
    """One tick of the server's duties over a task that waits for its turn in the queue, one
    whose wake the terminal missed, and one the guard restarts beside its stopped session,
    which the owner has selected: the tick opens and tells, and never selects or closes."""
    terminal, harness = with_caller(), SigningHarness()
    here = here_of(tmp_path, terminal, harness)
    made(here, EXPORT, status="landing", lead="small")
    opening.open_session(here, EXPORT, "new", None, MOMENT)
    signing(here, harness, EXPORT)
    status = acts.Wake(at=QUIET, session="session-1", why="status")
    log.reached(here.folder(EXPORT), status)
    made(here, "missed-task", status="shaping")
    missed = opening.open_session(here, "missed-task", "new", None, QUIET).session
    said = acts.Missed(at=QUIET, session=missed, why="owner", said="no answer")
    log.append(here.folder("missed-task"), said)
    made(here, "first-task", status="landed")
    made(here, "queued-task", status="queued", after=("first-task",))
    owner_selects(terminal, "session-1")
    runner.ticked(duty_of(here, QUIET + timedelta(minutes=10), Kept()))
    assert (terminal.select_calls, terminal.close_calls) == ([], [])
    assert ("session-1", f"lem: {EXPORT} replaced") in terminal.told
    assert (missed, "lem: missed-task owner") in terminal.told
    assert sorted(one.name for one in terminal.openings[2:]) == [EXPORT, "queued-task"]


def row_c184_not_the_tasks(tmp_path: Path) -> None:
    """A close that names a session Lem did not open for the task is refused, before any
    record and any call of the terminal."""
    terminal = with_caller()
    here = opened_in(tmp_path, terminal)
    asked = closing.Closing(slug=SLUG, session="S-MINE", why="ended", every=0.0)
    with pytest.raises(Refusal) as refused:
        closing.close_session(here, asked, never_waits, lambda: LATER)
    assert refused.value.code == "not-the-tasks"
    assert terminal.close_calls == []
    assert closes_of(here) == []


class Bounded(LookingTerminal):
    """A terminal that fails the case at the 20th read of its list: a close that never ends
    turns the case red instead of holding the run."""

    reads: int = 0

    def sessions(self) -> tuple[Pane, ...] | Unreadable:
        self.reads += 1
        assert self.reads < 20, "the close looked 20 times and never ended"
        return super().sessions()


def row_c184_selected(tmp_path: Path) -> None:
    """A close of the session the owner looks at is refused, with no call of the terminal and
    no record; with `--when-unselected` it waits, and closes once he left it."""
    terminal = Bounded(panes=with_caller().panes)
    here = opened_in(tmp_path, terminal)
    owner_selects(terminal, "session-1")
    asked = closing.Closing(slug=SLUG, why="ended", every=5.0)
    with pytest.raises(Refusal) as refused:
        closing.close_session(here, asked, never_waits, lambda: LATER)
    assert refused.value.code == "selected"
    assert (terminal.close_calls, closes_of(here)) == ([], [])

    def he_leaves(every: float) -> None:
        assert terminal.close_calls == []
        owner_selects(terminal, "S-MINE")

    waits = replace(asked, when_unselected=True)
    got = closing.close_session(here, waits, he_leaves, lambda: LATER)
    assert got.closed is True
    assert terminal.close_calls == [("session-1", True)]


def row_c184_adapter(tmp_path: Path) -> None:
    """The adapter's close with `when_unselected` of the session agterm gives as selected sends
    no `session close`."""
    standin = install(tmp_path / "agterm", [OWNER])
    agterm_of(standin).close("S-MINE", when_unselected=True)
    assert [call for call in standin.calls() if call[:2] == ["session", "close"]] == []
    assert [node["id"] for node in standin.sessions()] == ["S-MINE"]


def row_c184_unmarked(tmp_path: Path) -> None:
    """The adapter's close with `when_unselected` of a session that agterm lists with no
    `active` key sends no `session close`: an unknown mark is never read as not selected."""
    job = {"id": "S-JOB", "name": "night", "workspace": "W-1"}
    standin = install(tmp_path / "agterm", [OWNER, job])
    agterm_of(standin).close("S-JOB", when_unselected=True)
    unclosed(standin, "S-JOB")


def row_x100(_tmp_path: Path) -> None:
    """agterm's answer with no `result` is "cannot read", never a tree of no sessions; an
    answer with an empty tree is no sessions."""
    with pytest.raises(Unanswered, match="printed no tree"):
        nodes_of('{"ok": true}')
    assert nodes_of('{"result": {"tree": {"workspaces": []}}}') == ()


class BoundedAgterm(terminal_agterm.AgtermTerminal):
    """The agterm adapter that fails the case at the 20th read of its list, as `Bounded`
    does: a guarded close that closes nothing and looks again never ends otherwise."""

    reads: int = 0

    def sessions(self) -> tuple[Pane, ...] | Unreadable:
        self.reads += 1
        assert self.reads < 20, "the close looked 20 times and never ended"
        return super().sessions()


def unmarked(tmp_path: Path, *nodes: Mapping[str, object]) -> tuple[Standin, Here]:
    """A workspace on the stand-in, with the owner's own selected session and `nodes`, which
    agterm gives with no `active` key; the adapter reads its list 19 times at most."""
    here = here_of(tmp_path / "repo")
    standin = install(tmp_path / "agterm", [OWNER, *nodes])
    bounded = BoundedAgterm(agterm_of(standin).environ)
    ports = dataclasses.replace(here.ports, terminal=bounded)
    return standin, dataclasses.replace(here, ports=ports)


def unclosed(standin: Standin, session: str) -> None:
    """No `session close` reached the stand-in, and `session` is still listed."""
    assert [call for call in standin.calls() if call[:2] == ["session", "close"]] == []
    assert session in [node["id"] for node in standin.sessions()]
    assert "active" not in next(n for n in standin.sessions() if n["id"] == session)


def row_c2_task(tmp_path: Path) -> None:
    """A guarded close of the session of export-notes, which the stand-in's `session new`
    made with no `active` key, is refused, with no close and no record."""
    standin, here = unmarked(tmp_path)
    made(here, EXPORT, status="building")
    news = Opening(name=EXPORT, cwd=str(tmp_path), command=("claude",))
    session = here.ports.terminal.open(news)
    assert session == "S-1"
    noted = acts.Open(at=MOMENT, session=session, name=EXPORT, phase="build", why="new")
    log.append(here.folder(EXPORT), noted)
    asked = closing.Closing(slug=EXPORT, why="ended", when_unselected=True, every=5.0)
    with pytest.raises(Refusal) as refused:
        closing.close_session(here, asked, never_waits, lambda: LATER)
    assert refused.value.code == "terminal"
    assert NO_MARK in refused.value.why
    assert "S-1" in refused.value.why
    unclosed(standin, "S-1")
    assert closes_of(here, EXPORT) == []


def row_c2_job(tmp_path: Path) -> None:
    """The close of a scheduled job's session that agterm lists with no selected mark is
    refused the same way, with no close."""
    night = ["/usr/local/bin/claude", "/lem night"]
    job = {"id": "S-JOB", "name": "night", "workspace": "W-1", "foreground": night}
    standin, here = unmarked(tmp_path, job)
    with pytest.raises(Refusal) as refused:
        closing_job.closed(here.ports.terminal, "S-JOB", 5.0, never_waits)
    assert refused.value.code == "terminal"
    assert NO_MARK in refused.value.why
    unclosed(standin, "S-JOB")


ROWS: dict[str, Callable[[Path], None]] = {
    "C180-stale": row_c180_stale,
    "C180-phase": row_c180_phase,
    "C180-same": row_c180_same,
    "C180-other": row_c180_other,
    "C181-open": row_c181_open,
    "C181-board": row_c181_board,
    "C182-flag": row_c182_flag,
    "C182-tick": row_c182_tick,
    "C184-not-the-tasks": row_c184_not_the_tasks,
    "C184-selected": row_c184_selected,
    "C184-adapter": row_c184_adapter,
    "C184-unmarked": row_c184_unmarked,
    "X100": row_x100,
    "C2-task": row_c2_task,
    "C2-job": row_c2_job,
}


@pytest.mark.parametrize("row", ROWS)
def test_sessions(row: str, tmp_path: Path) -> None:
    ROWS[row](tmp_path)


def test_x079_the_copied_talk_writes_only_talk_md_in_the_state_folder(
    tmp_path: Path,
) -> None:
    """With the state folder's ignore file gone, the copy of the talk makes it again with `*`
    and adds no file but `talk.md`."""
    here = here_of(tmp_path)
    made(here)
    state = here.where.state
    ignore = state / ".gitignore"
    ignore.unlink()
    before = {path.relative_to(state) for path in state.rglob("*")}
    turns = (
        Turn(who="owner", at="2026-11-25T10:00:00Z", text="add a gift note"),
        Turn(who="lem", at="2026-11-25T10:00:10Z", text="Which page?"),
    )
    talking.copied(here, SLUG, turns, ("add a gift", ()))
    after = {path.relative_to(state) for path in state.rglob("*")}
    talk = here.folder(SLUG).relative_to(state) / talking.TALK
    assert after - before == {talk, ignore.relative_to(state)}
    assert ignore.read_text() == "*\n"
