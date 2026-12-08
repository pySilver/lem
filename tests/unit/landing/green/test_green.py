"""The green table: one case for each input of the rules of the green verdict
(`model/landing/green.py::found`), rows C001 to C004, C006, C008 and C024 to C026 of the merged
list of the new suite, with the input X011. Each case is the keys of the reasons the verdict
gives, their kind and subject in their order, never their words; the careful reasons it reads
come from `model/landing/careful.py::reasons`, as the record and the edits of the case give
them."""

from datetime import date
from typing import TYPE_CHECKING, NamedTuple

import pytest
from msgspec.structs import replace

from lem.model.asks import change_ask
from lem.model.asks.change_back import back_why
from lem.model.landing import careful, green, green_owner, green_reason, green_review
from lem.records.asks import Answer, Ask, Question
from lem.records.decisions import Answered
from lem.records.landing.review import Counts, Named
from lem.records.task import Shape
from unit.landing.proposals import (
    LATER,
    QUIET,
    approval,
    breaker,
    changed,
    full,
    picked,
    read,
    small,
    taken,
    with_landing,
)
from unit.landing.worlds import MOMENT, OTHER, REVIEWED

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.decisions.experts import OneLab
    from lem.records.approvals import Approval, PersonaRead
    from lem.records.decisions import Decision
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

type Key = tuple[str, str | None]


class Case(NamedTuple):
    """A record, the edits of the settings that make it careful, the `branch.one_lab` the
    verdict reads (the proposal's when None), and the keys of the reasons it gives; `facts`,
    where set, is the digest of the facts of its one reason, for a cause that only its facts
    tell apart."""

    record: Record
    keys: tuple[Key, ...]
    edits: careful.Edits = careful.Edits()
    one_lab: OneLab | None = None
    facts: str | None = None


TRACKS: dict[str, Callable[[], Record]] = {"fast": small, "standard": full}


def checked(record: Record, **fields: object) -> Record:
    """The record with `fields` over its run of the checks."""
    landing = record.landing
    assert landing is not None
    assert landing.checked is not None
    return with_landing(record, checked=replace(landing.checked, **fields))


def reviewed(record: Record, *reviews: Reviewed) -> Record:
    """The record whose reviews are `reviews`."""
    return with_landing(record, reviews=reviews)


def barred(record: Record, *lowered: Named, **fields: object) -> Record:
    """The record whose one review lists `lowered`, with `fields` over the review."""
    return reviewed(record, replace(REVIEWED, lowered=lowered, **fields))


def decided(record: Record, *decisions: Decision, **fields: object) -> Record:
    """The record with the task's `decisions`, and the task's `fields` over it."""
    return replace(record, task=replace(record.task, decisions=decisions, **fields))


def approved(record: Record, *approvals: Approval, **fields: object) -> Record:
    """The record whose criteria have `approvals`, and the task's `fields` over it."""
    criteria = replace(record.task.criteria, approvals=approvals)
    return replace(record, task=replace(record.task, criteria=criteria, **fields))


def read_as(record: Record, *reads: PersonaRead) -> Record:
    """The record whose criteria have the personas' `reads`."""
    criteria = replace(record.task.criteria, reads=reads)
    return replace(record, task=replace(record.task, criteria=criteria))


def facts_of(kind: green_reason.Kind, *facts: object) -> str | None:
    """The digest of the facts a reason of `kind` keeps."""
    return green_reason.made(kind, None, facts=facts).key.facts


# C004: the lowered bars of a review's list, as its record writes them.
NOT_HELD = Named(
    name="tests/test_login.py",
    line=12,
    what="a test of the expired token is marked to skip",
    reason="the token check moved to the gateway.",
    holds=False,
    why="the login still reads the token, so the test has work to do",
)
HELD = replace(
    NOT_HELD,
    name="tests/test_gateway.py",
    holds=True,
    why="the gateway's test holds the rule now",
)
UNJUDGED = replace(NOT_HELD, holds=None)


def bar_cases(name: str, make: Callable[[], Record]) -> list[object]:
    """The cases of C004 on one track."""
    lowered: Key = ("lowered", NOT_HELD.name)
    own = checked(make(), own_checks=True)
    return [
        pytest.param(Case(barred(make(), HELD), ()), id=f"c004-held-{name}"),
        pytest.param(
            Case(barred(make(), NOT_HELD), (lowered,)), id=f"c004-not-held-{name}"
        ),
        pytest.param(
            Case(barred(make(), UNJUDGED), (lowered,)), id=f"c004-no-verdict-{name}"
        ),
        pytest.param(
            Case(barred(make(), bar_listed=False), (("lowered", None),)),
            id=f"c004-no-bar-list-{name}",
        ),
        pytest.param(Case(barred(make()), ()), id=f"c004-empty-list-{name}"),
        pytest.param(
            Case(barred(make(), HELD, NOT_HELD), (lowered,)),
            id=f"c004-one-held-one-not-{name}",
        ),
        pytest.param(
            Case(checked(make(), outcome="red"), (("not-passed", None),)),
            id=f"c004-red-checks-no-bar-{name}",
        ),
        pytest.param(
            Case(barred(own, NOT_HELD), (("own-checks", None), lowered)),
            id=f"c004-own-checks-then-lowered-{name}",
        ),
    ]


# X011 and C001: the personas' reads, beside a pick of the dialectic, whose reason comes after.
PICK = picked(1, "Where", "a")
# C006: a review that left a must-fix, and an attempt nobody answered.
LEFT = replace(REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=())
SILENT = replace(REVIEWED, attempt=2, answered=())
# C008: an edit of a table of Lem's own settings.
SETTINGS = careful.Edits(
    settings=careful.Seen(
        touched=True, base='[branch]\nbase = "main"\n', tip='[branch]\nbase = "dev"\n'
    )
)
FAST_MONEY = Shape(type="docs", why="a word", track="small", careful=("money",))
FULL_MONEY = replace(FAST_MONEY, type="feat", track="full")
# C024: a change the lead made, and a change his help on breaker 1 made, with its change back.
LEAD = changed(1, "changed", 1, "y is taken.", was="y", now="z", by="lead")
STOP = breaker(1)
HELP = taken(2, "The empty cell", "drop the word None", "owner", breaker=1)
MOVED = changed(3, "changed", 1, "his help on breaker 1", was="A", now="B", decision=2)


def asked(number: int, change: int, answer: Answer | None) -> Ask:
    """The task's ask `number` of the owner's Yes or No on `change`, with his `answer`, or
    open; with no answer of a Yes or a No, the question in words that follows his No."""
    question = Question(
        number=1,
        block="question" if answer else "question-text",
        prompt="Before: A. After: B. Yes or No?",
        options=(change_ask.CONFIRMED, change_ask.REFUSED) if answer else (),
        state="answered" if answer else "open",
        answer=answer,
    )
    return Ask(
        id=f"a{number}",
        kind="line",
        path=f"asks/a{number}.md",
        digest="d",
        title="Criterion 1",
        thread="lem the-task",
        idempotency_key=f"k{number}",
        asked=MOMENT,
        questions=(question,),
        change=change,
    )


def said(word: str) -> Answer:
    """The owner's answer `word`, typed at the later moment."""
    return Answer(words=word, picked=(word,), source="typed", at=LATER)


YES = asked(1, MOVED.id, said(change_ask.CONFIRMED))
WAITS = replace(YES, questions=(replace(YES.questions[0], state="open", answer=None),))
NO = asked(1, MOVED.id, said(change_ask.REFUSED))
FOLLOW = asked(2, MOVED.id, None)
BACK = changed(4, "changed", 1, back_why(1, NO), was="B", now="A", decision=2, at=LATER)
# C026: the decisions of the ladder.
CLAUDE = Answered(family="claude", pick="b")
ONE_EXPERT = taken(1, "Where", "b", "experts", answered=(CLAUDE,), advisers=("fable",))
VOTES = (("the merchant, opus", "b"), ("the accountant, sol", "b"))
DECISION: Key = ("decision", "1")


CASES = [
    # C001: a record that meets each condition gives no reason, on either track.
    pytest.param(Case(full(), ()), id="c001-standard"),
    pytest.param(Case(small(), ()), id="c001-fast"),
    # X011: one read nobody answered gives no reason; two in a row give `unread` first.
    pytest.param(
        Case(decided(read_as(full(), read(), QUIET), PICK), (DECISION,)),
        id="x011-one-unanswered-read",
    ),
    pytest.param(
        Case(
            decided(read_as(full(), QUIET, QUIET), PICK),
            (("unread", QUIET.silent[0].name), DECISION),
        ),
        id="x011-two-unanswered-reads",
    ),
    # C002: a missing, red, refused or stopped check.
    pytest.param(
        Case(with_landing(small(), checked=None), (("not-passed", None),)),
        id="c002-missing",
    ),
    pytest.param(
        Case(checked(small(), outcome="red"), (("not-passed", None),)), id="c002-red"
    ),
    pytest.param(
        Case(checked(small(), outcome="refused"), (("not-passed", None),)),
        id="c002-refused",
    ),
    pytest.param(
        Case(checked(small(), outcome="stopped"), (("not-passed", None),)),
        id="c002-stopped",
    ),
    # C003: checks that ran the branch's own commands.
    pytest.param(
        Case(checked(small(), own_checks=True), (("own-checks", None),)),
        id="c003-own-checks",
    ),
    # C004: a lowered bar, on both tracks.
    *bar_cases("fast", small),
    *bar_cases("standard", full),
    # C006: a must-fix, no answered review, and two attempts nobody answered.
    pytest.param(
        Case(reviewed(small(), LEFT), (("must-fix", green_review.identity(LEFT)),)),
        id="c006-must-fix",
    ),
    pytest.param(
        Case(
            reviewed(small()),
            (("unreviewed", None),),
            facts=facts_of("unreviewed", "none"),
        ),
        id="c006-no-answered-review",
    ),
    pytest.param(
        Case(
            reviewed(
                small(),
                replace(REVIEWED, tip=OTHER),
                SILENT,
                replace(SILENT, attempt=3),
            ),
            (("unreviewed", None),),
            facts=facts_of("unreviewed", "silent"),
        ),
        id="c006-two-silent-runs",
    ),
    # C008: a careful task on the fast track, by its shape and by an edit of the settings.
    pytest.param(
        Case(small(shape=FAST_MONEY), (("fast", None),)),
        id="c008-careful-fast",
    ),
    pytest.param(
        Case(full(shape=FULL_MONEY), ()),
        id="c008-careful-standard",
    ),
    pytest.param(
        Case(small(), (("fast", None),), edits=SETTINGS), id="c008-settings-fast"
    ),
    pytest.param(Case(full(), (), edits=SETTINGS), id="c008-settings-standard"),
    # C024: a changed criterion, and what clears it.
    pytest.param(
        Case(decided(full(), LEAD), (("criterion-changed", str(LEAD.id)),)),
        id="c024-changed-no-later-approval",
    ),
    pytest.param(
        Case(approved(decided(full(), LEAD), approval(), approval(number=2)), ()),
        id="c024-later-approval",
    ),
    pytest.param(
        Case(decided(full(), STOP, HELP, MOVED, asks=(YES,)), ()), id="c024-his-yes"
    ),
    pytest.param(
        Case(
            decided(full(), STOP, HELP, MOVED, asks=(WAITS,)),
            (("criterion-changed", str(MOVED.id)),),
        ),
        id="c024-his-yes-or-no-waits",
    ),
    pytest.param(
        Case(decided(full(), STOP, HELP, MOVED, BACK, asks=(NO, FOLLOW)), ()),
        id="c024-change-back",
    ),
    # C025: no approval, an approval without him, also a night's, and his after one without.
    pytest.param(
        Case(approved(full()), (("unapproved", None),)), id="c025-no-approval"
    ),
    pytest.param(
        Case(
            approved(
                full(), approval(at=MOMENT), approval("alone", number=2), mode="alone"
            ),
            (("approved-alone", "2"),),
            facts=facts_of("approved-alone", green_owner.ALONE),
        ),
        id="c025-approved-alone",
    ),
    pytest.param(
        Case(
            approved(full(), approval("alone"), mode="alone", night=date(2026, 11, 25)),
            (("approved-alone", "1"),),
        ),
        id="c025-approved-alone-at-night",
    ),
    pytest.param(
        Case(approved(full(), approval("alone"), approval(number=2)), ()),
        id="c025-his-after-alone",
    ),
    # C026: a decision of his taken without him, and those that are no such decision.
    pytest.param(Case(decided(full(), PICK), (DECISION,)), id="c026-dialectic"),
    pytest.param(
        Case(
            decided(full(), taken(1, "Where", "b", "lead", unsettled=True)), (DECISION,)
        ),
        id="c026-unsettled-lead",
    ),
    pytest.param(
        Case(decided(full(), ONE_EXPERT), (), one_lab="agent"),
        id="c026-one-expert-one-lab-agent",
    ),
    pytest.param(
        Case(decided(full(), ONE_EXPERT), (DECISION,), one_lab="owner"),
        id="c026-one-expert-one-lab-owner",
    ),
    pytest.param(
        Case(decided(full(), taken(1, "Which", "b", "personas", votes=VOTES)), ()),
        id="c026-personas",
    ),
    pytest.param(
        Case(decided(full(), taken(1, "Where", "b", "gate")), ()), id="c026-gate"
    ),
    pytest.param(
        Case(decided(full(), taken(1, "Where", "b", "owner")), ()), id="c026-owner"
    ),
]


@pytest.mark.parametrize("case", CASES)
def test_green_gives_the_keys_of_each_input(case: Case) -> None:
    told = careful.reasons(case.record, case.edits)
    found = green.found(case.record, told, one_lab=case.one_lab)
    assert tuple((one.key.kind, one.key.subject) for one in found) == case.keys
    if case.facts is not None:
        [one] = found
        assert one.key.facts == case.facts
