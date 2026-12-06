"""Open, next, close and list of a task's session, on the fake terminal and harness: the brief,
the launch line, no focus, the record of each open and close, and each refusal."""

import dataclasses
from datetime import timedelta
from typing import TYPE_CHECKING, Any

import msgspec
import pytest

from fakes import sessions as on_record
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT, record
from lem.app.sessions import acts, brief, closing, handing, listing, log, opening, seen
from lem.app.sessions.here import Here
from lem.cli import version_guard
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.ports.harness import Seat, Signs, Transcript
from lem.ports.terminal import Opening, Pane
from lem.records.holds import Parked
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing
from lem.records.sessions import SessionLine
from lem.records.task import Shape
from lem.records.work import Span
from lem.store import places, steps, tasks
from unit.sessions.harness import SigningHarness
from unit.sessions.terminal import CALLER, with_caller
from unit.sessions.terminal import LookingTerminal as FakeTerminal

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.harness import FakeHarness
    from lem.records.record import Record
    from lem.records.task import Status

SLUG = "gift-note"
LATER = MOMENT + timedelta(minutes=5)
HANDOFF = """<!-- lem: old form -->
task: gift-note · from shape · written: 2026-11-25T10:07Z

<!-- a comment of the template -->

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


def here_of(
    checkout: Path,
    terminal: FakeTerminal | None = None,
    harness: FakeHarness | None = None,
) -> Here:
    """A workspace in `checkout` with Lem set up, on fakes."""
    (checkout / ".git").mkdir(parents=True, exist_ok=True)
    (checkout / ".lem").mkdir(exist_ok=True)
    places.state_of(checkout)
    git = ModelGit(checkout=checkout)
    ports = fake_ports(git, LocalForge(remote=git), terminal or with_caller(), harness)
    return Here(where=places.workspace(checkout), ports=ports, caller="S-MINE")


def made(here: Here, slug: str = SLUG, **fields: object) -> Record:
    """A task of the workspace, with `fields` over a queued one."""
    return tasks.create(here.where.state, record(slug, **fields))


def test_open_writes_the_brief_and_opens_in_the_main_checkout_in_the_callers_workspace(
    tmp_path: Path,
) -> None:
    terminal, harness = with_caller(), SigningHarness()
    here = here_of(tmp_path, terminal, harness)
    made(here)
    got = opening.open_session(here, SLUG, "new", None, MOMENT)
    assert (got.session, got.phase, got.already) == ("session-1", "shape", False)
    path = here.folder(SLUG) / brief.BRIEF
    text = path.read_text().splitlines()
    assert text[0] == brief.FIRST
    assert text[2:] == [
        f"task: {SLUG}",
        "phase: shape",
        "opened because: new",
        f"task directory: {here.folder(SLUG)}",
        f"main checkout: {tmp_path}",
        "worktree: none yet",
    ]
    # Lem's default seat of a task's session, `claude/opus:high` (the owner, 2026-11-22)
    seat = Seat(agent="claude", model="opus", effort="high")
    assert harness.launches == [(seat, str(path), tmp_path, paths.root())]
    assert [(o.name, o.cwd, o.command, o.workspace) for o in terminal.openings] == [
        (SLUG, str(tmp_path), ("claude-1",), "W-1")
    ]
    assert [line.session for line in log.read(here.folder(SLUG))] == ["session-1"]
    assert not any(pane.selected for pane in terminal.panes.values())


class LosingTerminal(FakeTerminal):
    """A terminal that stops answering once it made a session."""

    def open(self, opening: Opening) -> str:
        made = super().open(opening)
        self.unreadable = "agterm stopped answering"
        return made


def test_a_session_made_is_on_record_before_the_terminal_is_asked_again(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path, LosingTerminal(panes={CALLER.id: CALLER}))
    made(here)
    got = opening.open_session(here, SLUG, "new", None, MOMENT)
    assert [line.session for line in log.read(here.folder(SLUG))] == [got.session]


def test_a_second_open_gives_the_session_that_runs(tmp_path: Path) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here)
    opening.open_session(here, SLUG, "new", None, MOMENT)
    again = opening.open_session(here, SLUG, "dead", None, LATER)
    assert (again.session, again.already) == ("session-1", True)
    assert len(terminal.openings) == 1
    assert again.said() == f"{SLUG} already runs in the session `{SLUG}`"
    terminal.close("session-1", when_unselected=False)
    fresh = opening.open_session(here, SLUG, "dead", None, LATER)
    assert (fresh.session, fresh.already) == ("session-2", False)


def test_a_new_session_goes_to_the_workspace_of_the_tasks_newest(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    terminal.panes["S-HIS"] = Pane(id="S-HIS", name="notes", workspace="W-2")
    here = here_of(tmp_path, terminal)
    made(here)
    old = acts.Open(
        at=MOMENT, session="S-OLD", name=SLUG, phase="shape", why="new", workspace="W-2"
    )
    log.append(here.folder(SLUG), old)
    got = opening.open_session(here, SLUG, "dead", None, LATER)
    assert terminal.openings[-1].workspace == "W-2"
    assert got.workspace == "W-2"


@pytest.mark.parametrize(
    ("fields", "code"),
    [
        ({"hold": Parked(since=MOMENT)}, "parked"),
        ({"status": "landed"}, "ended"),
        ({"after": ("first-task",)}, "queued-after"),
        ({"after": ("never-made",)}, "queued-after"),
    ],
)
def test_open_refuses_a_task_that_gets_no_session_now(
    tmp_path: Path, fields: dict[str, Any], code: str
) -> None:
    here = here_of(tmp_path)
    made(here, "first-task", status="building")
    made(here, **fields)
    with pytest.raises(Refusal) as refused:
        opening.open_session(here, SLUG, "new", None, MOMENT)
    assert refused.value.code == code
    assert log.read(here.folder(SLUG)) == ()


def test_open_refuses_a_task_that_is_not_there_and_a_terminal_that_does_not_read(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path, FakeTerminal(unreadable="agterm does not answer"))
    with pytest.raises(Refusal, match="no task gift-note"):
        opening.open_session(here, SLUG, "new", None, MOMENT)
    made(here)
    with pytest.raises(Refusal, match="agterm does not answer"):
        opening.open_session(here, SLUG, "new", None, MOMENT)


@pytest.mark.parametrize(
    "said",
    [
        "tree gave no answer in 30 s",
        (
            "Error: connect(/Users/o/Library/Application Support/agterm/agterm.sock) "
            "failed: No such file or directory — agterm may be stopped or unable to accept "
            "connections"
        ),
    ],
    ids=["no answer in 30 s", "no socket"],
)
def test_a_list_agterm_does_not_give_says_agterms_words_and_asks_only_a_run_again(
    tmp_path: Path, said: str
) -> None:
    """The input of the server's log (2026-12-01, three times, agterm ran each time) and of a
    `lem` command where no agterm takes the socket: the refusal says what agterm said, and asks
    no check of agterm."""
    here = here_of(tmp_path, FakeTerminal(unreadable=said))
    with pytest.raises(seen.Unlisted) as refused:
        seen.listed(here)
    assert (refused.value.code, refused.value.said) == ("terminal", said)
    assert refused.value.why == f"agterm gave no list of its sessions: {said}"
    assert refused.value.fix == "the owner runs this again"
    assert "doctor" not in refused.value.fix
    assert "agterm runs" not in f"{refused.value.why} {refused.value.fix}"


def test_a_queued_task_opens_once_the_task_it_waits_for_landed(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    made(here, "first-task", status="landed")
    made(here, after=("first-task",), lead="builder")
    assert opening.open_session(here, SLUG, "queue", None, MOMENT).phase == "build"


@pytest.mark.parametrize("second", ["shaping", "dropped"])
def test_the_session_refusal_names_all_pending_dependencies(
    tmp_path: Path, second: Status
) -> None:
    here = here_of(tmp_path)
    made(here, "first-task", status="building")
    made(here, "second-task", status=second)
    made(here, "done-task", status="answered")
    made(here, after=("first-task", "second-task", "done-task"))
    with pytest.raises(Refusal) as refused:
        opening.open_session(here, SLUG, "queue", None, MOMENT)
    assert refused.value.code == "queued-after"
    assert "first-task" in refused.value.why
    assert "second-task" in refused.value.why
    assert "done-task" not in refused.value.why
    if second == "dropped":
        assert "the owner's word" in refused.value.why
    else:
        assert "each of first-task and second-task" in refused.value.why


def building(here: Here) -> None:
    """The task's record after the owner's yes: the build, with its lead."""
    current = tasks.read(here.where.state, SLUG)
    shape = Shape(type="feat", why="a column", track="full")
    task = msgspec.structs.replace(
        current.task, status="building", lead="session", shape=shape
    )
    tasks.update(
        here.where.state,
        SLUG,
        lambda before: msgspec.structs.replace(before, task=task),
        current.revision,
    )


def test_next_opens_the_next_phase_after_a_handoff_in_its_form(tmp_path: Path) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    here = dataclasses.replace(here, caller="session-1")
    with pytest.raises(Refusal) as same:
        handing.hand_on(here, SLUG, same=False, now=LATER)
    assert same.value.code == "same-phase"
    assert "--same" in same.value.fix
    building(here)
    with pytest.raises(Refusal, match="is not there"):
        handing.hand_on(here, SLUG, same=False, now=LATER)
    folder = here.folder(SLUG)
    (folder / "handoff.md").write_text(HANDOFF.replace("## Next step", "## Later"))
    with pytest.raises(Refusal, match="it lacks ## Next step"):
        handing.hand_on(here, SLUG, same=False, now=LATER)
    (folder / "handoff.md").write_text(HANDOFF.replace("from shape", "from build"))
    with pytest.raises(
        Refusal, match="is from build, and the phase that ends is shape"
    ):
        handing.hand_on(here, SLUG, same=False, now=LATER)
    (folder / "handoff.md").write_text(HANDOFF.replace("10:07Z", "09:07Z"))
    with pytest.raises(Refusal, match="older session's"):
        handing.hand_on(here, SLUG, same=False, now=LATER)
    (folder / "handoff.md").write_text(HANDOFF)
    got = handing.hand_on(here, SLUG, same=False, now=LATER)
    assert (got.session, got.phase, got.old, got.ended) == (
        "session-2",
        "build",
        "session-1",
        "shape",
    )
    assert got.close == (
        f"lem session close {SLUG} --session session-1 --why handoff --when-unselected"
    )
    opens = [line for line in log.read(folder) if isinstance(line, acts.Open)]
    assert [line.why for line in opens] == ["new", "handoff"]
    assert "phase: build" in (folder / brief.BRIEF).read_text()
    assert terminal.renamed == [("session-1", f"{SLUG} · handed off")]


def test_next_with_same_opens_a_fresh_session_of_the_same_phase(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    here = dataclasses.replace(here, caller="session-1")
    (here.folder(SLUG) / "handoff.md").write_text(HANDOFF)
    got = handing.hand_on(here, SLUG, same=True, now=LATER)
    assert (got.phase, got.ended, got.old) == ("shape", "shape", "session-1")
    with pytest.raises(Refusal, match="no session of other-task"):
        made(here, "other-task")
        handing.hand_on(here, "other-task", same=True, now=LATER)


def spanned(here: Here, *spans: Span) -> None:
    """The task's record with `spans`."""
    current = tasks.read(here.where.state, SLUG)
    task = msgspec.structs.replace(current.task, spans=spans)
    tasks.update(
        here.where.state,
        SLUG,
        lambda before: msgspec.structs.replace(before, task=task),
        current.revision,
    )


def older_plugin(folder: Path) -> Path:
    """A plugin folder of a release before this app's."""
    (folder / ".claude-plugin").mkdir(parents=True)
    (folder / ".claude-plugin" / "plugin.json").write_text('{"version": "0.0.1"}')
    return folder


def test_an_update_hands_the_task_on_in_its_phase_once_no_step_holds_it(
    tmp_path: Path,
) -> None:
    terminal, harness = with_caller(), SigningHarness()
    here = here_of(tmp_path, terminal, harness)
    made(here, status="building", lead="session")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    here = dataclasses.replace(here, caller="session-1")
    folder = here.folder(SLUG)
    (folder / "handoff.md").write_text(HANDOFF.replace("from shape", "from build"))
    with (
        steps.step(here.where.state, SLUG, "checks", MOMENT),
        pytest.raises(Refusal) as checking,
    ):
        handing.hand_on(here, SLUG, same=False, now=LATER, why="update")
    assert checking.value.code == "at-work"
    assert "the step checks of gift-note runs" in checking.value.why
    assert checking.value.fix.startswith("wait until it ends")
    builder = Span(name="task", job="task 1 of 2", start=MOMENT)
    spanned(here, Span(name="lead", by="session", start=MOMENT), builder)
    harness.installed = older_plugin(tmp_path / "plugin-0.0.1")
    with pytest.raises(Refusal) as unfinished:
        handing.hand_on(here, SLUG, same=False, now=LATER, why="update")
    assert unfinished.value.code == "update-unfinished"
    assert "would load Lem's plugin 0.0.1" in unfinished.value.why
    assert "claude plugin update lem@lem --scope project" in unfinished.value.fix
    harness.installed = None
    assert terminal.openings[1:] == []
    got = handing.hand_on(here, SLUG, same=False, now=LATER, why="update")
    assert (got.session, got.phase, got.old, got.ended) == (
        "session-2",
        "build",
        "session-1",
        "build",
    )
    assert got.close == (
        f"lem session close {SLUG} --session session-1 --why handoff --when-unselected"
    )
    assert builder in tasks.read(here.where.state, SLUG).task.spans
    assert harness.loaded[-1] == paths.root()
    opens = [line for line in log.read(folder) if isinstance(line, acts.Open)]
    assert [(line.why, line.phase) for line in opens] == [
        ("new", "build"),
        ("update", "build"),
    ]
    assert terminal.renamed == [("session-1", f"{SLUG} · handed off")]
    lines = (folder / brief.BRIEF).read_text().splitlines()
    assert "opened because: update" in lines
    assert (
        f"read first: the record, `lem task show {SLUG}`, then the handoff, "
        f"{folder / 'handoff.md'}"
    ) in lines


def test_a_hand_over_at_a_change_of_phase_waits_for_the_step_lock_too(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    here = dataclasses.replace(here, caller="session-1")
    (here.folder(SLUG) / "handoff.md").write_text(HANDOFF)
    building(here)
    with (
        steps.step(here.where.state, SLUG, "sync", MOMENT),
        pytest.raises(Refusal, match="the step sync of gift-note runs"),
    ):
        handing.hand_on(here, SLUG, same=False, now=LATER)
    assert handing.hand_on(here, SLUG, same=False, now=LATER).phase == "build"
    lines = (here.folder(SLUG) / brief.BRIEF).read_text().splitlines()
    assert "opened because: handoff" in lines
    assert any(line.startswith("read first: the record") for line in lines)


def test_the_guard_tells_the_session_that_carries_its_task_the_hand_over_and_an_old_one_to_stop(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, status="building", lead="session")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    pane = {"AGTERM_SESSION_ID": "SESSION-1"}
    steps_of = version_guard.fix(tmp_path, SLUG, pane)
    assert f"`task: {SLUG} · from build · written: YYYY-MM-DDTHH:MMZ`" in steps_of
    close = (
        f"lem session close {SLUG} --session SESSION-1 --why handoff --when-unselected"
    )
    assert f"5. Run `{close}` in the background" in steps_of
    assert "lem land next" not in steps_of
    assert version_guard.answers(
        ["session", "close", SLUG, "--session", "session-1"], "SESSION-1"
    )
    assert not version_guard.answers(
        ["session", "close", SLUG, "--why", "handoff"], "SESSION-1"
    )
    assert not version_guard.answers(
        ["session", "close", SLUG, "--session", "session-2"], "SESSION-1"
    )
    (here.folder(SLUG) / "handoff.md").write_text(
        HANDOFF.replace("from shape", "from build")
    )
    handing.hand_on(
        dataclasses.replace(here, caller="session-1"), SLUG, same=True, now=LATER
    )
    stop = version_guard.fix(tmp_path, SLUG, pane)
    assert stop.startswith(f"this session handed {SLUG} over already")
    assert "(session-2)" in stop
    assert f"`{close}`" in stop
    assert "lem session next" not in stop
    landing = msgspec.structs.replace(
        tasks.read(here.where.state, SLUG).task, status="ready"
    )
    current = tasks.read(here.where.state, SLUG)
    tasks.update(
        here.where.state,
        SLUG,
        lambda before: msgspec.structs.replace(before, task=landing),
        current.revision,
    )
    fresh = version_guard.fix(tmp_path, SLUG, {"AGTERM_SESSION_ID": "session-2"})
    assert f"`lem land next {SLUG}`" in fresh
    assert "· from land ·" in fresh


def test_the_guard_tells_an_old_session_of_a_cleaned_task_to_close_its_own_pane_only(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, status="open")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    current = tasks.read(here.where.state, SLUG)
    tasks.update(
        here.where.state,
        SLUG,
        lambda before: msgspec.structs.replace(
            before,
            task=msgspec.structs.replace(before.task, status="landed"),
            landing=Landing(phase="ended"),
        ),
        current.revision,
    )
    pane = {"AGTERM_SESSION_ID": "SESSION-1"}
    stop = version_guard.fix(tmp_path, SLUG, pane)
    close = (
        f"lem session close {SLUG} --session SESSION-1 --why ended --when-unselected"
    )
    assert stop == (
        f"{SLUG} has ended, and its cleanup ran already: nothing of the task is left for "
        "this session or for a fresh one. Do nothing more for the task here: no step, no "
        f"file and no `lem` command, but the close of this session, `{close}`, run in the "
        "background; then stop."
    )
    assert "lem session next" not in stop
    words = ["session", "close", SLUG, "--session", "SESSION-1", "--why", "ended"]
    assert version_guard.answers(words, "SESSION-1")
    asked = closing.Closing(slug=SLUG, why="ended", every=0.0, session="session-1")
    got = closing.close_session(here, asked, lambda _: None, lambda: LATER)
    assert (got.session, got.closed) == ("session-1", True)
    assert terminal.closed == ["session-1"]


def closing_of(**fields: object) -> closing.Closing:
    """A close of the task's newest session, with `fields`."""
    asked = closing.Closing(slug=SLUG, why="handoff", every=0.0)
    return msgspec.structs.replace(asked, **fields)


def test_close_never_closes_the_session_he_looks_at_and_waits_when_told(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here)
    opening.open_session(here, SLUG, "new", None, MOMENT)
    terminal.panes["S-HIS"] = Pane(id="S-HIS", name="notes")
    terminal.select("session-1")
    with pytest.raises(Refusal) as refused:
        closing.close_session(here, closing_of(), lambda _: None, lambda: LATER)
    assert refused.value.code == "selected"
    assert "--when-unselected" in refused.value.fix
    assert terminal.closed == []
    looks: list[float] = []

    def he_leaves(every: float) -> None:
        looks.append(every)
        terminal.select("S-HIS")

    got = closing.close_session(
        here, closing_of(when_unselected=True, every=5.0), he_leaves, lambda: LATER
    )
    assert (got.session, got.closed, looks) == ("session-1", True, [5.0])
    assert terminal.closed == ["session-1"]
    closes = [
        line for line in log.read(here.folder(SLUG)) if isinstance(line, acts.Close)
    ]
    assert [(line.session, line.why, line.at) for line in closes] == [
        ("session-1", "handoff", LATER)
    ]
    again = closing.close_session(here, closing_of(), lambda _: None, lambda: LATER)
    assert again.closed is False
    assert (
        len(
            [
                line
                for line in log.read(here.folder(SLUG))
                if isinstance(line, acts.Close)
            ]
        )
        == 1
    )


def test_close_refuses_a_session_lem_did_not_open_for_the_task(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    made(here)
    with pytest.raises(Refusal, match="no session of gift-note is on record"):
        closing.close_session(here, closing_of(), lambda _: None, lambda: LATER)
    opening.open_session(here, SLUG, "new", None, MOMENT)
    with pytest.raises(Refusal, match="S-HIS is no session of gift-note"):
        closing.close_session(
            here, closing_of(session="S-HIS"), lambda _: None, lambda: LATER
        )


def test_list_gives_each_tasks_newest_session_with_its_phase_now_and_its_signs(
    tmp_path: Path,
) -> None:
    terminal, harness = with_caller(), SigningHarness()
    here = here_of(tmp_path, terminal, harness)
    made(here, status="shaping")
    made(here, "quiet-task")
    made(
        here,
        "gone-task",
        status="building",
        shape=Shape(type="fix", why="w", track="small"),
    )
    opening.open_session(here, SLUG, "new", None, MOMENT)
    opening.open_session(here, "gone-task", "new", None, MOMENT)
    terminal.close("session-2", when_unselected=False)
    folder = here.folder(SLUG)
    for claude, pane in (("c-old", "S-OTHER"), ("c-new", "session-1")):
        line = SessionLine(
            at=MOMENT,
            source="startup",
            claude=claude,
            transcript=f"/t/{claude}",
            pane=pane,
            task=SLUG,
        )
        on_record.append(folder, line)
    harness.by_task[SLUG] = (
        Transcript(path="/t/c-old", claude="c-old"),
        Transcript(path="/t/c-new", claude="c-new"),
    )
    harness.signs_of["/t/c-new"] = Signs(sign=LATER, turn="runs")
    found = {entry.task: entry for entry in listing.list_sessions(here, LATER)}
    assert sorted(found) == ["gift-note", "gone-task"]
    mine, gone = found[SLUG], found["gone-task"]
    assert (mine.session, mine.phase, mine.opened_in, mine.live, mine.selected) == (
        "session-1",
        "shape",
        "shape",
        True,
        False,
    )
    assert (mine.sign, mine.turn, mine.signs) == (LATER, "runs", True)
    assert (gone.live, gone.phase, gone.signs, gone.sign) == (
        False,
        "fast",
        False,
        None,
    )


def test_list_asks_the_terminal_nothing_when_no_session_was_opened(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path, FakeTerminal(unreadable="agterm does not answer"))
    made(here)
    assert listing.list_sessions(here, LATER) == ()


def test_next_from_an_old_session_after_another_took_over_is_refused(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    (here.folder(SLUG) / "handoff.md").write_text(HANDOFF)
    handing.hand_on(
        dataclasses.replace(here, caller="session-1"), SLUG, same=True, now=LATER
    )
    from_the_first = Here(where=here.where, ports=here.ports, caller="session-1")
    with pytest.raises(Refusal) as refused:
        handing.hand_on(from_the_first, SLUG, same=True, now=LATER)
    assert refused.value.code == "taken-over"
    assert "--session session-1 --why handoff" in refused.value.fix
    from_the_second = Here(where=here.where, ports=here.ports, caller="session-2")
    got = handing.hand_on(from_the_second, SLUG, same=True, now=LATER)
    assert (got.old, got.session) == ("session-2", "session-3")
    assert "--session session-2 " in got.close


class ClickedTerminal(FakeTerminal):
    """A terminal whose owner selects the session in the moment Lem closes it."""

    clicks: int = 0

    def close(self, session: str, *, when_unselected: bool) -> None:
        if self.clicks:
            self.clicks -= 1
            self.select(session)
        super().close(session, when_unselected=when_unselected)


def test_a_close_the_owner_cut_off_by_his_click_is_never_said_done(
    tmp_path: Path,
) -> None:
    terminal = ClickedTerminal(panes={CALLER.id: CALLER})
    here = here_of(tmp_path, terminal)
    made(here)
    opening.open_session(here, SLUG, "new", None, MOMENT)
    terminal.panes["S-HIS"] = Pane(id="S-HIS", name="notes")
    terminal.clicks = 1
    with pytest.raises(Refusal) as refused:
        closing.close_session(here, closing_of(), lambda _: None, lambda: LATER)
    assert refused.value.code == "selected"
    assert "session-1" in terminal.panes
    terminal.clicks = 1

    def he_leaves(_every: float) -> None:
        terminal.select("S-HIS")

    got = closing.close_session(
        here, closing_of(when_unselected=True), he_leaves, lambda: LATER
    )
    assert got.closed is True
    assert "session-1" not in terminal.panes


def moved(here: Here, slug: str, **fields: object) -> None:
    """The task `slug` with `fields` over its record's task."""
    current = tasks.read(here.where.state, slug)
    task = msgspec.structs.replace(current.task, **fields)
    tasks.update(
        here.where.state,
        slug,
        lambda before: msgspec.structs.replace(before, task=task),
        current.revision,
    )


def closes_of(here: Here, slug: str = SLUG) -> list[tuple[str, str]]:
    """Each close on record of the task `slug`: its session and why."""
    found = log.read(here.folder(slug))
    return [(act.session, act.why) for act in found if isinstance(act, acts.Close)]


def handed_over(tmp_path: Path, terminal: FakeTerminal) -> Here:
    """`gift-note` in the build after the owner's yes, its shape session `session-1` the
    caller, and a handoff whose `## Changed files` names no path and status."""
    here = here_of(tmp_path, terminal)
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    here = dataclasses.replace(here, caller="session-1")
    building(here)
    unnamed = HANDOFF.replace(
        "## Changed files\n\nnone", "## Changed files\n\nthe column"
    )
    (here.folder(SLUG) / "handoff.md").write_text(unnamed)
    return here


def test_a_handoff_close_refuses_until_next_opened_the_tasks_next_session(
    tmp_path: Path,
) -> None:
    """Criterion 1: `next` refused, and the close started in the same turn refuses too and
    leaves the session open with no close on record; once `next` opened the next session, the
    same close goes on (go-alone-and-the-count-of-waits, 2026-12-05)."""
    terminal = with_caller()
    here = handed_over(tmp_path, terminal)
    with pytest.raises(Refusal) as next_refused:
        handing.hand_on(here, SLUG, same=False, now=LATER)
    assert next_refused.value.code == "handoff-form"
    asked = closing_of(session="session-1", when_unselected=True)
    with pytest.raises(Refusal) as refused:
        closing.close_session(here, asked, lambda _: None, lambda: LATER)
    assert refused.value.code == "no-next-session"
    assert refused.value.why == (
        f"no session of {SLUG} opened after session-1: nobody takes {SLUG} on, so "
        "session-1 stays open"
    )
    assert refused.value.fix == (
        f"do what the refusal of `lem session next {SLUG}` said first and run it again; "
        "once it printed ok, run the close it prints"
    )
    assert "session-1" in terminal.panes
    assert terminal.closed == []
    assert closes_of(here) == []
    (here.folder(SLUG) / "handoff.md").write_text(HANDOFF)
    assert handing.hand_on(here, SLUG, same=False, now=LATER).session == "session-2"
    got = closing.close_session(here, asked, lambda _: None, lambda: LATER)
    assert (got.session, got.closed) == ("session-1", True)
    assert closes_of(here) == [("session-1", "handoff")]


def test_a_handoff_close_after_next_opened_closes_once_the_owner_left_the_session(
    tmp_path: Path,
) -> None:
    """Criterion 2: the task is in the build, not queued, and the close of the session before
    waits only for the owner to leave it, since `next` opened the task's next session."""
    terminal = with_caller()
    here = handed_over(tmp_path, terminal)
    (here.folder(SLUG) / "handoff.md").write_text(HANDOFF)
    handing.hand_on(here, SLUG, same=False, now=LATER)
    assert tasks.read(here.where.state, SLUG).task.status == "building"
    terminal.panes["S-HIS"] = Pane(id="S-HIS", name="notes")
    terminal.select("session-1")
    looks: list[float] = []

    def he_leaves(every: float) -> None:
        looks.append(every)
        terminal.select("S-HIS")

    asked = closing_of(session="session-1", when_unselected=True, every=5.0)
    got = closing.close_session(here, asked, he_leaves, lambda: LATER)
    assert (got.session, got.closed, looks) == ("session-1", True, [5.0])
    assert terminal.closed == ["session-1"]
    assert "session-2" in terminal.panes
    assert closes_of(here) == [("session-1", "handoff")]


def test_a_queued_tasks_session_closes_for_a_handoff_with_no_next_session(
    tmp_path: Path,
) -> None:
    """Criterion 3: a task queued after another closes its session for a handoff, though no
    session of it opened after that one: the board's server opens the next at its turn."""
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, "gift-note-in-export", status="building")
    made(here, "gift-note-on-invoice", status="shaping")
    opening.open_session(here, "gift-note-on-invoice", "new", None, MOMENT)
    moved(here, "gift-note-on-invoice", status="queued", after=("gift-note-in-export",))
    asked = closing.Closing(
        slug="gift-note-on-invoice", why="handoff", when_unselected=True, every=0.0
    )
    got = closing.close_session(here, asked, lambda _: None, lambda: LATER)
    assert (got.session, got.closed) == ("session-1", True)
    assert terminal.closed == ["session-1"]
    assert closes_of(here, "gift-note-on-invoice") == [("session-1", "handoff")]


def test_a_close_for_the_end_or_for_the_owner_needs_no_next_session(
    tmp_path: Path,
) -> None:
    """Criterion 4: the session of a landed task closes with `ended`, and the session of a
    task the owner dropped with `owner`, each the task's one session."""
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, status="building")
    made(here, "gift-wrap", status="building")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    opening.open_session(here, "gift-wrap", "new", None, MOMENT)
    moved(here, SLUG, status="landed")
    moved(here, "gift-wrap", status="dropped")
    ended = closing.close_session(
        here, closing_of(why="ended"), lambda _: None, lambda: LATER
    )
    dropped = closing.Closing(slug="gift-wrap", why="owner", every=0.0)
    owner = closing.close_session(here, dropped, lambda _: None, lambda: LATER)
    assert (ended.session, ended.closed) == ("session-1", True)
    assert (owner.session, owner.closed) == ("session-2", True)
    assert closes_of(here) == [("session-1", "ended")]
    assert closes_of(here, "gift-wrap") == [("session-2", "owner")]


def test_a_transcript_that_gives_nothing_is_no_sign_read(tmp_path: Path) -> None:
    harness = SigningHarness()
    here = here_of(tmp_path, with_caller(), harness)
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    line = SessionLine(
        at=MOMENT,
        source="startup",
        claude="c1",
        transcript="/gone/c1.jsonl",
        pane="session-1",
        task=SLUG,
    )
    on_record.append(here.folder(SLUG), line)
    harness.by_task[SLUG] = (Transcript(path="/gone/c1.jsonl", claude="c1"),)
    (entry,) = listing.list_sessions(here, LATER)
    assert (entry.live, entry.signs, entry.sign, entry.turn) == (
        True,
        False,
        None,
        None,
    )


def test_the_prompts_handoff_of_a_session_that_led_its_task_through_the_build(
    tmp_path: Path,
) -> None:
    prompt = (paths.root() / "skills/lem/prompts/session.md").read_text()
    assert (
        "a session that led its task from the shape through the build writes `from\n   build` at `ready`"
        in prompt
    )
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, status="shaping")
    opening.open_session(here, SLUG, "new", None, MOMENT)
    here = dataclasses.replace(here, caller="session-1")
    current = tasks.read(here.where.state, SLUG)
    entries = (
        StateNoted(at=LATER, status="building", line="the criteria are his"),
        StateNoted(at=LATER, status="ready", line="the build is done"),
    )
    task = msgspec.structs.replace(current.task, status="ready", lead="session")
    tasks.update(
        here.where.state,
        SLUG,
        lambda one: msgspec.structs.replace(
            one, task=task, journal=(*one.journal, *entries)
        ),
        current.revision,
    )
    folder = here.folder(SLUG)
    (folder / "handoff.md").write_text(HANDOFF)
    with pytest.raises(Refusal, match="the phase that ends is build"):
        handing.hand_on(here, SLUG, same=False, now=LATER)
    (folder / "handoff.md").write_text(HANDOFF.replace("from shape", "from build"))
    got = handing.hand_on(here, SLUG, same=False, now=LATER)
    assert (got.ended, got.phase) == ("build", "land")
