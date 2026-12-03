"""The rules a task's panel holds beyond the afternoon's pictures (`main`'s
`test_board_model.py` Acts, Landing, Sessions): the click the header offers, the step a
landing's large card names, and the header's "Open the session"."""

from typing import TYPE_CHECKING

import msgspec

from fixtures.board.make import ran
from fixtures.board.moments import BASE, NOW, ago
from fixtures.board.receipt import SLUG
from fixtures.board.shown import VERSION, VIEWER, ZONE
from lem.app.sessions.phase import phase_or_none
from lem.board.inputs.ways import Go
from lem.board.views import owed
from lem.board.views.panel import go, heads, opening, ways
from lem.board.views.panel.facts import careful_fact
from lem.board.views.panel.panel import panel
from lem.board.views.rule import ENDED
from lem.board.views.world import Clock, Place, Seen, World
from lem.kernel import release
from lem.model.owner.looks import Session
from lem.records.journal.landing import CarefulMissed
from lem.records.record import Record
from lem.records.task import Status, Task
from unit.board.views.afternoon import world
from unit.board.views.test_cases_merge import PROPOSED, opened, read

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.work import Span

PLACE = Place(repo="shop", base="main", path="/work/shop")


def seen_of(
    status: Status,
    *,
    spans: tuple[Span, ...] = (),
    session: Session | None = None,
    worktree: bool = False,
) -> Seen:
    """A task `fix-the-login` of `status` since an hour ago, with its session and its
    worktree."""
    task = Task(
        slug="fix-the-login",
        ask="fix the login",
        opened=ago(120),
        status=status,
        since=ago(60),
        spans=spans,
    )
    record = Record(release=release.running(), task=task)
    return Seen(record=record, session=session, worktree=worktree)


def alone(seen: Seen) -> World:
    """A workspace that holds the one task of `seen`."""
    return World(
        viewer=VIEWER,
        clock=Clock(now=NOW, zone=ZONE),
        version=VERSION,
        place=PLACE,
        tasks=(seen,),
    )


def newest(*, live: bool) -> Session:
    """The task's newest session, opened 90 minutes ago."""
    return Session(live=live, since=ago(90))


def test_the_card_step_keeps_the_click_to_the_live_session_and_offers_no_other_act(
    tmp_path: Path,
) -> None:
    """The step of a card draws no act of its own, and the header keeps "Open the session"
    while the session lives on this Mac (criterion 6): the header is the one place of the click
    in the panel (criterion 10)."""
    afternoon = world(tmp_path)
    overview = panel(afternoon, SLUG, "overview").head
    assert overview is not None
    assert overview.acts is not None
    head = panel(afternoon, SLUG, "card").head
    assert head is not None
    assert head.acts == overview.acts
    assert head.acts is not None
    assert head.acts.go is not None
    assert not head.acts.merging


def test_criterion_1_a_landing_card_says_the_step_that_runs_as_its_page_does() -> None:
    """`main`'s `test_board_model.py`
    Landing.test_criterion_1_a_landing_card_says_the_step_that_runs_as_its_page_does: the
    large card's head names the step of the landing that runs."""
    repair = ran("builder", 50, 40, job="the repair of a conflict with the base")
    polish = seen_of("landing", spans=(repair, ran("polish", 39)))
    assert heads.now_head(polish) == "The polish pass runs"
    builder = seen_of("landing", spans=(ran("builder", 50, job=repair.job),))
    assert heads.now_head(builder) == (
        "A builder makes the repair of a conflict with the base"
    )
    ended = seen_of("landing", spans=(ran("polish", 50, 40),))
    assert heads.now_head(ended) == "The checks and the review run on it"
    assert heads.now_head(seen_of("landing")) == (
        "It starts its landing: the rebase onto the base, then the polish pass, before "
        "the checks"
    )


def test_a_task_whose_phase_needs_an_agent_and_has_no_live_session_gets_the_button() -> (
    None
):
    """`main`'s `test_board_model.py` Sessions.test_a_task_whose_phase_needs_an_agent_and_
    has_no_live_session_is_a_row_and_gets_the_button: the header's button (the row is the
    model's)."""
    gone = seen_of("building", session=newest(live=False))
    head = panel(alone(gone), "fix-the-login", "overview").head
    assert head is not None
    assert head.acts is not None
    assert head.acts.go == Go(to=f"{BASE}/tasks/fix-the-login/session", label=go.OPEN)
    working = seen_of("building", session=newest(live=True))
    found = panel(alone(working), "fix-the-login", "overview").head
    assert found is not None
    assert found.acts is None


def test_a_note_no_session_takes_names_the_headers_button_to_open_one() -> None:
    """The way of a note no session takes a reply to points at the header's `Open the
    session`, the one place of that click in the panel, and not at a button beside it."""
    gone = seen_of("building", session=newest(live=False))
    head = panel(alone(gone), "fix-the-login", "overview").head
    assert head and head.acts and head.acts.go
    said = ways.gone_first(gone, label=head.acts.go.label)
    assert said == (
        "No session of the task runs now: open one with “Open the session” at the top of "
        "the panel."
    )


def test_a_task_that_waits_only_for_his_merge_has_the_button() -> None:
    """`main`'s `test_board_model.py`
    Sessions.test_a_task_that_waits_only_for_his_merge_has_the_button_and_no_row: the
    task's header offers a session, while Waits for you has only the merge and its review."""
    seen = msgspec.structs.replace(
        opened(proposed=PROPOSED, reads=(read("call"),)), session=newest(live=False)
    )
    found = alone(seen)
    head = panel(found, seen.record.task.slug, "overview").head
    assert head and head.acts and head.acts.go
    assert head.acts.go.label == go.OPEN
    assert [row.kind for row in owed.rows(found)] == ["review", "merge"]


def test_the_board_offers_a_session_to_each_ended_task_that_phase_of_gives_one() -> (
    None
):
    """`main`'s `test_board_model.py`
    Sessions.test_the_board_offers_a_session_to_each_ended_task_that_phase_of_gives_one."""
    ended: tuple[Status, ...] = ("landed", "answered", "dropped")
    assert set(ended) == ENDED
    for status in ended:
        for worktree in (True, False):
            seen = seen_of(status, session=newest(live=False), worktree=worktree)
            gets = phase_or_none(seen.record.task, worktree=worktree) is not None
            assert opening.opens(alone(seen), seen) is gets, (status, worktree)
    landed = seen_of("landed", session=newest(live=False), worktree=True)
    assert opening.opens(alone(landed), landed)


def test_a_task_dropped_by_a_close_on_github_gets_the_button_only_while_its_worktree_stays() -> (
    None
):
    """`main`'s `test_board_model.py` Sessions.test_a_task_dropped_by_a_close_on_github_
    gets_the_button_only_while_its_worktree_stays."""
    stays = seen_of("dropped", session=newest(live=False), worktree=True)
    assert opening.opens(alone(stays), stays)
    live = msgspec.structs.replace(stays, session=newest(live=True))
    assert not opening.opens(alone(live), live)
    gone = msgspec.structs.replace(stays, worktree=False)
    assert not opening.opens(alone(gone), gone)
    unknown = msgspec.structs.replace(stays, session=None)
    assert not opening.opens(alone(unknown), unknown)


def test_careful_yes_is_not_drawn_in_the_owners_color() -> None:
    """A careful change gets the full review and no merge of the owner's by itself, so the
    fact "Careful yes" is no wait of his."""
    plain = seen_of("open")
    called = CarefulMissed(at=ago(30), round=1, why="it reaches the payment")
    record = msgspec.structs.replace(plain.record, journal=(called,))
    fact = careful_fact(msgspec.structs.replace(plain, record=record))
    assert fact is not None
    assert (fact.bold, fact.note, fact.yours) == (
        "yes",
        "it reaches the payment",
        False,
    )
