"""The review and the pull request: rows C005, C007, C008 (the review's floor), C013, C014 and
C015 of the merged list of the new suite. Each case reads the keys of what the code gives (a
refusal's code, a flag, a reason's kind and subject), never its words; a text the pull request
must hold comes from the record or from the module's own function or constant."""

from datetime import timedelta
from typing import TYPE_CHECKING, NamedTuple
from unittest.mock import Mock

import pytest
from msgspec.structs import replace

from lem.app.landing import (
    checks_judge,
    frame,
    pr_criteria,
    pr_decisions,
    pr_head,
    pr_text,
)
from lem.kernel.errors import Refusal
from lem.model.landing import (
    base,
    careful,
    carry,
    checks,
    checks_red,
    green,
    green_owner,
    green_review,
    propose,
    propose_notes,
    review,
    review_cover,
    review_due,
)
from lem.model.landing.bar import Found
from lem.model.landing.rebased import Clash
from lem.model.landing.review_must import Must
from lem.model.landing.review_said import Named, Said
from lem.model.landing.world import Due, Held
from lem.records.decisions import Answered, Taken
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Reviewed
from lem.records.red import Inputs, Red, RedTest
from unit.landing.proposals import (
    FACTS,
    LATER,
    TESTED,
    checked,
    full,
    small,
    taken,
    with_landing,
)
from unit.landing.worlds import BASE, MOMENT, OTHER, REVIEWED, TIP, TREE, world

if TYPE_CHECKING:
    from lem.model.landing.rebased import Merged
    from lem.model.landing.world import World
    from lem.records.record import Record

type Key = tuple[str, str | None]


def keys_of(record: Record, facing: World) -> tuple[Key, ...]:
    """The kind and subject of each reason the green verdict gives for `record` now."""
    found = green.found(record, (), facing, facing.rules.one_lab)
    return tuple((one.key.kind, one.key.subject) for one in found)


def unreviewed(record: Record) -> Record:
    """The record before its first review."""
    return with_landing(record, reviews=(), filed=())


# C005: the review's list of the lowered bars, through `review.decide`.


def said(**fields: object) -> Said:
    """A record of attempt 1 for `TIP`: a read that answered, found no lowered bar and calls
    the change not careful, with `fields` over it."""
    made = Said(
        attempt=1,
        tip=TIP,
        kind="read",
        answered=("claude",),
        lowered=(),
        careful=False,
        careful_why="it reaches no topic",
    )
    defect = Must(
        where="auth.py",
        title="Expired token",
        what="The login accepts an expired token",
    )
    defaults = {"must": (defect,) if fields.get("must_fix") == 1 else ()}
    return replace(made, **{**defaults, **fields})


SILENT = said(
    answered=(),
    lowered=None,
    silent=(Named(name="codex", why="usage limit"),),
    careful=None,
    careful_why=None,
)
NOT_HELD = Found(
    name="tests/test_login.py",
    line=12,
    what="a test of the expired token is marked to skip",
    holds=False,
    why="the login still reads the token",
)
HELD = replace(
    NOT_HELD,
    name="tests/test_gateway.py",
    reason="the gateway tests it",
    holds=True,
    why="the gateway's test holds the rule now",
)
BARE = replace(HELD, reason=None)


class FormCase(NamedTuple):
    """A review's record, and what `review.decide` gives: the refusal's code, or None for a
    review it records with `bar_listed` as given and each lowered bar of the record kept by
    its file and verdict."""

    said: Said
    code: str | None
    listed: bool | None = None


FORMS = [
    pytest.param(FormCase(said(lowered=None), "bar"), id="c005-no-list"),
    pytest.param(FormCase(said(), None, listed=True), id="c005-empty-list"),
    pytest.param(
        FormCase(said(lowered=(NOT_HELD,)), "bar"),
        id="c005-fewer-must-fix-than-not-held",
    ),
    pytest.param(
        FormCase(
            said(lowered=(NOT_HELD, replace(NOT_HELD, name="b.py")), must_fix=1), "bar"
        ),
        id="c005-one-must-fix-for-two-not-held",
    ),
    pytest.param(
        FormCase(said(lowered=(NOT_HELD,), must_fix=1), None, listed=True),
        id="c005-one-must-fix-for-one-not-held",
    ),
    pytest.param(FormCase(said(lowered=(BARE,)), "bar"), id="c005-held-with-no-reason"),
    pytest.param(
        FormCase(said(lowered=(HELD,)), None, listed=True),
        id="c005-held-with-its-reason",
    ),
    pytest.param(FormCase(SILENT, None, listed=False), id="c005-silent-no-list"),
    pytest.param(
        FormCase(replace(SILENT, lowered=()), None, listed=False),
        id="c005-silent-empty-list",
    ),
]


@pytest.mark.parametrize("case", FORMS)
def test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused(
    case: FormCase,
) -> None:
    made = review.decide(unreviewed(small()), world(), case.said, review_due.Facts())
    if case.code is not None:
        assert isinstance(made, Refusal), made
        assert made.code == case.code
        return
    assert isinstance(made, Reviewed), made
    assert made.bar_listed is case.listed
    given = case.said.lowered or ()
    kept = tuple((one.name, one.holds) for one in made.lowered)
    assert kept == tuple((one.name, one.holds) for one in given)


# C008: the floor of the review of an edit of `.lem/settings.toml` on the standard track.

SETTINGS = careful.Edits(
    settings=careful.Seen(
        touched=True, base='[branch]\nbase = "main"\n', tip='[branch]\nbase = "dev"\n'
    )
)
RAN = (Named(name="security", why="the diff reads a token"),)


class FloorCase(NamedTuple):
    """The settings the change edits, the review's kind, and what `review.decide` gives: the
    refusal's code, or the floor the review is recorded under."""

    edits: careful.Edits
    said: Said
    code: str | None
    floor: str | None = None


FLOORS = [
    pytest.param(
        FloorCase(SETTINGS, said(), "under-floor"), id="c008-settings-edit-one-read"
    ),
    pytest.param(
        FloorCase(SETTINGS, said(kind="full", ran=RAN), None, floor="full"),
        id="c008-settings-edit-full-set",
    ),
    pytest.param(
        FloorCase(careful.Edits(), said(), None, floor="read"),
        id="c008-no-edit-one-read",
    ),
]


@pytest.mark.parametrize("case", FLOORS)
def test_an_edit_of_the_settings_gets_the_full_set_at_the_least(
    case: FloorCase,
) -> None:
    record = unreviewed(full())
    facts = review_due.Facts(careful=careful.reasons(record, case.edits))
    made = review.decide(record, world(), case.said, facts)
    if case.code is not None:
        assert isinstance(made, Refusal), made
        assert made.code == case.code
        return
    assert isinstance(made, Reviewed), made
    assert made.floor == case.floor


# C007: a review of an older tip covers no new tip, unless git showed a carry.

NEW = "2" * 40
MOVED = "4" * 40
ON_MOVED = world(tip=NEW, base=MOVED)
LATER_REVIEW = replace(REVIEWED, attempt=2, tip=OTHER, at=LATER + timedelta(minutes=1))
SILENT_READ = replace(REVIEWED, attempt=2, tip=OTHER, answered=())
RESOLUTION_READ = replace(REVIEWED, attempt=3, tip=OTHER, of="resolution")


class CarryCase(NamedTuple):
    """git's merges after a rebase of the reviewed tip `TIP` onto `MOVED` (None: no rebase),
    what `base.judged` records of them, and whether the review `review` covers the tip of
    `facing`, by the carry's source it names."""

    merged: Merged | None
    reviewed: Merged
    carried: bool
    unshown: tuple[str, ...] = ()
    differ: tuple[str, ...] = ()
    covers: bool = False
    source: str | None = None
    facing: World = ON_MOVED
    reviews: tuple[Reviewed, ...] = (REVIEWED,)
    review: Reviewed = REVIEWED
    rebased: bool = True


CARRIES = [
    pytest.param(
        CarryCase(TREE, TREE, carried=True, covers=True, source=TIP),
        id="c007-clean-merge-is-the-tree",
    ),
    pytest.param(
        CarryCase(
            OTHER,
            OTHER,
            carried=False,
            unshown=("a.txt", "b.txt"),
            differ=("a.txt", "b.txt"),
        ),
        id="c007-merge-is-another-tree",
    ),
    pytest.param(
        CarryCase(
            Clash(files=("f.txt",)),
            Clash(files=("f.txt",)),
            carried=False,
            unshown=("f.txt",),
            differ=("a.txt",),
        ),
        id="c007-merge-clashes",
    ),
    pytest.param(
        CarryCase(TREE, OTHER, carried=False),
        id="c007-reviewed-merge-is-another-tree",
    ),
    pytest.param(CarryCase(None, None, carried=False), id="c007-no-merge"),
    pytest.param(
        CarryCase(OTHER, TREE, carried=False, unshown=("a.txt",), differ=("a.txt",)),
        id="c007-tip-before-not-shown",
    ),
    pytest.param(
        CarryCase(TREE, TREE, carried=True, facing=world(tip=NEW, base=BASE)),
        id="c007-carry-on-another-base",
    ),
    pytest.param(
        CarryCase(TREE, TREE, carried=True, facing=world(tip=OTHER, base=MOVED)),
        id="c007-carry-on-another-tip",
    ),
    pytest.param(
        CarryCase(
            TREE,
            TREE,
            carried=True,
            reviews=(REVIEWED, LATER_REVIEW),
            review=LATER_REVIEW,
        ),
        id="c007-newer-review-of-another-tip",
    ),
    pytest.param(
        CarryCase(
            TREE,
            TREE,
            carried=True,
            covers=True,
            source=TIP,
            reviews=(REVIEWED, SILENT_READ, RESOLUTION_READ),
        ),
        id="c007-silent-and-resolution-reads-after-it",
    ),
    pytest.param(
        CarryCase(
            None, None, carried=False, covers=True, facing=world(), rebased=False
        ),
        id="c007-same-tip-no-rebase",
    ),
    pytest.param(
        CarryCase(None, None, carried=False, facing=world(tip=OTHER), rebased=False),
        id="c007-new-tip-no-rebase",
    ),
]


@pytest.mark.parametrize("case", CARRIES)
def test_a_review_covers_a_new_tip_only_by_a_carry_git_showed(case: CarryCase) -> None:
    landing = Landing(reviews=case.reviews)
    if case.rebased:
        after = base.After(
            tip=NEW,
            tree=TREE,
            ahead=1,
            merged=case.merged,
            differ=case.differ,
            reviewed=case.reviewed,
            reviewed_tip=TIP,
        )
        based = base.judged(world(tip=TIP, base=MOVED, now=LATER), after)
        assert (based.carried, based.reviewed, based.unshown_paths) == (
            case.carried,
            TIP if case.carried else None,
            case.unshown,
        )
        landing = replace(landing, based=based)
    assert carry.source(landing, case.facing) == case.source
    assert review_cover.covers(case.review, landing, case.facing) is case.covers


# C013: `propose.made` is green exactly when its keys are empty.

LEFT = replace(REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=())


class MadeCase(NamedTuple):
    """A record, the world of its proposal, and the keys of the reasons it is not green."""

    record: Record
    keys: tuple[Key, ...]
    facing: World = world()


MADE = [
    pytest.param(MadeCase(full(), ()), id="c013-no-reason"),
    pytest.param(
        MadeCase(checked(full(), outcome="red"), (("not-passed", None),)),
        id="c013-one-reason-with-words",
    ),
    pytest.param(
        MadeCase(
            with_landing(full(), reviews=(LEFT,)),
            (
                ("must-fix", green_review.identity(LEFT)),
                ("uncovered", "stale"),
                ("uncovered", "floor"),
            ),
            facing=world(tip=OTHER),
        ),
        id="c013-must-fix-beside-a-stale-review",
    ),
]


@pytest.mark.parametrize("case", MADE)
def test_a_proposal_is_green_exactly_when_it_has_no_reason_key(case: MadeCase) -> None:
    made = propose.made(case.record, case.facing, ())
    assert made.reason_keys is not None
    assert tuple((key.kind, key.subject) for key in made.reason_keys) == case.keys
    assert made.green is (not case.keys)


# C014: the pull request's text agrees with the proposal's record.

CLAUDE = Answered(family="claude", pick="b")
BY_HIM = taken(1, "Where the button goes", "the left", "owner")
ONE_EXPERT = taken(
    2,
    "Which column sorts",
    "the date",
    "experts",
    answered=(CLAUDE,),
    advisers=("fable",),
)
DIALECTIC = taken(3, "What the empty cell says", "a dash", "dialectic")


def decided(record: Record, *decisions: Taken) -> Record:
    """The record with the task's `decisions`."""
    return replace(record, task=replace(record.task, decisions=decisions))


class TextCase(NamedTuple):
    """A record whose pull request's text is read, and whether its proposal is green."""

    record: Record
    green: bool


TEXTS = [
    pytest.param(
        TextCase(decided(full(), BY_HIM), green=True), id="c014-standard-green"
    ),
    pytest.param(
        TextCase(
            decided(checked(full(), criteria=()), BY_HIM, ONE_EXPERT, DIALECTIC),
            green=False,
        ),
        id="c014-standard-not-green",
    ),
    pytest.param(TextCase(decided(small(), BY_HIM), green=True), id="c014-fast-green"),
    pytest.param(
        TextCase(decided(checked(small(), outcome="red"), DIALECTIC), green=False),
        id="c014-fast-not-green",
    ),
]


def body_of(record: Record) -> tuple[propose.Proposal, str]:
    """The proposal of `record` now and its pull request's text, as `propose` makes them."""
    notes = propose_notes.parsed(FACTS.notes)
    assert not isinstance(notes, Refusal)
    proposal = propose.Proposal(
        push=False, proposed=propose.made(record, world(), ()), notes=notes
    )
    return proposal, pr_text.body(record, proposal, FACTS)


@pytest.mark.parametrize("case", TEXTS)
def test_the_pull_request_s_text_says_what_its_record_says(case: TextCase) -> None:
    proposal, body = body_of(case.record)
    # the criteria's fold leaves the body for the details, the whole text the merge agent reads
    details = pr_text.details(case.record, proposal, FACTS).splitlines()
    made = proposal.proposed
    lines = body.splitlines()
    assert made.green is case.green
    assert (pr_head.GREEN in lines) is made.green
    assert made.reason_keys == tuple(
        one.key for one in green.found(case.record, (), world(), world().rules.one_lab)
    )
    assert bool(made.reasons) is not made.green
    for why in made.reasons:
        assert any(line.endswith(why) for line in lines), why
    one_lab = green_owner.one_lab(made)
    decisions = [one for one in case.record.task.decisions if isinstance(one, Taken)]
    for decision in decisions:
        line = pr_decisions.line_of(decision, one_lab)
        assert lines.count(line) == 1, line
        told = [
            one
            for one in lines
            if decision.what in one
            and decision.chose in one
            and not any(one.endswith(why) for why in made.reasons)
        ]
        assert told == [line]
        assert pr_decisions.who(decision) in line
    for criterion in case.record.task.criteria.criteria:
        proved = pr_criteria.proved(case.record, criterion.number)
        for test in criterion.tests:
            shown = [one for one in details if test.command in one]
            assert shown, test.command
            assert any(one.endswith(pr_criteria.PROVED) for one in shown) is proved


# C015: the green verdict and the pull request's "proved" agree on the records a run writes.

COMMAND = TESTED.tests[0]


def run_of(on_branch: int, on_base: int) -> Record:
    """The standard-track record of a run of the checks whose test of criterion 1 exited
    `on_branch` on the tip and `on_base` on the base, as the checks write it: the test's
    problem, the run's outcome and the criteria's checks."""
    problem = checks_red.problem_of(on_branch, on_base)
    test = RedTest(
        criterion=1,
        command=COMMAND.command,
        files=COMMAND.files,
        on_branch=on_branch,
        on_base=on_base,
        problem=problem,
    )
    red = Red(
        ok=problem is None,
        at=MOMENT,
        digest="d1",
        inputs=Inputs(tip=TIP, base=BASE),
        tests=(test,),
    )
    record = full()
    context = frame.Context(
        ports=Mock(), workspace=Mock(), record=record, world=world()
    )
    refused = checks_judge.criteria_refusal(context, red) is not None
    return checked(
        record,
        outcome="refused" if refused else "passed",
        criteria=checks_judge.criteria_of(red, None),
    )


def moved(record: Record) -> Record:
    """The record whose criteria changed since its run of the checks."""
    criteria = replace(record.task.criteria, digest="d2")
    return replace(record, task=replace(record.task, criteria=criteria))


class ProofCase(NamedTuple):
    """A record a run of the checks writes, the keys of the reasons of the checks it gives,
    whether the pull request says criterion 1 is proved, and whether the checks hold."""

    record: Record
    keys: tuple[Key, ...]
    proved: bool
    holds: bool


UNTESTED: Key = ("untested", "1")
NOT_PASSED: Key = ("not-passed", None)
PROOFS = [
    pytest.param(
        ProofCase(run_of(0, 1), (), proved=True, holds=True),
        id="c015-red-on-base-green-on-tip",
    ),
    pytest.param(
        ProofCase(checked(full(), criteria=()), (UNTESTED,), proved=False, holds=True),
        id="c015-no-run-of-the-criteria",
    ),
    pytest.param(
        ProofCase(moved(run_of(0, 1)), (), proved=False, holds=False),
        id="c015-criteria-changed-since-the-run",
    ),
    pytest.param(
        ProofCase(run_of(0, 0), (NOT_PASSED, UNTESTED), proved=False, holds=False),
        id="c015-passes-on-the-base",
    ),
    pytest.param(
        ProofCase(run_of(1, 1), (NOT_PASSED, UNTESTED), proved=False, holds=False),
        id="c015-fails-on-the-tip",
    ),
    pytest.param(
        ProofCase(run_of(1, 0), (NOT_PASSED, UNTESTED), proved=False, holds=False),
        id="c015-fails-on-the-tip-passes-on-the-base",
    ),
]


@pytest.mark.parametrize("case", PROOFS)
def test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip(
    case: ProofCase,
) -> None:
    checks_of = ("not-passed", "untested")
    found = keys_of(case.record, world())
    assert tuple(key for key in found if key[0] in checks_of) == case.keys
    assert pr_criteria.proved(case.record, 1) is case.proved
    held = checks.holds(case.record, world())
    assert isinstance(held, Held) is case.holds, held
    if isinstance(held, Due) and not case.keys:
        assert held.why == checks.MOVED
