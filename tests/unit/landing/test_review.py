"""The review before a pull request (`model/landing/review*.py`, `careful.py`): the record a
review agent writes, read in the form `prompts/review.md` gives it, the floor, the careful call,
the rounds and the silent attempts, the defects outside the change, and what the review covers
(`landing.md` C row 5, D, F `read --record`; `land.cmd_read`, `land.due_of`, `land.defects_of`
on `main`)."""

import re
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest
from inline_snapshot import snapshot
from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import (
    item_carry,
    review_answer,
    review_changes,
    review_files,
    review_item,
)
from lem.app.tasks import planned
from lem.kernel.errors import Refusal
from lem.model.landing import (
    bar,
    careful,
    green,
    green_proof,
    phases,
    propose,
    review,
    review_due,
    review_form,
    review_said,
)
from lem.model.landing.bar import Found
from lem.model.landing.review_must import Must
from lem.model.landing.review_said import Judged, Named, Outside, Said
from lem.model.landing.world import Due, Held
from lem.records.journal.landing import CarefulMissed, ReviewRound
from lem.records.journal.task import SpanMark
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Finding, Reviewed
from lem.records.landing.review import Named as RecordNamed
from lem.records.landing.start import Based, Resolution
from lem.records.red import Inputs, Proved, Red, RedTest
from lem.records.task import Shape
from lem.records.work import Plan
from unit.landing.worlds import (
    BASE,
    BASED,
    CHECKED,
    MOMENT,
    OTHER,
    PREPARED,
    PROPOSED,
    REVIEWED,
    TIP,
    task,
    world,
)
from unit.task import spaces

if TYPE_CHECKING:
    from lem.records.record import Record

PROMPT = (
    Path(__file__).resolve().parents[3] / "skills" / "lem" / "prompts" / "review.md"
)
FACTS = review_due.Facts(at_base=frozenset({"docs/backlog/held.md"}))
OUT = Outside(
    where="a.py:f",
    title="f drops a line",
    what="f(2) gives 1",
    against="under",
    why="a reader of the code meets it",
)
DEFECT = {"where": "a.py:f", "title": "f drops a line", "what": "f(2) gives 1"}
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


# The record's form, against the prompt that tells the agent to write it.


def test_the_record_names_each_key_the_prompt_tells_the_review_to_write() -> None:
    step = PROMPT.read_text(encoding="utf-8").split("8. **Write two files**", 1)[1]
    told = set(re.findall(r"`([a-z_]+)`", step.split("Before you reply", 1)[0]))
    keys = {field.encode_name for field in msgspec.structs.fields(Said)}
    outside = {field.encode_name for field in msgspec.structs.fields(Outside)}
    assert keys <= told | {"bar"}
    assert {
        "attempt",
        "tip",
        "kind",
        "ran",
        "left_out",
        "answered",
        "silent",
        "must_fix",
        "must",
        "should",
        "nit",
        "outside",
        "careful",
        "careful_why",
        "bar",
        "proof",
        "should_items",
        "out_of_reach",
    } == keys
    assert outside == {"where", "title", "what", "bar", "why", "open"}
    assert outside - {"bar"} <= told | {"where", "title", "what"}
    must = {field.encode_name for field in msgspec.structs.fields(Must)}
    assert must == {"where", "title", "what"} <= told
    judged = {field.encode_name for field in msgspec.structs.fields(Judged)}
    assert judged == {"evidence", "shows", "why"} <= told
    bar = {field.encode_name for field in msgspec.structs.fields(Found)}
    assert bar == {"name", "line", "what", "reason", "holds", "why"} <= told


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


def test_an_answer_that_lacks_a_verdict_or_gives_one_too_many_is_refused() -> None:
    fix = (
        "read `proof` in the inputs of the brief again (lem land read SLUG prints the brief "
        'of now) and give one {"evidence": EVIDENCE, "shows": true or false, "why": ONE '
        "SENTENCE} for each entry, with its `evidence` as the brief gives it"
    ).replace("SLUG", fresh().task.slug)
    # the verdict on criterion 1's run of the shared command does not answer criterion 2's
    lacking = said(proof=(verdict(SHARED), verdict(PROOF.tests[2])))
    refused = refused_of(review.decide(proven_task(), world(), lacking, FACTS))
    assert (refused.code, refused.why, refused.fix) == (
        "proof",
        "the record gives no single verdict on the test of criterion 2, `sh t/a.sh`",
        fix,
    )
    twice = said(proof=(*map(verdict, PROOF.tests), verdict(SHARED, shows=False)))
    assert refused_of(review.decide(proven_task(), world(), twice, FACTS)).why == (
        "the record gives no single verdict on the test of criterion 1, `sh t/a.sh`"
    )
    stray = replace(SHARED, on_base=2)
    extra = said(proof=(*map(verdict, PROOF.tests), verdict(stray)))
    assert refused_of(review.decide(proven_task(), world(), extra, FACTS)).why == (
        "the record gives a verdict on evidence that the proof on record does not hold: "
        f"{green_proof.evidence(stray)[:12]}"
    )
    # an answer of the release before, with no proof, is refused when it is recorded now
    assert code_of(review.decide(proven_task(), world(), said(), FACTS)) == "proof"
    # a silent attempt holds no verdict
    quiet = said(answered=(), silent=(Named(name="codex", why="usage limit"),))
    assert not isinstance(review.decide(proven_task(), world(), quiet, FACTS), Refusal)


def test_a_record_with_a_key_the_prompt_does_not_name_is_refused() -> None:
    form = {"attempt": 1, "tip": TIP, "kind": "read", "answered": []}
    assert decoded(form).attempt == 1
    with pytest.raises(msgspec.ValidationError, match="findings"):
        decoded({**form, "findings": []})
    with pytest.raises(msgspec.ValidationError, match="answered"):
        decoded({"attempt": 1, "tip": TIP, "kind": "read"})


@pytest.mark.parametrize(
    ("body", "names"),
    [
        ({"kind": "deep"}, "kind"),
        ({"must_fix": -1}, "must_fix"),
        ({"nit": True}, "nit"),
        ({"answered": [""]}, "answered"),
        ({"ran": [{"name": "codex"}]}, "why"),
        ({"ran": [{"name": "codex", "why": "w", "more": 1}]}, "more"),
        ({"outside": 2}, "outside"),
        ({"outside": [{"where": "app.txt"}]}, "title"),
        ({"outside": [{**DEFECT}]}, "bar"),
        ({"outside": [{**DEFECT, "bar": "low"}]}, "bar"),
        ({"outside": [{**DEFECT, "bar": "over", "item": "docs/backlog/x.md"}]}, "item"),
        ({"outside": [{**DEFECT, "bar": "under", "why": "two\nlines"}]}, "why"),
    ],
    ids=[
        "kind-another-word",
        "count-under-0",
        "count-true",
        "answered-no-name",
        "named-no-why",
        "named-own-key",
        "outside-a-count",
        "outside-place-only",
        "outside-no-bar",
        "outside-another-bar",
        "outside-own-key",
        "outside-why-two-lines",
    ],
)
def test_a_record_of_another_form_is_refused_by_the_key_that_is_wrong(
    body: dict, names: str
) -> None:
    form = {"attempt": 1, "tip": TIP, "kind": "read", "answered": ["claude"]}
    with pytest.raises(msgspec.ValidationError, match=names):
        decoded({**form, **body})


def test_zero_is_no_defect_and_each_entry_gets_its_number_and_keeps_the_call() -> None:
    assert (
        review_said.defects(
            decoded(
                {"attempt": 2, "tip": TIP, "kind": "read", "answered": [], "outside": 0}
            )
        )
        == ()
    )
    listed = [
        {**DEFECT, "bar": "over"},
        {**DEFECT, "bar": "cheap", "why": "a comment that says the opposite"},
        {**DEFECT, "bar": "over", "open": "docs/backlog/held.md"},
    ]
    record = decoded(
        {
            "attempt": 2,
            "tip": TIP,
            "kind": "read",
            "answered": ["claude"],
            "outside": listed,
        }
    )
    found = review_outside_findings(record)
    assert [(one.where, one.title, one.what, one.level) for one in found] == [
        (DEFECT["where"], DEFECT["title"], DEFECT["what"], "nit")
    ] * 3
    assert [(one.id, one.against, one.why, one.open) for one in found] == [
        ("r2.1", "over", None, None),
        ("r2.2", "cheap", "a comment that says the opposite", None),
        ("r2.3", "over", None, "docs/backlog/held.md"),
    ]


def review_outside_findings(record: Said) -> tuple[Finding, ...]:
    from lem.model.landing import review_outside

    return review_outside.findings(record)


def test_under_or_cheap_with_no_why_and_an_open_that_is_no_file_at_the_base_are_refused() -> (
    None
):
    from lem.model.landing import review_outside

    for call in ("under", "cheap"):
        bare = said(
            outside=(replace(OUT, against="over"), replace(OUT, against=call, why=None))
        )
        made = review_outside.refused(bare, "docs/backlog", FACTS.at_base)
        assert made is not None
        label = {"under": "under the bar", "cheap": "cheap"}[call]
        assert made.code == "outside"
        assert made.why == (
            f'the defect r1.2 outside the change ("{OUT.title}") is {call}, '
            f"and has no `why`: one line that says why it is {label}"
        )
        assert (
            made.fix
            == "the review writes the defect as prompts/review.md, step 5, says"
        )
    for path in (
        "docs/backlog/gone.md",
        "docs/other/held.md",
        "docs/backlog/../backlog/held.md",
    ):
        opened = said(outside=(replace(OUT, open=path),))
        made = review_outside.refused(opened, "docs/backlog", FACTS.at_base)
        assert made is not None and made.code == "outside"
        assert made.why == (
            f'`open` of the defect r1.1 outside the change ("{OUT.title}") is '
            f"{path!r}, which is no file of the backlog folder docs/backlog at the base "
            "and no item another open task's branch adds"
        )
        assert made.fix == (
            "`open` is the path of an item of the base that holds the same defect, as "
            "`backlog` in the file that `lists` of the review's brief names gives it, or the "
            "`open` of an item of `elsewhere` there, or it is left out"
        )
    assert (
        review_outside.refused(
            said(outside=(replace(OUT, open="docs/backlog/held.md"),)),
            "docs/backlog",
            FACTS.at_base,
        )
        is None
    )
    worded = said(outside=(replace(OUT, title="!!"),))
    invalid = refused_of(review_outside.refused(worded, "docs/backlog", FACTS.at_base))
    assert (invalid.code, invalid.why, invalid.fix) == snapshot(
        (
            "outside",
            'the title of the defect r1.1 ("!!") has no word for a file name',
            "the review writes the defect as prompts/review.md, step 5, says",
        )
    )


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


# What the review holds: the rounds, the silent attempts, and what it covers.


def test_two_rounds_go_on_to_the_owner_with_what_they_left_open() -> None:
    first = replace(REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=())
    second = replace(first, attempt=2, kind="round", floor="round")
    record = task(**{**PREPARED, "reviews": (first, second), "filed": ()})
    held = review.holds(record, world())
    assert held.why == "two rounds reviewed it: the last one left 1 must-fix"
    third = said(attempt=3, kind="round", ran=(Named(name="p", why="w"),))
    assert not isinstance(review.decide(record, world(), third, FACTS), Refusal)


def test_a_full_round_after_a_late_careful_call_counts_the_first_review() -> None:
    first = replace(REVIEWED, kind="read", floor="read", findings=(), to_file=())
    second = replace(
        first, attempt=2, kind="full", floor="full", counts=Counts(must_fix=1)
    )
    record = task(**{**PREPARED, "proposed": PROPOSED, "reviews": (first, second)})
    record = replace(record, task=replace(record.task, owner_careful=MOMENT))
    facing = world()
    assert phases.due(record, facing).step == "propose"
    proposed = propose.made(record, facing, ("the owner says so",))
    assert not proposed.green
    assert proposed.who_acts == "owner"
    assert "two rounds reviewed it: the last one left 1 must-fix" in proposed.reasons


def test_a_review_nobody_answered_is_started_once_more_then_the_request_goes_on() -> (
    None
):
    quiet = (Named(name="the review agent", why="it ended with no files"),)
    silent = said(answered=(), silent=quiet, careful=None, careful_why=None)
    assert review_form.silent(silent)
    assert not review_form.silent(said(answered=(), silent=()))
    assert not review_form.silent(replace(silent, must_fix=1))
    record = fresh()
    first = review.decide(record, world(), silent, FACTS)
    assert not isinstance(first, Refusal) and first.careful is None
    once = task(**{**PREPARED, "reviews": (first,), "filed": ()})
    assert due_of(review.holds(once, world())) == "read"
    second = review.decide(once, world(), replace(silent, attempt=2), FACTS)
    assert not isinstance(second, Refusal)
    twice = task(**{**PREPARED, "reviews": (first, second), "filed": ()})
    assert review.holds(twice, world()).why.startswith(
        "not reviewed: two attempts in a row"
    )
    assert phases.due(twice, world()).step == "propose"


def test_the_review_covers_its_tip_and_the_commit_file_made_after_it() -> None:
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


def test_a_plan_must_record_at_least_one_task_before_review_selection(
    tmp_path: Path,
) -> None:
    where = spaces.workspace(tmp_path)
    slug = "export-column"
    before = spaces.made(where, slug, status="building")
    with pytest.raises(Refusal) as refused:
        planned.planned(where, slug, Plan(path="", tasks=0))
    assert refused.value.code == "plan-tasks"
    assert f"lem task planned {slug} --tasks N" in refused.value.fix
    assert spaces.read(where, slug) == before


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


# What a recorded review writes.


def test_the_brief_starts_the_review_s_span_once_and_the_record_ends_it() -> None:
    record = fresh()
    started = review_changes.started(record, attempt=1, now=MOMENT)
    assert review_changes.started(started, attempt=1, now=MOMENT) == started
    assert [(span.name, span.job, span.end) for span in started.task.spans] == [
        ("review", "attempt 1", None)
    ]
    made = review.decide(started, world(), said(), FACTS)
    assert not isinstance(made, Refusal)
    done = review_changes.recorded(
        started, review=made, world=world(), edits=careful.Edits()
    )
    assert done.task.spans[0].end == made.at
    kinds = [type(entry) for entry in done.journal]
    assert kinds == [SpanMark, ReviewRound, SpanMark]


def test_a_careful_call_the_plan_did_not_make_is_noted_once() -> None:
    record = fresh()
    full = said(
        kind="full",
        careful=True,
        careful_why="billing/total sets the price",
        ran=(Named(name="all", why="careful"),),
    )
    made = review.decide(record, world(), full, FACTS)
    assert not isinstance(made, Refusal)
    once = review_changes.recorded(
        record, review=made, world=world(), edits=careful.Edits()
    )
    missed = [entry for entry in once.journal if isinstance(entry, CarefulMissed)]
    assert [(entry.round, entry.why) for entry in missed] == [
        (1, "billing/total sets the price")
    ]
    twice = review_changes.missed(once, made)
    assert twice == once
    planned = replace(
        record, task=replace(record.task, plan=Plan(path="p.md", careful="money"))
    )
    assert not [
        entry
        for entry in review_changes.recorded(
            planned, review=made, world=world(), edits=careful.Edits()
        ).journal
        if isinstance(entry, CarefulMissed)
    ]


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


def test_an_answer_with_no_list_of_lowered_bars_is_refused_and_an_empty_one_says_none() -> (
    None
):
    refused = refused_of(review.decide(fresh(), world(), said(lowered=None), FACTS))
    assert (refused.code, refused.why, refused.fix) == snapshot(
        (
            "bar",
            "the record gives no `bar`: an answered review lists each lowered bar it found in the diff, and `[]` says that it found none",
            'read step 7 of the review\'s prompt again (lem land read fix-the-login prints the brief of now) and write "bar": one {"name": FILE, "line": LINE or null, "what": WHAT IT IS, "reason": THE REASON FOUND or null, "holds": true or false, "why": ONE SENTENCE} for each lowered bar, or "bar": []; give "proof" in the same answer, one verdict for each entry of `proof` in the brief, [] when it has none',
        )
    )
    # `[]` says that the review found none, and that it judged the bar
    made = review.decide(fresh(), world(), said(lowered=()), FACTS)
    assert not isinstance(made, Refusal)
    assert (made.lowered, made.bar_listed) == ((), True)
    # a silent attempt judges nothing, and gives no list
    quiet = said(
        answered=(),
        lowered=None,
        silent=(Named(name="codex", why="usage limit"),),
        careful=None,
        careful_why=None,
    )
    silent = review.decide(fresh(), world(), quiet, FACTS)
    assert isinstance(silent, Reviewed)
    assert not silent.bar_listed
    # a silent reply with an empty list judged nothing either
    emptied = review.decide(fresh(), world(), replace(quiet, lowered=()), FACTS)
    assert isinstance(emptied, Reviewed)
    assert not emptied.bar_listed


def test_a_reason_held_that_nobody_gave_or_not_held_and_not_counted_is_refused() -> (
    None
):
    found = msgspec.convert(WEAKER, Found)
    bare = said(lowered=(replace(found, holds=True),))
    refused = refused_of(review.decide(fresh(), world(), bare, FACTS))
    assert (refused.code, refused.why, refused.fix) == snapshot(
        (
            "bar",
            "the record holds a reason that the builder did not give: tests/test_login.py has `holds` true and no `reason`; with no reason found, a lowered bar does not hold",
            'write the reason the builder gave in `reason`, or "holds": false, a must-fix',
        )
    )
    uncounted = refused_of(
        review.decide(fresh(), world(), said(lowered=(found,)), FACTS)
    )
    assert uncounted.code == "bar"
    counted = review.decide(
        fresh(), world(), said(lowered=(found,), must_fix=1, must=(SKIP,)), FACTS
    )
    assert isinstance(counted, Reviewed)
    # one must-fix for each file whose lowered bars it does not hold, not one for each bar:
    # three bars not held in two files (criterion 4 of
    # docs/plans/2026-12-11-lowered-bars-listed-by-file.md)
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
    reasoned = said(
        lowered=(replace(found, holds=True, reason="the gateway tests it"),)
    )
    assert isinstance(review.decide(fresh(), world(), reasoned, FACTS), Reviewed)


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


def test_after_a_review_of_the_release_before_a_conflict_gets_a_read_of_the_whole_change() -> (
    None
):
    # Lem 0.4.17 recorded a review that does not hold a deletion and counts no must-fix; after
    # the update a conflict in another file is resolved
    old_word = RecordNamed(name="tests/old.sh", why="it still has work", holds=False)
    old = replace(REVIEWED, lowered=(old_word,), bar_listed=False)
    resolution = Resolution(files=("a.py",), before=TIP, after=OTHER, base=BASE)
    record = task(**{**PREPARED, "reviews": (old,), "resolution": resolution})
    now = world(tip=OTHER)
    assert review_due.resolution_due(record.landing or Landing(), now) is None
    due = review.holds(record, now)
    assert isinstance(due, Due)
    assert not due.why.startswith("a builder resolved a conflict")
    made = review.decide(record, now, said(attempt=2, tip=OTHER), FACTS)
    assert isinstance(made, Reviewed)
    assert (made.of, made.scope) == ("change", "whole")
    # a review of this release in its place: the read of the resolution alone is due
    judged = replace(REVIEWED, lowered=())
    held = task(**{**PREPARED, "reviews": (judged,), "resolution": resolution})
    assert review_due.resolution_due(held.landing or Landing(), now) == resolution


def test_a_read_of_a_resolution_after_a_silent_attempt_is_recorded_as_of_the_resolution() -> (
    None
):
    resolution = Resolution(files=("a.py",), before=TIP, after=OTHER, base=BASE)
    quiet = replace(REVIEWED, attempt=2, tip=OTHER, answered=(), bar_listed=False)
    record = task(
        **{**PREPARED, "reviews": (REVIEWED, quiet), "resolution": resolution}
    )
    now = world(tip=OTHER)
    assert review_due.resolution_due(record.landing or Landing(), now) == resolution
    made = review.decide(record, now, said(attempt=3, tip=OTHER), FACTS)
    assert isinstance(made, Reviewed)
    assert (made.of, made.scope) == ("resolution", "resolution")


# The file `--record` names.


def test_the_record_file_is_found_from_the_working_directory_first_then_the_task_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    here, folder = tmp_path / "main", tmp_path / "tasks" / "gift-note"
    (folder / "reviews").mkdir(parents=True)
    here.mkdir()
    (folder / "reviews" / "review-1.json").write_text("{}")
    monkeypatch.chdir(here)
    assert (
        review_files.task_file("reviews/review-1.json", folder)
        == folder / "reviews" / "review-1.json"
    )
    (here / "reviews").mkdir()
    (here / "reviews" / "review-1.json").write_text("{}")
    assert (
        review_files.task_file("reviews/review-1.json", folder)
        == here / "reviews" / "review-1.json"
    )
    absolute = folder / "reviews" / "review-1.json"
    assert review_files.task_file(str(absolute), folder) == absolute
    with pytest.raises(Refusal) as missing:
        review_files.task_file("notes.md", folder)
    assert (
        str(here / "notes.md") in missing.value.why
        and str(folder / "notes.md") in missing.value.why
    )
    with pytest.raises(Refusal):
        review_files.task_file(str(here / "missing.json"), folder)


def test_a_record_that_does_not_read_is_refused_with_its_form(tmp_path: Path) -> None:
    bad = tmp_path / "review-1.json"
    bad.write_text("{not json")
    with pytest.raises(Refusal) as refused:
        review_answer.said(bad)
    assert refused.value.code == "review-file"
    assert "careful_why" in refused.value.fix


def test_no_change_is_proposed_without_a_review() -> None:
    record = fresh()
    assert phases.due(record, world()).step == "read"
    assert review.holds(record, world()).why == "no review read the change yet"


def test_the_review_is_not_due_before_the_checks_hold() -> None:
    unchecked = task(**{**PREPARED, "checked": None, "reviews": (), "filed": ()})
    assert phases.due(unchecked, world()).step == "checks"
    other = replace(CHECKED, inputs="another digest of the commands")
    changed = task(**{**PREPARED, "checked": other, "reviews": (), "filed": ()})
    assert phases.due(changed, world()).step == "checks"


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


def test_the_floor_a_review_was_recorded_under_holds_after_it() -> None:
    edited = careful.Edits(
        settings=careful.Seen(touched=True, base="a = 1\n", tip="a = 2\n")
    )
    record = fresh()
    facts = review_due.Facts(careful=careful.reasons(record, edited))
    assert code_of(review.decide(record, world(), said(), facts)) == "under-floor"
    ran = (Named(name="all", why="the settings"),)
    made = review.decide(record, world(), said(kind="full", ran=ran), facts)
    assert not isinstance(made, Refusal) and made.floor == "full"
    short = replace(made, kind="read")
    assert (
        due_of(review.holds(task(**{**PREPARED, "reviews": (short,)}), world()))
        == "read"
    )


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


def test_the_items_filed_after_a_clean_read_of_the_resolution_keep_its_cover() -> None:
    resolution = Resolution(files=("a.py",), before=OTHER, after=TIP, base=BASE, read=2)
    clean = replace(REVIEWED, tip=OTHER, findings=(), counts=Counts(), to_file=())
    solved = replace(
        REVIEWED,
        attempt=2,
        of="resolution",
        scope="resolution",
        findings=(),
        counts=Counts(),
        to_file=(),
    )
    filed_after = replace(CHECKED, items_after=("docs/backlog/x.md",))
    record = task(
        **{
            **PREPARED,
            "reviews": (clean, solved),
            "resolution": resolution,
            "checked": filed_after,
        }
    )
    assert review.holds(record, world(tip=BASE, item_chain=(TIP, BASE))).why.startswith(
        "the newest review covers"
    )


@pytest.mark.parametrize("counts", [{"should": 1}, {"nit": 1}])
def test_a_review_with_findings_cannot_be_recorded_as_silent(
    counts: dict[str, int],
) -> None:
    form = said(answered=(), silent=QUIET, careful=None, careful_why=None, **counts)
    assert code_of(review.decide(fresh(), world(), form, FACTS)) == "no-careful-call"


def test_a_round_keeps_the_profiles_and_finding_counts_it_reported() -> None:
    ran = Named(name="security", why="the change reads a token")
    left = Named(name="docs", why="the change has no prose")
    form = said(
        kind="round", ran=(ran,), left_out=(left,), must_fix=1, must=(SKIP,), should=2
    )
    made = review.decide(fresh(), world(), form, FACTS)
    assert not isinstance(made, Refusal)
    assert [(one.name, one.why) for one in made.ran] == [
        ("security", "the change reads a token")
    ]
    assert [(one.name, one.why) for one in made.left_out] == [
        ("docs", "the change has no prose")
    ]
    assert made.counts == Counts(must_fix=1, should=2)
    assert (made.of, made.scope) == ("change", "whole")


def test_removing_the_tasks_own_item_needs_no_review_of_the_removal() -> None:
    record = task(**PREPARED)
    assert review.holds(record, world(tip=OTHER, own_item_removed_from=TIP)) == Held(
        why="the newest review covers this change, with no must-fix"
    )


def test_an_item_added_after_a_proved_rebase_keeps_the_review() -> None:
    rebased = "2" * 40
    checked = replace(CHECKED, tip=rebased, items_after=("docs/backlog/login.md",))
    based = replace(BASED, before=TIP, tip=rebased, carried=True, reviewed=TIP)
    record = task(**{**PREPARED, "based": based, "checked": checked})
    current = world(tip=OTHER, item_chain=(rebased, OTHER))
    assert review.holds(record, current) == Held(
        why="the newest review covers this change, with no must-fix"
    )


def test_the_two_round_limit_names_both_the_must_fix_and_the_changed_tip() -> None:
    left = replace(
        REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=(), kind="round"
    )
    record = task(**{**PREPARED, "reviews": (left, replace(left, attempt=2))})
    assert review.holds(record, world(tip=OTHER)) == Held(
        why=(
            "two rounds reviewed it: the last one left 1 must-fix, and "
            "nobody reviewed what changed after it"
        )
    )
    assert green.reasons(record, (), world(tip=OTHER)) == (
        (
            "the review does not cover this change: the last one left 1 must-fix, and "
            "nobody reviewed what changed after it"
        ),
    )


def test_a_review_can_only_name_an_open_item_in_this_projects_backlog() -> None:
    off = replace(OUT, open="elsewhere/note.md")
    facts = replace(FACTS, folder="tracker/backlog")
    found = refused_of(review.decide(fresh(), world(), said(outside=(off,)), facts))
    assert found.code == "outside"
    assert found.why.endswith(
        "which is no file of the backlog folder tracker/backlog at the base and no item "
        "another open task's branch adds"
    )


@pytest.mark.parametrize("counts", [{"should": 1}, {"nit": 1}])
def test_each_finding_needs_an_answered_source(counts: dict[str, int]) -> None:
    report = said(answered=(), silent=QUIET, **counts)
    assert code_of(review.decide(fresh(), world(), report, FACTS)) == "answered"


def test_a_previous_read_below_the_plans_floor_still_needs_a_round() -> None:
    record = task(**PREPARED)
    planned = replace(
        record, task=replace(record.task, plan=Plan(path="p.md", tasks=4))
    )
    found = review.holds(planned, world())
    assert due_of(found) == "read"
    assert found.why == "it was read, and this change gets round at the least"


def test_another_change_after_an_answered_review_gets_a_whole_change_review() -> None:
    previous = replace(REVIEWED, tip=OTHER)
    record = task(**{**PREPARED, "reviews": (previous,)})
    made = review.decide(record, world(), said(attempt=2), FACTS)
    assert not isinstance(made, Refusal)
    assert (made.of, made.scope) == ("change", "whole")


def test_a_resolution_keeps_the_floor_of_the_whole_change_recorded_before_it() -> None:
    before = replace(REVIEWED, tip=OTHER)
    resolved = Resolution(files=("a.py",), before=OTHER, after=TIP, base=BASE, read=2)
    replied = replace(REVIEWED, attempt=2, of="resolution", scope="resolution")
    record = task(**{**PREPARED, "reviews": (before, replied), "resolution": resolved})
    large = replace(record, task=replace(record.task, plan=Plan(path="p.md", tasks=4)))
    assert (
        review.holds(large, world()).why
        == "it was read, and this change gets round at the least"
    )
