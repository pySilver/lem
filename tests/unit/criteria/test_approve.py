"""The approval of a task's criteria, one case for each input of its rules (C093 to C100 of the
merged list of 2026-12-08, part 2, key `criteria-approve`), and an Inbox fault after it (C110).

Each case sets up a task, makes the approval it names through the command's own function, and
gives what the record holds after it: the refusal's code, or `taken`, and the approvals on record,
by their numbers or by who gave them. The cases `grilled-*` give, at each moment, whether the
readers of the grilling call its obstacles those of the criteria before the change: the criteria
that wait for his yes are what it is compared with, else his newest approval.
"""

from datetime import date
from functools import partial
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from lem.app.asks import criteria_parts, criteria_put
from lem.app.criteria import (
    answer_yes,
    approve,
    approve_alone,
    change,
    grilled,
    typed,
    where,
)
from lem.app.decisions.writing import updated
from lem.kernel import clock
from lem.model.asks import code_grilled
from lem.model.asks import waits as ask_waits
from lem.model.criteria import answered, digest, grill_lines, waits
from lem.model.criteria.read import sheet_of
from lem.records.approvals import PersonaRead
from lem.records.criteria import Criteria
from lem.records.grilling import Grill, Grilling, Obstacle
from lem.records.task import Shape
from lem.store import places
from unit.asks.world import SESSION
from unit.criteria import world
from unit.criteria.world import TAKEN, outcome

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.criteria.note import Shown
    from lem.ports.plannotator_threads import Thread
    from lem.records.approvals import ApprovedBy
    from lem.records.record import Record

NIGHT = date(2026, 12, 2)
# A request somebody else wrote, on the fast track.
THEIRS = Shape(type="docs", why="a word", track="small", someone_else=True)
# The owner's own request on the fast track, which moves to the standard track.
FAST = Shape(type="feat", why="a column", track="small")
PLANNED = world.FULL.replace("row.\n", "row.\n" + world.TESTED)
OTHER_WORDS = world.FULL.replace("1042", "1043")

type Case = Callable[[Path], tuple[object, ...]]


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


def numbers(checkout: Path) -> tuple[int, ...]:
    """The numbers of the task's approvals on record."""
    return tuple(one.number for one in world.read(checkout).task.criteria.approvals)


def approvers(checkout: Path) -> tuple[ApprovedBy, ...]:
    """Who gave each approval on record."""
    return tuple(one.by for one in world.read(checkout).task.criteria.approvals)


def approving(
    checkout: Path, by: ApprovedBy, path: Path | None = None, shown: str | None = None
) -> Callable[[], object]:
    """`lem criteria approve SLUG` by `by`, of the file `path`, with the mark `shown`."""
    asked = approve.Asked(by=by, path=path, shown=shown)
    return partial(approve.approved, checkout, world.SLUG, asked)


def standing_question(checkout: Path) -> str:
    """The id of the question of the criteria's wait that stands."""
    task = world.read(checkout).task
    hold = waits.hold_of(task)
    assert hold is not None
    return ask_waits.wait_id(task, hold)


def page_yes_to_changed_bytes(checkout: Path) -> tuple[object, ...]:
    """C093: his Yes on the page, to the question of the wait that stands, with the mark of the
    bytes the page showed; the file changed after that mark."""
    world.task(checkout, hold=world.WAITS)
    path = world.sheet(checkout, world.FULL)
    shown = digest.shown(path.read_bytes())
    path.write_text(OTHER_WORDS, encoding="utf-8")
    question = standing_question(checkout)
    asked = approve.Asked(by="owner", shown=shown)
    given = (question, "page")
    code = outcome(
        partial(answer_yes.taken, checkout, world.SLUG, asked, given, FakePlannotator())
    )
    found = answered.on_record(world.read(checkout).task, question)
    return code, numbers(checkout), found.answer if found else None


def typed_yes_to_changed_bytes(checkout: Path) -> tuple[object, ...]:
    """C093: his typed Yes with `--shown`, the file changed after the page's mark."""
    world.task(checkout, hold=world.WAITS)
    path = world.sheet(checkout, world.FULL)
    shown = digest.shown(path.read_bytes())
    path.write_text(OTHER_WORDS, encoding="utf-8")
    return outcome(approving(checkout, "owner", path, shown)), numbers(checkout)


def changed_after_a_question(checkout: Path) -> tuple[str, Shown]:
    """The criteria wait under question A; his change of them asks question B."""
    world.task(checkout, hold=world.WAITS)
    world.sheet(checkout, world.FULL)
    first = standing_question(checkout)
    edited = checkout.parent / "changed.md"
    edited.write_text(OTHER_WORDS, encoding="utf-8")
    return first, change.changed(checkout, world.SLUG, edited, "order 1043")


def yes_to_the_older_question(checkout: Path) -> tuple[object, ...]:
    """C094: his Yes to question A, with the mark of the text A showed, after his change asked
    question B."""
    first, _ = changed_after_a_question(checkout)
    asked = approve.Asked(by="owner", shown=digest.shown(world.FULL.encode()))
    given = (first, "page")
    yes = partial(
        answer_yes.taken, checkout, world.SLUG, asked, given, FakePlannotator()
    )
    return outcome(yes), numbers(checkout)


def the_same_yes_twice(checkout: Path) -> tuple[object, ...]:
    """C094: his Yes to question B, and the same Yes again."""
    _, then = changed_after_a_question(checkout)
    asked = approve.Asked(by="owner", shown=then.shown)
    given = (then.question, "page")
    yes = partial(answer_yes.taken, checkout, world.SLUG, asked, given)
    first, again = yes(FakePlannotator()), yes(FakePlannotator())
    said = (first.recorded, first.approval, again.recorded, again.approval)
    return *said, numbers(checkout)


def open_grilling(checkout: Path) -> tuple[object, ...]:
    """C095: his Yes while an agent of the grilling has not answered."""
    seat = Grill(
        number=1, name="reader", seat="codex/gpt", agent="codex", started=world.EARLY
    )
    grilling = Grilling(started=world.EARLY, digest="first", criteria=2, grills=(seat,))
    world.task(checkout, hold=world.WAITS, criteria=Criteria(grilling=grilling))
    path = world.sheet(checkout, world.FULL)
    return outcome(approving(checkout, "owner", path)), numbers(checkout)


def no_then(
    checkout: Path, by: ApprovedBy, night: date | None = None
) -> tuple[object, ...]:
    """C096: his typed No to the wait, then an approval by `by`, in a night's task with
    `night`."""
    world.task(checkout, hold=world.WAITS, night=night)
    path = world.sheet(checkout, world.FULL)
    typed.typed(checkout, world.SLUG, "not yet")
    return outcome(approving(checkout, by, path)), numbers(checkout)


def lem_twice(checkout: Path) -> tuple[object, ...]:
    """C097: Lem's approval of the fast track's criterion, and a second one."""
    world.task(checkout)
    world.sheet(checkout, world.SMALL)
    first = outcome(approving(checkout, "lem"))
    return first, outcome(approving(checkout, "lem")), approvers(checkout)


def theirs_by(checkout: Path, by: ApprovedBy) -> tuple[object, ...]:
    """C097: an approval by `by` of the fast track's criterion of a request somebody else
    wrote, in a task of the day."""
    world.task(checkout, shape=THEIRS)
    path = world.sheet(checkout, world.SMALL)
    return outcome(approving(checkout, by, path)), approvers(checkout)


def read_of(text: str, *, flagged: int = 0, split: bool = False) -> PersonaRead:
    """A read of the personas that read the criteria of `text`, answered by both."""
    sheet = sheet_of(text, "plan.md")
    return PersonaRead(
        by="lead",
        started=world.EARLY,
        ended=world.EARLY,
        asked=2,
        answered=2,
        families=("opus",),
        criteria=len(sheet.criteria),
        flagged=flagged,
        split=split,
        digest=digest.of_texts(sheet.size, sheet.criteria),
    )


def by_the_read(checkout: Path, *reads: PersonaRead) -> tuple[object, ...]:
    """C098: the lead's approval of the plan's criteria after the reads `reads`."""
    world.task(checkout, status="building", criteria=Criteria(reads=reads))
    world.plan(checkout, PLANNED)
    return outcome(approving(checkout, "read")), numbers(checkout)


def asked_again(record: Record) -> Record:
    """The record whose criteria wait for his yes again, under a new question."""
    task = waits.asked(record.task, clock.now(), waits.UNCHANGED, None)
    return replace(record, task=task)


def second_approval(checkout: Path) -> tuple[object, ...]:
    """C100: his second approval, of criteria that wait for his yes again."""
    world.task(checkout, hold=world.WAITS)
    path = world.sheet(checkout, world.FULL)
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner", path=path))
    updated(checkout / places.STATE, world.SLUG, asked_again)
    made = approve.approved(checkout, world.SLUG, approve.Asked(by="owner", path=path))
    task = world.read(checkout).task
    wait = task.criteria.waited
    return made.number, made.replaces, task.hold, wait.ended_by if wait else None


def grilling_of(text: str) -> Grilling:
    """The grilling of the criteria `text` by the marks its start takes (`marks_of`): one agent
    that ended with one obstacle."""
    sheet = sheet_of(text, "criteria.md")
    mark, load = grilled.marks_of(sheet)
    obstacle = Obstacle(
        criteria=(1,), place="export/rows.py:40", means="no note column"
    )
    seat = Grill(
        number=1,
        name="reader",
        seat="codex/gpt",
        agent="codex",
        started=world.EARLY,
        ended=world.EARLY,
        obstacles=(obstacle,),
    )
    count = len(sheet.criteria)
    return Grilling(
        started=world.EARLY, digest=mark, load=load, criteria=count, grills=(seat,)
    )


def grilled_with(record: Record, text: str) -> Record:
    """The record with the grilling of the criteria `text`."""
    criteria = replace(record.task.criteria, grilling=grilling_of(text))
    return replace(record, task=replace(record.task, criteria=criteria))


def moved(record: Record) -> Record:
    """The record of the fast track moved to the standard track, its criteria waiting under
    the interview."""
    shape = replace(FAST, track="full")
    task = replace(record.task, shape=shape, hold=world.INTERVIEW)
    return replace(record, task=task)


def told_now(checkout: Path) -> tuple[bool, str | None]:
    """Whether `lem criteria grilled` calls the obstacles those of the criteria before the
    change, and why the page's code check is no check of the text, None when it is one."""
    here = where.here_of(checkout, world.SLUG)
    told = grilled.grilled(checkout, world.SLUG)
    page = criteria_parts.grilled_of(here, here.read().task)
    return grill_lines.BEFORE in told.checks, page.none


def grilled_after_a_move(checkout: Path) -> tuple[object, ...]:
    """Lem's approval of the fast track's criterion, a move to the standard track, the grilling
    of its full criteria and load while they wait, then his approval of that text."""
    world.task(checkout, shape=FAST)
    world.sheet(checkout, world.SMALL)
    approving(checkout, "lem")()
    state = checkout / places.STATE
    updated(state, world.SLUG, moved)
    text = world.FULL + world.LOAD
    path = world.sheet(checkout, text)
    updated(state, world.SLUG, partial(grilled_with, text=text))
    waiting = told_now(checkout)
    approving(checkout, "owner", path)()
    return *waiting, *told_now(checkout)


def grilled_then_a_new_wait(checkout: Path, now: str) -> tuple[object, ...]:
    """His approval of the grilled criteria, a new wait for his yes, then `now` in
    `criteria.md`: the same text with another load, or one more word of his."""
    world.task(checkout, hold=world.WAITS)
    text = world.FULL + world.LOAD
    path = world.sheet(checkout, text)
    state = checkout / places.STATE
    updated(state, world.SLUG, partial(grilled_with, text=text))
    approving(checkout, "owner", path)()
    updated(state, world.SLUG, asked_again)
    unchanged = told_now(checkout)
    world.sheet(checkout, now)
    return *unchanged, *told_now(checkout)


CASES = [
    pytest.param(
        page_yes_to_changed_bytes,
        ("shown-changed", (), None),
        id="C093-page-yes-to-changed-bytes",
    ),
    pytest.param(
        typed_yes_to_changed_bytes,
        ("shown-changed", ()),
        id="C093-typed-yes-to-changed-bytes",
    ),
    pytest.param(
        yes_to_the_older_question,
        ("older-text", ()),
        id="C094-yes-to-an-older-question",
    ),
    pytest.param(
        the_same_yes_twice, (True, 1, False, 1, (1,)), id="C094-the-same-yes-twice"
    ),
    pytest.param(open_grilling, ("grilling-open", ()), id="C095-open-grilling"),
    pytest.param(
        partial(no_then, by="owner"), ("said-no", ()), id="C096-his-yes-after-his-no"
    ),
    pytest.param(
        partial(no_then, by="alone", night=NIGHT),
        ("said-no", ()),
        id="C096-alone-after-his-no",
    ),
    pytest.param(
        lem_twice, (TAKEN, "approved", ("lem",)), id="C097-lem-first-contract-only"
    ),
    pytest.param(
        partial(theirs_by, by="lem"), ("not-his", ()), id="C097-lem-of-their-request"
    ),
    pytest.param(
        partial(theirs_by, by="alone"),
        ("not-his", ()),
        id="C097-alone-of-their-request",
    ),
    pytest.param(
        partial(theirs_by, by="owner"),
        (TAKEN, ("owner",)),
        id="C097-owner-of-their-request",
    ),
    pytest.param(by_the_read, ("not-read", ()), id="C098-no-read"),
    pytest.param(
        lambda checkout: by_the_read(checkout, read_of(OTHER_WORDS)),
        ("not-read", ()),
        id="C098-read-of-an-older-digest",
    ),
    pytest.param(
        lambda checkout: by_the_read(checkout, read_of(PLANNED, flagged=1)),
        ("doubt", ()),
        id="C098-flagged-read",
    ),
    pytest.param(
        lambda checkout: by_the_read(checkout, read_of(PLANNED, split=True)),
        ("doubt", ()),
        id="C098-split-read",
    ),
    pytest.param(
        lambda checkout: by_the_read(
            checkout, read_of(PLANNED), read_of(PLANNED, split=True)
        ),
        ("doubt", ()),
        id="C098-clear-read-then-split-read",
    ),
    pytest.param(
        lambda checkout: by_the_read(checkout, read_of(PLANNED)),
        (TAKEN, (1,)),
        id="C098-clear-read-of-the-current-text",
    ),
    pytest.param(second_approval, (2, 1, None, 2), id="C100-second-approval"),
    pytest.param(
        grilled_after_a_move,
        (False, None, False, None),
        id="grilled-after-a-move-to-the-standard-track",
    ),
    pytest.param(
        partial(
            grilled_then_a_new_wait,
            now=world.FULL + world.LOAD.replace("2,000", "3,000"),
        ),
        (False, None, True, code_grilled.CHANGED),
        id="grilled-then-another-load-in-a-new-wait",
    ),
    pytest.param(
        partial(
            grilled_then_a_new_wait,
            now=world.FULL.replace("in its row", "in its own row") + world.LOAD,
        ),
        (False, None, True, code_grilled.CHANGED),
        id="grilled-then-one-more-word-in-a-new-wait",
    ),
]


@pytest.mark.parametrize(("case", "expected"), CASES)
def test_criteria_approve(
    checkout: Path, case: Case, expected: tuple[object, ...]
) -> None:
    assert case(checkout) == expected


class StopsAfterARead(FakePlannotator):
    """An Inbox that stops right after the first read of a thread: his typed Yes reads the
    criteria's thread for an earlier answer of his (`app/asks/inbox_first.py`), and the
    withdrawal after the approval meets the Inbox down."""

    def thread(self, thread_id: str) -> Thread:
        found = super().thread(thread_id)
        self.inbox_runs = False
        return found


def failed_withdrawal(checkout: Path, by: ApprovedBy) -> tuple[object, ...]:
    """C110: the criteria's ask in his Inbox, then the approval by `by` with the Inbox down
    at the withdrawal: his Yes typed in the session, whose read of the thread comes first, or
    the approval without him, with the Inbox down from the start."""
    world.task(checkout, hold=world.WAITS, shape=THEIRS, night=NIGHT)
    path = world.sheet(checkout, world.SMALL)
    inbox = StopsAfterARead()
    criteria_put.put(checkout, world.SLUG, SESSION, inbox)
    bound = world.read(checkout).task.asks[-1].criteria
    assert bound is not None
    if by == "owner":
        asked = approve.Asked(by="owner", shown=bound.shown)
        given = (bound.question, "typed")
        call = partial(answer_yes.taken, checkout, world.SLUG, asked, given, inbox)
    else:
        inbox.inbox_runs = False
        call = partial(approve_alone.approved, checkout, world.SLUG, path, inbox)
    code = outcome(call)
    task = world.read(checkout).task
    found = answered.on_record(task, bound.question)
    answer = found.answer.option if found and found.answer else None
    due = tuple(one.effect for one in task.asks[-1].due)
    return code, approvers(checkout), answer, due


@pytest.mark.parametrize(
    ("by", "expected"),
    [
        pytest.param(
            "owner",
            ("ask-effect-due", ("owner",), "yes", ("withdraw",)),
            id="his-yes",
        ),
        pytest.param(
            "alone",
            ("ask-effect-due", ("alone",), None, ("withdraw",)),
            id="alone",
        ),
    ],
)
def test_a_failed_inbox_withdrawal_keeps_the_approval_and_the_withdrawal_due(
    checkout: Path, by: ApprovedBy, expected: tuple[object, ...]
) -> None:
    assert failed_withdrawal(checkout, by) == expected
