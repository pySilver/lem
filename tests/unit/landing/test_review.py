"""The review before a pull request (`model/landing/review*.py`, `careful.py`): the record a
review agent writes, read in the form `prompts/review.md` gives it, the floor, the careful call,
the rounds and the silent attempts, and what the review covers (`landing.md` C row 5, D, F
`read --record`; `land.cmd_read`, `land.due_of` on `main`)."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from inline_snapshot import snapshot
from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import (
    item_carry,
    review_changes,
    review_files,
    review_item,
)
from lem.app.tasks import move
from lem.kernel.errors import Refusal
from lem.model.landing import (
    bar,
    careful,
    dispatches,
    fast_review,
    front_authority,
    green,
    green_proof,
    jobs,
    merge,
    phases,
    review,
    review_due,
    review_form,
    review_said,
)
from lem.model.landing.bar import Found
from lem.model.landing.review_must import Must
from lem.model.landing.review_said import Judged, Named, Outside, Said
from lem.model.landing.world import Due, Held
from lem.model.owner import merging
from lem.model.owner.looks import Look
from lem.records.landing.record import Draft, Landing
from lem.records.landing.review import Counts, Reviewed
from lem.records.landing.start import Based, Resolution
from lem.records.red import Inputs, Proved, Red, RedTest
from lem.records.task import Shape
from lem.records.work import Plan
from unit.landing.worlds import (
    APPROVED,
    BASE,
    CHECKED,
    CRITERION,
    MOMENT,
    OPENED,
    OTHER,
    PREPARED,
    PROPOSED,
    REVIEWED,
    SEEN,
    TIP,
    task,
    world,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.criterion import Criterion
    from lem.records.record import Record

FACTS = review_due.Facts(at_base=frozenset({"docs/backlog/held.md"}))
OUT = Outside(
    where="a.py:f",
    title="f drops a line",
    what="f(2) gives 1",
    against="under",
    why="a reader of the code meets it",
)
# The must-fix of a lowered bar whose reason does not hold.
SKIP = Must(
    where="tests/test_login.py",
    title="the test of the expired token is skipped",
    what="the skip has no reason, and the expired token still reaches the login",
)


def said(**fields: object) -> Said:
    """A record of attempt 1 for `TIP`, a read that answered, found no lowered bar and calls
    the change not careful, with `fields` over it."""
    made = Said(
        attempt=1,
        tip=TIP,
        kind="read",
        answered=("claude",),
        lowered=(),
        must=(),
        careful=False,
        careful_why="it reaches no topic",
    )
    return replace(made, **fields)


def decoded(body: dict) -> Said:
    """The record from its JSON, as `read --record` reads the file."""
    return msgspec.json.decode(msgspec.json.encode(body), type=Said)


def code_of(found: object) -> str:
    return refused_of(found).code


def refused_of(found: object) -> Refusal:
    """The refusal; a case fails on anything else."""
    assert isinstance(found, Refusal), found
    return found


def due_of(found: object) -> str:
    """The step a rule says is due; a case fails on anything else."""
    assert isinstance(found, Due), found
    return found.step


def fresh() -> Record:
    """A fast-track task whose checks passed on `TIP`, with no review yet."""
    return task(**{**PREPARED, "reviews": (), "filed": ()})


def careful_task(*topics: str) -> Record:
    made = fresh()
    shape = Shape(type="docs", why="a word", track="small", careful=topics)
    return replace(made, task=replace(made.task, shape=shape))


# The proof on record: one command under criteria 1 and 2, and one more test of criterion 2.
SHARED = RedTest(criterion=1, command="sh t/a.sh", files=("t/a.sh",), on_base=1)
PROOF = Red(
    ok=True,
    at=MOMENT,
    digest="d",
    inputs=Inputs(tip=TIP, base=BASE),
    tests=(
        SHARED,
        replace(SHARED, criterion=2),
        replace(SHARED, criterion=2, command="sh t/b.sh"),
    ),
)


def proven_task() -> Record:
    """A fast-track task whose checks passed on `TIP`, with the proof `PROOF` on record."""
    made = fresh()
    criteria = replace(made.task.criteria, red=PROOF)
    return replace(made, task=replace(made.task, criteria=criteria))


def verdict(test: RedTest, *, shows: bool = True) -> Judged:
    """The review's verdict on `test`, by its evidence."""
    return Judged(
        evidence=green_proof.evidence(test), shows=shows, why="it fails on it"
    )


def test_the_verdict_on_each_test_s_failure_on_the_base_is_decoded_and_kept() -> None:
    line = {
        "evidence": green_proof.evidence(SHARED),
        "shows": False,
        "why": "a helper file is not on the base",
    }
    form = {"attempt": 1, "tip": TIP, "kind": "read", "answered": ["claude"]}
    worded = decoded({**form, "proof": [line]})
    assert worded.proof == (Judged(**line),)
    for wrong in ({**line, "holds": True}, {"evidence": "e", "why": "w"}):
        with pytest.raises(msgspec.ValidationError):
            decoded({**form, "proof": [wrong]})
    every = (Judged(**line), *map(verdict, PROOF.tests[1:]))
    made = review.decide(proven_task(), world(), said(proof=every), FACTS)
    assert not isinstance(made, Refusal)
    assert made.proof == tuple(
        Proved(evidence=one.evidence, shows=one.shows, why=one.why) for one in every
    )
    # with no proof on record, an answer with no verdict is taken
    taken = review.decide(fresh(), world(), said(), FACTS)
    assert not isinstance(taken, Refusal)
    assert taken.proof == ()


# The attempt and the tip.


def test_the_record_of_another_attempt_or_tip_is_refused() -> None:
    record = fresh()
    early = refused_of(review.decide(record, world(), said(attempt=2), FACTS))
    assert (early.code, early.why, early.fix) == snapshot(
        (
            "attempt",
            "the record says attempt 2, and the next review of this task is attempt 1: `lem land read` prints the number a record carries",
            "the review writes the attempt that lem land read printed",
        )
    )
    again = task(**{**PREPARED, "reviews": (REVIEWED,), "filed": ()})
    sent_again = review.decide(again, world(), said(attempt=1), FACTS)
    assert isinstance(sent_again, Refusal)
    assert (sent_again.code, sent_again.why, sent_again.fix) == snapshot(
        (
            "attempt",
            "the record says attempt 1, and the next review of this task is attempt 2: that review is written down already",
            "the review writes the attempt that lem land read printed",
        )
    )
    stale = review.decide(record, world(), said(tip=OTHER), FACTS)
    assert isinstance(stale, Refusal)
    assert (stale.code, stale.why, stale.fix) == snapshot(
        (
            "tip",
            "the record is of the review of 999999999999, and the branch is at 111111111111 now: that review read another change, and it is not written down",
            "lem land read fix-the-login says what is due for this one",
        )
    )
    for short in ("a" * 9, "HEAD"):
        bad = review_form.tip_refused(short, TIP, "fix-the-login")
        assert bad is not None and bad.code == "tip"
        assert bad.why == (
            "`tip` in the record is the whole commit the review read, 40 hex digits, as "
            f"`lem land read fix-the-login` printed it, and it is {short!r}"
        )
        assert bad.fix == "write the tip lem land read fix-the-login printed"
    assert review_form.tip_refused(TIP, TIP, "fix-the-login") is None


# The floor and the careful call.


def test_a_review_is_refused_under_its_floor_without_a_careful_call_or_careful_and_not_full() -> (
    None
):
    record = fresh()
    made = review.decide(record, world(), said(outside=(OUT,), nit=2), FACTS)
    assert not isinstance(made, Refusal)
    assert (made.attempt, made.tip, made.to_file, made.floor) == (
        1,
        TIP,
        ("r1.1",),
        "read",
    )
    assert [finding.id for finding in made.findings] == ["r1.1"]
    assert made.counts == Counts(nit=2, outside=1)
    missing = refused_of(review.decide(record, world(), said(careful=None), FACTS))
    assert (missing.code, missing.why, missing.fix) == snapshot(
        (
            "no-careful-call",
            'the record makes the careful call: "careful": true or false, the review\'s own reading of the diff against each of the project\'s topics, and "careful_why": one line that names the topic the change reaches, or what was checked to say that it reaches none',
            "the review writes careful and careful_why in its record of fix-the-login",
        )
    )
    assert (
        code_of(review.decide(record, world(), said(careful_why=None), FACTS))
        == "no-careful-call"
    )
    called = refused_of(review.decide(record, world(), said(careful=True), FACTS))
    assert (called.code, called.why, called.fix) == snapshot(
        (
            "careful-not-full",
            "a change the review calls careful gets the project's full set, and the record says one read",
            'the review runs the full set and writes its record with "kind": "full"',
        )
    )
    careful_one = careful_task("a customer is charged")
    under = review.decide(
        careful_one,
        world(),
        said(),
        review_due.Facts(careful=careful.reasons(careful_one, careful.Edits())),
    )
    short = refused_of(under)
    assert (short.code, short.why, short.fix) == snapshot(
        (
            "under-floor",
            "this change gets the project's full set at the least (the request is careful: a customer is charged), and the record says one read",
            "run the project's full set, then lem land read fix-the-login --record FILE",
        )
    )


def test_a_round_names_what_it_ran_and_a_full_set_leaves_nothing_out() -> None:
    record = fresh()
    missing = refused_of(review.decide(record, world(), said(kind="round"), FACTS))
    assert (missing.code, missing.why, missing.fix) == snapshot(
        (
            "ran",
            "a round names each profile it ran in `ran`, with why that profile fits this change",
            'write "ran": [{"name": PROFILE, "why": WHY}, ...] in the record',
        )
    )
    ran = (Named(name="security", why="the diff reads a token"),)
    assert not isinstance(
        review.decide(record, world(), said(kind="round", ran=ran), FACTS), Refusal
    )
    left = said(kind="full", ran=ran, left_out=(Named(name="docs", why="no prose"),))
    incomplete = refused_of(review.decide(record, world(), left, FACTS))
    assert (incomplete.code, incomplete.why, incomplete.fix) == snapshot(
        (
            "left-out",
            "the project's full set leaves no profile out: a profile may be added to it, never dropped",
            'write "left_out": [] on a full review',
        )
    )
    nobody = said(
        answered=(), must_fix=1, silent=(Named(name="codex", why="at capacity"),)
    )
    no_author = refused_of(review.decide(record, world(), nobody, FACTS))
    assert (no_author.code, no_author.why, no_author.fix) == snapshot(
        (
            "answered",
            "the record has findings and no source that answered",
            "`answered` names who found them",
        )
    )


def test_old_rounds_below_full_do_not_use_the_late_careful_review_budget() -> None:
    old = (REVIEWED, replace(REVIEWED, attempt=2, kind="round"))
    record = task(**{**PREPARED, "proposed": PROPOSED, "reviews": old})
    record = replace(record, task=replace(record.task, owner_careful=MOMENT))

    assert due_of(review.holds(record, world())) == "read"
    full = replace(REVIEWED, attempt=3, floor="full", kind="full")
    assert record.landing is not None
    after = replace(record, landing=replace(record.landing, reviews=(*old, full)))
    assert isinstance(review.holds(after, world()), Held)


def test_the_floor_is_full_when_careful_a_round_for_a_large_plan_or_after_a_must_fix() -> (
    None
):
    record = fresh()
    assert review_due.floor(record, (), resolution=False) == review_due.Floor(
        kind="read",
        why="nothing asks for more than one read: the diff and what each profile is for decide",
    )
    assert (
        review_due.floor(record, ("the plan says so: money",), resolution=False).kind
        == "full"
    )
    large = replace(
        record, task=replace(record.task, plan=Plan(path="plan.md", tasks=4))
    )
    floor = review_due.floor(large, (), resolution=False)
    assert (floor.kind, floor.why) == ("round", "the plan has 4 tasks, more than three")
    three = replace(
        record, task=replace(record.task, plan=Plan(path="plan.md", tasks=3))
    )
    assert review_due.floor(three, (), resolution=False).kind == "read"
    must = replace(REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=())
    after = task(**{**PREPARED, "reviews": (must,), "filed": ()})
    assert review_due.floor(after, (), resolution=False) == review_due.Floor(
        kind="round",
        why="an earlier review found a must-fix: after its fix a round reviews the change",
    )
    assert phases.due(after, world()).step == "read"
    assert (
        code_of(review.decide(after, world(), said(attempt=2), FACTS)) == "under-floor"
    )
    assert review_due.floor(after, (), resolution=True) == review_due.Floor(
        kind="read", why="a builder resolved a conflict with the base"
    )
    assert review_due.floor(after, ("x",), resolution=True).kind == "full"


def test_each_reason_the_request_is_careful_in_main_s_order() -> None:
    made = careful_task("a customer is charged")
    planned = replace(
        made, task=replace(made.task, plan=Plan(path="p.md", careful="money moves"))
    )
    called = replace(REVIEWED, careful=True, careful_why="billing/total sets the price")
    reviewed = replace(planned, landing=replace(Landing(), reviews=(called,)))
    settings = careful.Seen(
        touched=True,
        base='[branch]\nland = "owner"\n',
        tip='[branch]\nland = "agent"\n',
    )
    found = careful.reasons(reviewed, careful.Edits(settings=settings))
    assert found == (
        "a customer is charged",
        "the plan says so: money moves",
        "the change edits [branch] of .lem/settings.toml, " + careful.GUARDS,
        "the review says so: billing/total sets the price",
    )


@pytest.mark.parametrize(
    ("seen", "says"),
    [
        (careful.Seen(), None),
        (
            careful.Seen(touched=True, base="[flow]\n", tip=None),
            "the change removes .lem/settings.toml",
        ),
        (
            careful.Seen(touched=True, base="a = 1\n", tip="a = 1 # x\n"),
            "the text of .lem/settings.toml, and no value in it",
        ),
        (careful.Seen(touched=True, base="", tip="[flow\n"), "does not read as TOML"),
        (
            careful.Seen(
                touched=True,
                base="[flow]\ntopics = []\n",
                tip='[flow]\ntopics = ["x"]\n[checks]\n',
            ),
            "[checks] and [flow] of .lem/settings.toml",
        ),
    ],
    ids=["untouched", "removed", "text-only", "not-toml", "tables"],
)
def test_every_edit_of_lem_s_own_settings_is_careful_by_this_code(
    seen: careful.Seen, says: str | None
) -> None:
    found = careful.settings_reason(seen)
    assert (found is None) if says is None else (found is not None and says in found)


def test_a_commit_of_one_machine_s_own_settings_is_careful_and_says_how() -> None:
    assert careful.local_reason(careful.Seen()) is None
    for seen, how in (
        (careful.Seen(touched=True, tip="x"), "adds"),
        (careful.Seen(touched=True, base="x"), "removes"),
        (careful.Seen(touched=True, base="x", tip="y"), "changes"),
    ):
        said_now = careful.local_reason(seen)
        assert said_now is not None and said_now.startswith(
            f"the change {how} .lem/settings.local.toml"
        )


# What the review covers.


@pytest.mark.parametrize(
    ("changed", "load"),
    [
        pytest.param(None, None, id="commit"),
        pytest.param(
            replace(CRITERION, text="Login works offline."), None, id="sentence"
        ),
        pytest.param(replace(CRITERION, no_test="a manual check"), None, id="reason"),
        pytest.param(replace(CRITERION, chart="flowchart LR\nA-->B"), None, id="chart"),
        pytest.param(CRITERION, "100 logins per second.", id="load"),
    ],
)
def test_the_review_covers_its_tip_and_the_commit_file_made_after_it(
    changed: Criterion | None,
    load: str | None,
) -> None:
    if changed:
        assert_criteria_coverage(changed, load)
        return
    record = task(**PREPARED)
    assert review.holds(record, world()).why.startswith("the newest review covers")
    moved = review.holds(record, world(tip=OTHER))
    assert moved.why == "nobody reviewed what changed after it"
    filed_after = replace(CHECKED, items_after=("docs/backlog/x.md",))
    after = task(**{**PREPARED, "checked": filed_after})
    assert due_of(review.holds(after, world(tip=OTHER))) == "read"
    proved = world(tip=OTHER, item_chain=(TIP, OTHER))
    assert review.holds(after, proved).why.startswith("the newest review covers")
    stale = task(
        **{
            **PREPARED,
            "checked": filed_after,
            "reviews": (replace(REVIEWED, tip=BASE),),
        }
    )
    assert due_of(review.holds(stale, proved)) == "read"


def assert_criteria_coverage(changed: Criterion, load: str | None) -> None:
    """A later approval can change the criterion without a new commit."""
    pull = replace(SEEN, draft=True)
    draft = Draft(number=pull.number, url=pull.url, tip=TIP, base=BASE)
    before = task(checked=CHECKED, draft=draft)
    brief = review_changes.started(before, attempt=1, now=MOMENT)
    assert brief.landing and brief.landing.draft
    read = review.decide(brief, world(), said(), FACTS)
    assert not isinstance(read, Refusal)
    source = review_changes.Source(verified="Verified: 1. login.py:42 Login works.")
    reply = replace(read, review="reviews/review-1.json")

    def answered(record: Record) -> Record:
        return review_changes.recorded(
            record, review=reply, world=world(), edits=careful.Edits(), source=source
        )

    reviewed = answered(brief)
    saved = fast_review.covered(reviewed, world(), PROPOSED, pull)
    assert saved and saved.criteria_digest == green_proof.criteria_digest(before.task)
    approval = replace(APPROVED, load=load)
    edited = replace(reviewed.task.criteria, criteria=(changed,), approvals=(approval,))
    current = replace(reviewed, task=replace(reviewed.task, criteria=edited))
    assert fast_review.covered(current, world(), PROPOSED, pull) is None

    # A reply to attempt 1 can arrive after a start-over issues another
    # attempt 1 for the same draft and tip.
    reset = move.change(
        brief, status="ready", line="", start_over="new criteria", now=MOMENT
    )
    reset = replace(reset, task=replace(reset.task, criteria=edited))
    retry = review_changes.started(reset, attempt=1, now=MOMENT)
    assert fast_review.covered(answered(retry), world(), PROPOSED, pull) is None

    # If the proposal already took the draft review, the board and the merge
    # under the lock must also give up that clearance.
    opened = task("open", reads=(saved,), **OPENED)
    pending = replace(opened, task=replace(opened.task, criteria=edited))
    assert phases.due(pending, world(pull=SEEN)).step == "merge-review"
    assert merging.merge_wait(Look(record=pending)) == "reads"
    assert front_authority.cleared(pending, "agent") is None
    assert merge.authority(pending, world(pull=SEEN)) is not None

    # A reply to a separate brief can cross the same edit.
    assert opened.landing
    request = (TIP, BASE, "claude")
    sent = dispatches.started(opened.landing, request, MOMENT, saved.criteria_digest)
    landing = replace(opened.landing, dispatches=(sent,))
    pinned = dispatches.Pinned(tip=TIP, base=BASE, dispatch=sent.number)
    active = replace(opened, landing=landing)
    assert dispatches.resolved(active, pinned) == sent
    assert jobs.dispatched(active, BASE) == sent
    # A pending reply from the previous release cannot clear this tip.
    older = replace(landing, dispatches=(replace(sent, criteria_digest=None),))
    for stale in (replace(pending, landing=landing), replace(opened, landing=older)):
        assert code_of(dispatches.resolved(stale, pinned)) == "old-dispatch"
        assert jobs.dispatched(stale, BASE) is None
    new = green_proof.criteria_digest(pending.task)
    assert dispatches.started(landing, request, MOMENT, new).number != sent.number


@pytest.mark.parametrize(
    ("path", "before", "recorded", "covered"),
    [
        ("docs/backlog/new.md", None, True, True),
        ("docs/backlog/new.md", None, False, False),
        ("docs/backlog/new.md", b"# Old item\n", True, False),
        ("code.py", None, True, False),
    ],
    ids=["filed", "unrecorded", "edited", "outside"],
)
def test_only_new_items_recorded_by_filing_keep_review_coverage(
    tmp_path: Path, path: str, before: bytes | None, *, recorded: bool, covered: bool
) -> None:
    intended = "docs/backlog/new.md"
    files = {"README.md": b"# Shop\n"}
    if before is not None:
        files[path] = before
    git = ModelGit.init(tmp_path, files)
    first = git.remote["main"]
    current = git.outside_commit("main", {path: b"# New text\n"})
    checked = replace(CHECKED, tip=first, items_after=(intended,) if recorded else ())
    proof = item_carry.gathered(git, tmp_path, checked, world(tip=current))
    reviewed = replace(REVIEWED, tip=first)
    record = task(**{**PREPARED, "checked": checked, "reviews": (reviewed,)})

    assert proof.item_chain == ((first, current) if covered else ())
    coverage = review.holds(record, proof)
    if covered:
        assert isinstance(coverage, Held)
    else:
        assert due_of(coverage) == "read"


@pytest.mark.parametrize("change", ("edit-own", "delete-other", "delete-unclaimed"))
def test_an_edit_of_the_tasks_item_or_deletion_of_another_invalidates_coverage(
    tmp_path: Path, change: str
) -> None:
    own = "docs/backlog/own.md"
    other = "docs/backlog/other.md"
    git = ModelGit.init(tmp_path, {own: b"# Own item\n", other: b"# Other item\n"})
    before = git.remote["main"]
    edits: dict[str, dict[str, bytes | None]] = {
        "edit-own": {own: b"# The task edited its item\n"},
        "delete-other": {other: None},
        "delete-unclaimed": {own: None},
    }
    head = git.outside_commit("main", edits[change])
    checked = replace(CHECKED, tip=before, items_after=(own, other))
    proof = item_carry.gathered(git, tmp_path, checked, world(tip=head))
    reviewed = replace(REVIEWED, tip=before)
    record = task(**{**PREPARED, "checked": checked, "reviews": (reviewed,)})
    claimed = None if change == "delete-unclaimed" else own
    record = replace(record, task=replace(record.task, backlog_item=claimed))
    proof = review_item.gathered(git, tmp_path, record, proof)
    assert proof.item_chain == ()
    assert due_of(review.holds(record, proof)) == "read"


def test_a_resolution_of_a_conflict_gets_one_read_of_what_it_changed() -> None:
    resolution = Resolution(files=("a.py",), before=OTHER, after=TIP, base=BASE)
    before = replace(REVIEWED, tip=OTHER, kind="round", floor="round")
    first = replace(REVIEWED, tip="2" * 40)
    before = replace(before, attempt=2)
    record = task(**{**PREPARED, "reviews": (first, before), "resolution": resolution})
    record = replace(record, task=replace(record.task, plan=Plan(path="p.md", tasks=4)))
    assert (
        review.holds(record, world(tip=BASE)).why
        == "two rounds reviewed it: nobody reviewed what changed after it"
    )
    assert due_of(review.holds(record, world())) == "read"
    assert review.holds(record, world()).why.startswith("a builder resolved a conflict")
    made = review.decide(record, world(), said(attempt=3), FACTS)
    assert not isinstance(made, Refusal)
    assert (made.of, made.scope, made.floor) == ("resolution", "resolution", "read")
    changed = review_changes.recorded(
        record, review=made, world=world(), edits=careful.Edits()
    )
    assert changed.landing is not None and changed.landing.resolution is not None
    assert changed.landing.resolution.read == 3
    assert review.holds(changed, world()).why.startswith("the newest review covers")


# The lowered bar: the review finds each one in the diff and gives its verdict.
WEAKER = {
    "name": "tests/test_login.py",
    "line": 12,
    "what": "a test of the expired token is marked to skip",
    "reason": None,
    "holds": False,
    "why": "the expired token still reaches the login, so the test has work to do",
}


def test_the_review_s_list_of_lowered_bars_is_decoded_and_kept() -> None:
    form = {"attempt": 1, "tip": TIP, "kind": "read", "answered": ["claude"]}
    form = {**form, "careful": False, "careful_why": "it reaches no topic"}
    moved = {
        "name": "tests/test_old.py",
        "what": "a test file moved to attic/old.py, out of what runs",
        "reason": "the code it tested is gone",
        "holds": True,
        "why": "attic/old.py tests a module the change deletes",
    }
    # the reason that does not hold is the review's one must-fix
    worded = decoded(
        {
            **form,
            "bar": [WEAKER, moved],
            "must_fix": 1,
            "must": [msgspec.to_builtins(SKIP)],
        }
    )
    made = review.decide(fresh(), world(), worded, FACTS)
    assert not isinstance(made, Refusal)
    assert made.bar_listed
    assert [msgspec.to_builtins(one) for one in made.lowered] == [
        {key: value for key, value in WEAKER.items() if value is not None},
        moved,
    ]
    # an entry with no verdict, no word of what it is, or a line before the first is refused
    for wrong in (
        {key: value for key, value in WEAKER.items() if key != "holds"},
        {key: value for key, value in WEAKER.items() if key != "what"},
        {**WEAKER, "line": 0},
    ):
        with pytest.raises(msgspec.ValidationError):
            decoded({**form, "bar": [wrong]})
    # the review attempt keeps the list, which green reads; the checks keep no word of it
    kept = review_changes.recorded(
        fresh(), review=made, world=world(), edits=careful.Edits()
    )
    assert kept.landing is not None
    assert kept.landing.reviews[-1].lowered == made.lowered


def test_one_must_fix_for_each_file_whose_lowered_bars_the_review_does_not_hold() -> (
    None
):
    # three bars not held in two files (criterion 4 of
    # docs/plans/2026-12-11-lowered-bars-listed-by-file.md)
    found = msgspec.convert(WEAKER, Found)
    dates, refunds = "tests/unit/test_dates.py", "tests/unit/test_refunds.py"
    three = (
        replace(found, name=dates, line=None, what="`test_a` deleted"),
        replace(found, name=dates, line=None, what="`test_b` deleted"),
        replace(found, name=refunds, line=None, what="`test_c` deleted"),
    )
    per_file = tuple(
        Must(where=one, title=f"lowered bar in {one}", what="its tests still have work")
        for one in (dates, refunds)
    )
    two = said(lowered=three, must_fix=2, must=per_file)
    assert isinstance(review.decide(fresh(), world(), two, FACTS), Reviewed)
    one = said(lowered=three, must_fix=1, must=per_file[:1])
    assert code_of(review.decide(fresh(), world(), one, FACTS)) == "bar"


def test_a_bar_not_held_makes_the_read_after_a_conflict_whole_and_its_list_decides() -> (
    None
):
    # the review does not hold a skip and counts it a must-fix; then the base conflicts in
    # another file and a builder resolves it
    found = msgspec.convert(WEAKER, Found)
    first = review.decide(
        fresh(), world(), said(lowered=(found,), must_fix=1, must=(SKIP,)), FACTS
    )
    assert isinstance(first, Reviewed)
    resolution = Resolution(files=("a.py",), before=TIP, after=OTHER, base=BASE)
    record = task(**{**PREPARED, "reviews": (first,), "resolution": resolution})
    now = world(tip=OTHER)
    assert review_due.resolution_due(record.landing or Landing(), now) is None
    due = review.holds(record, now)
    assert isinstance(due, Due)
    assert due.why == "the last one left 1 must-fix"
    # the next read is of the whole change, and its list, empty, decides
    ran = (Named(name="focused", why="a round after a must-fix"),)
    round_two = said(attempt=2, tip=OTHER, kind="round", ran=ran)
    again = review.decide(record, now, round_two, FACTS)
    assert isinstance(again, Reviewed)
    assert (again.of, again.scope) == ("change", "whole")
    after = replace(
        record, landing=replace(record.landing or Landing(), reviews=(first, again))
    )
    assert bar.reasons(after.landing or Landing()) == ()
    assert bar.reasons(record.landing or Landing()) != ()


# A change no review read.


def test_no_change_is_proposed_without_a_review() -> None:
    record = fresh()
    assert phases.due(record, world()).step == "read"
    assert review.holds(record, world()).why == "no review read the change yet"


# The cases of the review round of 2026-11-25 (Astra's findings, each failed before its fix).

QUIET = (Named(name="codex", why="at capacity"),)


def silent_on(attempt: int, tip: str) -> Reviewed:
    """An attempt nobody answered, of `tip`."""
    return replace(
        REVIEWED,
        attempt=attempt,
        tip=tip,
        answered=(),
        findings=(),
        counts=Counts(),
        to_file=(),
        careful=None,
        silent=review_said.kept(QUIET),
    )


def test_a_tip_two_silent_reads_left_unread_has_no_review_that_clears_it() -> None:
    cleared = replace(REVIEWED, tip=OTHER, findings=(), counts=Counts(), to_file=())
    reviews = (cleared, silent_on(2, TIP), silent_on(3, TIP))
    record = task(**{**PREPARED, "reviews": reviews, "filed": ()})
    assert review.newest(record.landing or Landing()) is None
    held = review.holds(record, world())
    assert held.why.startswith("not reviewed: two attempts in a row")
    assert any(one.startswith("not reviewed") for one in green.reasons(record, ()))


def test_a_resolution_is_read_alone_only_after_a_review_that_left_no_must_fix() -> None:
    resolution = Resolution(files=("a.py",), before=OTHER, after=TIP, base=BASE)
    left = replace(
        REVIEWED, tip=OTHER, findings=(), counts=Counts(must_fix=1), to_file=()
    )
    record = task(**{**PREPARED, "reviews": (left,), "resolution": resolution})
    assert review_due.resolution_due(record.landing or Landing(), world()) is None
    made = review.decide(
        record, world(), said(attempt=2, kind="round", ran=QUIET), FACTS
    )
    assert not isinstance(made, Refusal)
    assert (made.of, made.scope) == ("change", "whole")
    clean = replace(left, counts=Counts())
    cleared = task(**{**PREPARED, "reviews": (clean,), "resolution": resolution})
    assert review_due.resolution_due(cleared.landing or Landing(), world()) is not None
    elsewhere = replace(clean, tip=BASE)
    other = task(**{**PREPARED, "reviews": (elsewhere,), "resolution": resolution})
    assert review_due.resolution_due(other.landing or Landing(), world()) is None


def test_the_owner_s_careful_word_raises_the_floor_to_the_full_set() -> None:
    made = task(**PREPARED)
    words = replace(made, task=replace(made.task, owner_careful=MOMENT))
    assert careful.reasons(words, careful.Edits())[0] == "the owner says so"
    assert due_of(review.holds(words, world())) == "read"
    assert (
        review_due.floor(
            words, careful.reasons(words, careful.Edits()), resolution=False
        ).kind
        == "full"
    )


def test_a_record_of_a_landing_before_is_refused_as_named_and_through_a_link(
    tmp_path: Path,
) -> None:
    folder = tmp_path / "tasks" / "gift-note"
    kept = folder / "reviews" / "landing-1"
    kept.mkdir(parents=True)
    (kept / "review-1.json").write_text("{}")
    found = review_files.landing_before(folder, kept / "review-1.json", "gift-note")
    assert found is not None and found.code == "landing-before"
    link = tmp_path / "elsewhere.json"
    link.symlink_to(kept / "review-1.json")
    assert review_files.landing_before(folder, link, "gift-note") is not None
    moving = folder / "reviews" / ".landing-2.moving"
    moving.mkdir()
    (moving / "review-1.json").write_text("{}")
    assert (
        review_files.landing_before(folder, moving / "review-1.json", "gift-note")
        is not None
    )
    (folder / "reviews" / "review-1.json").write_text("{}")
    assert (
        review_files.landing_before(
            folder, folder / "reviews" / "review-1.json", "gift-note"
        )
        is None
    )
    own = tmp_path / "tasks" / "landing-1"
    (own / "reviews" / "landing-1").mkdir(parents=True)
    (own / "reviews" / "landing-1" / "r.json").write_text("{}")
    assert (
        review_files.landing_before(
            own, own / "reviews" / "landing-1" / "r.json", "landing-1"
        )
        is None
    )


def test_a_partial_review_is_a_review_and_keeps_who_did_not_answer() -> None:
    partial = said(nit=1, silent=QUIET)
    made = review.decide(fresh(), world(), partial, FACTS)
    assert not isinstance(made, Refusal)
    assert (made.answered, [one.name for one in made.silent]) == (
        ("claude",),
        ["codex"],
    )
    assert made.findings == ()
    assert made.counts == Counts(nit=1)
    record = task(**{**PREPARED, "reviews": (made,), "filed": ()})
    assert review.holds(record, world()).why.startswith("the newest review covers")


def test_a_review_carries_over_a_rebase_git_showed_clean_and_its_must_fix_stays() -> (
    None
):
    earlier = replace(REVIEWED, tip=OTHER, at=MOMENT.replace(minute=1))
    based = Based(
        tip=TIP, base=BASE, before=OTHER, carried=True, at=MOMENT.replace(minute=2)
    )
    record = task(**{**PREPARED, "reviews": (earlier,), "based": based})
    assert review.holds(record, world()).why.startswith("the newest review covers")
    must = replace(earlier, findings=(), counts=Counts(must_fix=1), to_file=())
    left = task(**{**PREPARED, "reviews": (must,), "based": based})
    outstanding = review.holds(left, world())
    assert due_of(outstanding) == "read"
    assert outstanding.why == "the last one left 1 must-fix"
    uncarried = task(
        **{**PREPARED, "reviews": (earlier,), "based": replace(based, carried=False)}
    )
    assert due_of(review.holds(uncarried, world())) == "read"


def test_a_rounds_careful_call_holds_against_a_resolution_read_that_calls_it_not() -> (
    None
):
    called = replace(
        REVIEWED,
        tip=OTHER,
        kind="full",
        careful=True,
        careful_why="it reaches the payments",
    )
    solved = replace(
        REVIEWED,
        attempt=2,
        of="resolution",
        careful=False,
        careful_why="it reaches none",
    )
    record = task(**{**PREPARED, "reviews": (called, solved)})
    assert careful.reasons(record, careful.Edits()) == (
        "the review says so: it reaches the payments",
    )


@pytest.mark.parametrize("counts", [{"should": 1}, {"nit": 1}])
def test_a_review_with_findings_cannot_be_recorded_as_silent(
    counts: dict[str, int],
) -> None:
    form = said(answered=(), silent=QUIET, careful=None, careful_why=None, **counts)
    assert code_of(review.decide(fresh(), world(), form, FACTS)) == "no-careful-call"


def a_previous_read_below_the_plans_floor() -> Record:
    """A planned task whose one review was a read."""
    record = task(**PREPARED)
    return replace(record, task=replace(record.task, plan=Plan(path="p.md", tasks=4)))


def a_resolution_after_a_read_of_the_whole_change() -> Record:
    """A planned task whose read of the whole change came before a resolution's review."""
    before = replace(REVIEWED, tip=OTHER)
    resolved = Resolution(files=("a.py",), before=OTHER, after=TIP, base=BASE, read=2)
    replied = replace(REVIEWED, attempt=2, of="resolution", scope="resolution")
    record = task(**{**PREPARED, "reviews": (before, replied), "resolution": resolved})
    return replace(record, task=replace(record.task, plan=Plan(path="p.md", tasks=4)))


@pytest.mark.parametrize(
    "made",
    [
        pytest.param(
            a_previous_read_below_the_plans_floor,
            id="a-previous-read-below-the-plans-floor",
        ),
        pytest.param(
            a_resolution_after_a_read_of_the_whole_change,
            id="a-resolution-keeps-the-floor-of-the-whole-change-recorded-before-it",
        ),
    ],
)
def test_a_read_below_the_plans_floor_still_needs_a_round(
    made: Callable[[], Record],
) -> None:
    found = review.holds(made(), world())
    assert due_of(found) == "read"
    assert found.why == "it was read, and this change gets round at the least"


def test_another_change_after_an_answered_review_gets_a_whole_change_review() -> None:
    previous = replace(REVIEWED, tip=OTHER)
    record = task(**{**PREPARED, "reviews": (previous,)})
    made = review.decide(record, world(), said(attempt=2), FACTS)
    assert not isinstance(made, Refusal)
    assert (made.of, made.scope) == ("change", "whole")
