"""After a run of the criteria's tests failed on the tip the checks passed on, a later run on the
same tip that passes makes the pull request green again only through a short read of what that
run printed on the branch (criterion 3, step 4, of
`docs/plans/2026-12-11-small-landing-defects-from-the-suite-designs.md`, and its decision 10):
the verdicts given before the failure bind no later run on that tip, and the records it writes
are read by the release before."""

import dataclasses
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Literal
from unittest.mock import Mock

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import checks_criteria, checks_judge, frame, next_record, pr_head
from lem.app.landing.world import gather
from lem.app.tasks import where
from lem.board.views.panel.verdict import verdict as panel_verdict
from lem.board.views.world import Seen
from lem.model.landing import (
    begin_cause,
    green,
    green_proof,
    phases,
    review,
    review_due,
    review_owed,
)
from lem.model.landing.review_said import Judged, Named, Said
from lem.model.landing.world import Due
from lem.model.owner import merging
from lem.model.owner.looks import Look
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Filed, Reviewed
from lem.records.landing.start import Based
from lem.records.red import Failed, Proved, Red, RedTest
from lem.store import tasks
from unit.landing.proposals import full, with_landing
from unit.landing.test_failed_proof_run import FIRST, ITEMS, SECOND, run, with_run
from unit.landing.worlds import (
    BASED,
    CHECKED,
    MOMENT,
    OPENED,
    OTHER,
    PREPARED,
    PROPOSED,
    REVIEWED,
    SEEN,
    TIP,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.records.record import Record

# The failed run is written an hour after the review, and the short read an hour after that.
FAILED_AT = MOMENT + timedelta(hours=1)
READ_AT = MOMENT + timedelta(hours=2)
FACTS = review_due.Facts()
# The item Lem filed after round 1 (criterion 1 of
# `docs/plans/2026-12-11-green-again-after-a-backlog-only-tip.md`), and the file of criterion 2
# that is no item Lem filed.
FILED_ITEM = "docs/backlog/the-login-drops-a-word.md"
CODE = "src/lem/model/landing/checks.py"


def verdict(
    test: RedTest, *, shows: bool = True, why: str = "it fails on it"
) -> Proved:
    """A review's verdict on `test`, by its evidence."""
    return Proved(evidence=green_proof.evidence(test), shows=shows, why=why)


def reviewed(*, failed: bool) -> Record:
    """A task on the standard track whose review on `TIP` said that both tests prove their
    criteria, whose run on record on `TIP` holds, and, when `failed`, an earlier run on the
    same tip that failed after that review."""
    first = replace(REVIEWED, proof=(verdict(FIRST), verdict(SECOND)))
    made = with_landing(full(), reviews=(first,))
    criteria = replace(
        made.task.criteria,
        red=run(ok=True),
        failed=Failed(tip=TIP, at=FAILED_AT) if failed else None,
    )
    return replace(made, task=replace(made.task, criteria=criteria))


def reviews_of(record: Record) -> tuple[Reviewed, ...]:
    """The review attempts on record."""
    return (record.landing or Landing()).reviews


def said(**fields: object) -> Said:
    """The record of the short read as its agent writes it: attempt 2 on `TIP`, one read that
    says each test ran."""
    made = Said(
        attempt=2,
        tip=TIP,
        kind="read",
        answered=("claude",),
        lowered=(),
        must=(),
        careful=False,
        careful_why="the careful call of round 1 stands",
        proof=tuple(
            Judged(evidence=green_proof.evidence(one), shows=True, why="it ran")
            for one in (FIRST, SECOND)
        ),
    )
    return replace(made, **fields)


def test_a_later_run_on_a_tip_that_only_adds_items_waits_for_the_short_read() -> None:
    """The run failed on the checked tip `TIP`, and the later run that holds ran on `ITEMS`,
    which only adds the review's items: the verdicts given before the failure bind it no more
    than a later run on `TIP`, and the short read is due."""
    before = reviewed(failed=True)
    criteria = replace(before.task.criteria, red=run(ok=True, tip=ITEMS))
    record = replace(before, task=replace(before.task, criteria=criteria))
    assert green.reasons(record, ()) == tuple(
        f"criterion {one.criterion}: no review said whether its test `{one.command}` failed "
        "on the base because the change is absent"
        for one in (FIRST, SECOND)
    )
    filed = world(tip=ITEMS, item_chain=(TIP, ITEMS), now=READ_AT)
    assert review.holds(record, filed) == Due(step="read", why=review.LATER_RUN)


def committed(git: ModelGit, path: Path, name: str, body: bytes) -> str:
    """The commit on the worktree's branch that writes `body` at `name`."""
    (path / name).parent.mkdir(parents=True, exist_ok=True)
    (path / name).write_bytes(body)
    made = git.commit(path, f"change {name}", (name,))
    assert isinstance(made, str), made
    return made


def after_the_checks_ran_again(
    tmp_path: Path, added: str, *, rebased: bool
) -> tuple[Record, World]:
    """Round 1 read the tip `abc123` and left no must-fix; when `rebased`, a clean rebase
    carried it onto a newer base; then the tip `def456` adds `added` and nothing else. A run
    of the criteria's tests failed on `def456`, the checks ran again there (no items after
    them), and a later run passed. The record, and the world `gather` gives for it from the
    task's worktree in git's model."""
    space = workspace(tmp_path / "checkout")
    made = reviewed(failed=False)
    path = where.worktree(space, made.task.slug)
    git = ModelGit.init(path, {"login.py": b"enabled = True\n"})
    read_tip = committed(git, path, "login.py", b"enabled = False\n")
    carried_tip = read_tip
    if rebased:
        git.outside_commit("main", {"README.md": b"# Shop\n"})
        git.fetch(path)
        rebase = git.rebase(path, "origin/main", reapply=False)
        assert isinstance(rebase, str), rebase
        carried_tip = rebase
    new_tip = committed(git, path, added, b"# The login drops a word\n")
    base = git.fetched["main"]
    landing = made.landing or Landing()
    assert landing.checked is not None
    round_one = replace(REVIEWED, tip=read_tip, proof=(verdict(FIRST), verdict(SECOND)))
    made = with_landing(
        made,
        reviews=(round_one,),
        based=Based(
            tip=carried_tip,
            base=base,
            before=read_tip,
            carried=rebased,
            reviewed=read_tip if rebased else None,
            at=MOMENT,
        ),
        checked=replace(landing.checked, tip=new_tip, base=base, items_after=()),
        filed=(Filed(finding="r1.1", disposition="item", path=FILED_ITEM),),
    )
    criteria = replace(
        made.task.criteria,
        red=run(ok=True, tip=new_tip),
        failed=Failed(tip=new_tip, at=FAILED_AT),
    )
    record = replace(made, task=replace(made.task, criteria=criteria))
    ports = fake_ports(git, LocalForge(remote=git))
    seen = gather(ports, space, record, READ_AT, fetch=False)
    assert seen.tip == new_tip
    return record, seen


@pytest.mark.parametrize(
    ("added", "rebased", "due"),
    [
        pytest.param(FILED_ITEM, False, review.LATER_RUN, id="items-after-the-review"),
        pytest.param(
            FILED_ITEM, True, review.LATER_RUN, id="items-after-a-clean-rebase"
        ),
        pytest.param(CODE, False, review.STALE, id="code-after-the-review"),
    ],
)
def test_a_later_run_after_the_checks_ran_again_on_lem_s_items_waits_for_the_short_read(
    tmp_path: Path, added: str, due: str, *, rebased: bool
) -> None:
    """Criterion 1: round 1 still covers a tip that only adds the items Lem filed after it,
    also after the checks ran again there, so the short read of the later run is due, and
    its answer makes the request green again. Criterion 2, the last row: a tip that changes
    code after round 1 leaves the review stale, and a review of the change is due."""
    record, seen = after_the_checks_ran_again(tmp_path, added, rebased=rebased)
    covered = due == review.LATER_RUN
    later = record.task.criteria.red if covered else None
    assert review.later_run(record, seen) == later
    assert review.holds(record, seen) == Due(step="read", why=due)
    stale = [] if covered else [("uncovered", "stale")]
    unjudged = [("base-failure", str(one.criterion)) for one in (FIRST, SECOND)]
    keys = [(one.key.kind, one.key.subject) for one in green.found(record, (), seen)]
    assert keys == stale + unjudged
    if not covered:
        return
    read = review.decide(record, seen, said(tip=seen.tip), FACTS)
    assert isinstance(read, Reviewed), read
    after = with_landing(record, reviews=(*reviews_of(record), read))
    assert green.reasons(after, (), seen) == ()


def with_failure(record: Record) -> Record:
    """The record with a run on `TIP` that failed after its review, as the newest failure."""
    criteria = replace(record.task.criteria, failed=Failed(tip=TIP, at=FAILED_AT))
    return replace(record, task=replace(record.task, criteria=criteria))


def test_an_open_pull_request_gets_a_new_round_for_the_short_read_of_a_later_run() -> (
    None
):
    """Criterion 3, step 4, on an open pull request: a run failed on its tip after the proposal,
    and a later run passed before any step of the landing ran. Only a round gives the short
    read of what the later run printed, so a new round is due, and its line says why; once a
    round proposed the tip after the failure, no other is."""
    later = with_failure(with_run(OPENED, run(ok=True)))
    found = phases.due(later, world(now=READ_AT))
    assert found == Due(step="start", why=f"{review.LATER_RUN}: a new round")
    landing = later.landing
    assert landing is not None
    line = begin_cause.cause_of(later, landing, world(now=READ_AT))
    assert line == review.LATER_RUN
    proposed = replace(PROPOSED, at=READ_AT)
    again = with_failure(with_run({**OPENED, "proposed": proposed}, run(ok=True)))
    assert phases.due(again, world(now=READ_AT)).step != "start"
    round_two = with_failure(with_run(PREPARED, run(ok=True)))
    assert phases.due(round_two, world(now=READ_AT)) == Due(
        step="read", why=review.LATER_RUN
    )
    answer = review.decide(round_two, world(now=READ_AT), said(), FACTS)
    assert isinstance(answer, Reviewed), answer
    pending = with_landing(later, reviews=(*reviews_of(later), answer))
    assert review_owed.seen(pending)
    assert "update the pull request" in review_owed.reason(pending)
    renewed = with_landing(again, reviews=(*reviews_of(again), answer))
    assert review_owed.shows_green(renewed)
    assert not review.renewal(renewed)
    assert not review.renewal(renewed, world(now=READ_AT))


# What each test of the run printed on the branch, by the masked digest the run records: as the
# review read it, then with criterion 2's test skipped on the same commits.
READ_OUTPUT = (
    replace(FIRST, branch_digest="a" * 64),
    replace(SECOND, branch_digest="b" * 64),
)
SKIPPED_OUTPUT = (READ_OUTPUT[0], replace(SECOND, branch_digest="c" * 64))
BODY = f"{pr_head.GREEN}\n\nThe rest of the text."


def read_output() -> Reviewed:
    """The review of the change, whose verdicts bind the output it read, by both keys as
    `review.decide` writes them."""
    proof = tuple(
        Proved(
            evidence=green_proof.plain(one),
            output_evidence=green_proof.evidence(one),
            shows=True,
            why="it fails on it",
        )
        for one in READ_OUTPUT
    )
    return replace(REVIEWED, proof=proof)


def silent_read(attempt: int) -> Reviewed:
    """A short read of the new output on `TIP` in the round it started, which no source
    answered."""
    return replace(
        REVIEWED,
        attempt=attempt,
        of="resolution",
        scope="resolution",
        answered=(),
        silent=(Named(name="codex", why="usage limit"),),
        findings=(),
        counts=Counts(),
        to_file=(),
        bar_listed=False,
        later_run=MOMENT,
        at=FAILED_AT,
    )


def steps(record: Record, state: Path) -> str:
    """Compare the live rule with the step of `lem land next SLUG --record`."""
    live = phases.due(record, world(now=READ_AT))
    kept, _ = next_record.stepped(state, record, None)
    assert kept.step == live.step
    return live.step


def carried_run(record: Record) -> Record:
    """The same output after a clean rebase of the reviewed commit onto a new base."""
    before = replace(read_output(), tip=OTHER)
    based = replace(BASED, before=OTHER, reviewed=OTHER, carried=True, at=FAILED_AT)
    landing = record.landing
    assert landing is not None
    prepared = replace(
        Landing(**PREPARED),
        based=based,
        checked=replace(CHECKED, at=FAILED_AT),
        reviews=(before, *landing.reviews[1:]),
    )
    return replace(
        record, task=replace(record.task, status="landing"), landing=prepared
    )


@pytest.mark.parametrize(
    ("printed", "failure", "silent", "owed"),
    [
        pytest.param(READ_OUTPUT, None, 0, False, id="the-output-the-review-read"),
        pytest.param(SKIPPED_OUTPUT, None, 0, True, id="new-output-on-its-own-commits"),
        pytest.param(SKIPPED_OUTPUT, None, 1, True, id="new-output-one-silent-read"),
        pytest.param(
            READ_OUTPUT, None, 1, False, id="old-output-after-one-silent-read"
        ),
        pytest.param(SKIPPED_OUTPUT, None, 2, True, id="new-output-two-silent-reads"),
        pytest.param(
            READ_OUTPUT, Failed(tip=TIP, at=FAILED_AT), 0, True, id="pass-after-failure"
        ),
        pytest.param(
            READ_OUTPUT,
            Failed(tip=TIP, at=FAILED_AT),
            2,
            True,
            id="pass-two-silent-reads",
        ),
        pytest.param(
            READ_OUTPUT,
            Failed(tip=TIP, at=FAILED_AT + timedelta(minutes=30)),
            2,
            True,
            id="another-failure-after-two-silent-reads",
        ),
        pytest.param(
            READ_OUTPUT, Failed(tip=ITEMS, at=FAILED_AT), 0, False, id="another-tip"
        ),
        pytest.param(
            READ_OUTPUT,
            Failed(tip=TIP, at=MOMENT - timedelta(hours=1)),
            0,
            False,
            id="review-after-failure",
        ),
    ],
)
def test_a_later_run_costs_the_proposal_its_green_until_a_review_covers_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    printed: tuple[RedTest, ...],
    failure: Failed | None,
    silent: int,
    *,
    owed: bool,
) -> None:
    """A failure after the review or changed output costs the proposal its green. Two
    unanswered reads end the attempts. Only a review can restore the verdict."""
    red = replace(run(ok=True), tests=printed, at=READ_AT)
    reads = tuple(silent_read(2 + at) for at in range(silent))
    record = with_run({**OPENED, "reviews": (read_output(), *reads)}, red)
    criteria = replace(record.task.criteria, failed=failure)
    record = replace(
        record, task=replace(record.task, criteria=criteria, status="open")
    )
    space = workspace(tmp_path)
    retry = owed and silent < 2
    assert steps(record, space.state) == ("start" if retry else "merge-review")
    carried = carried_run(record)
    assert steps(carried, space.state) == (
        "read" if retry or silent == 1 else "propose"
    )
    panel = panel_verdict(Mock(), Seen(record=record))
    assert panel is not None and panel.text is not None
    assert panel.look == ("you" if owed else "done")
    if silent == 2:
        assert "two review attempts got no answer" in panel.text
    elif owed:
        assert "review" in panel.text
    wait = merging.proposed_wait(Look(record=record), record.landing or Landing())
    assert wait == (merging.RELANDS if retry else "reads")
    ports = Mock()
    context = frame.Context(
        ports=ports,
        workspace=space,
        record=tasks.create(space.state, record),
        world=world(pull=replace(SEEN, body=BODY), now=READ_AT),
    )
    monkeypatch.setattr(checks_judge, "taken", lambda _: TIP)
    monkeypatch.setattr(checks_judge, "begun", lambda *_: None)
    assert checks_judge.criteria_run(context, READ_AT) == (red, TIP)
    edits = [
        (number, pr_head.GREEN in body, review_owed.REASON in body)
        for number, _, body in (
            one.args for one in ports.forge.update_pull.call_args_list
        )
    ]
    assert edits == ([(SEEN.number, False, True)] if owed else [])
    if owed:
        body = ports.forge.update_pull.call_args.args[2]
        again = world(pull=replace(SEEN, body=body), now=READ_AT)
        checks_judge.criteria_run(dataclasses.replace(context, world=again), READ_AT)
        moved = world(pull=replace(SEEN, head=OTHER, body=BODY), now=READ_AT)
        checks_judge.criteria_run(dataclasses.replace(context, world=moved), READ_AT)
        ports.forge.update_pull.assert_called_once()
        assert "The rest of the text." in body


def test_the_record_keeps_the_newest_failed_run_past_a_later_one_that_holds() -> None:
    record = reviewed(failed=False)
    failed = checks_criteria.with_red(
        record, made=run(ok=False), ran=record, now=FAILED_AT
    )
    assert failed.task.criteria.failed == Failed(tip=TIP, at=FAILED_AT)
    later = checks_criteria.with_red(failed, made=run(ok=True), ran=failed, now=READ_AT)
    assert later.task.criteria.failed == Failed(tip=TIP, at=FAILED_AT)
    assert later.task.criteria.red == run(ok=True)


# The forms of the release before (0.4.27): a review whose `of` is one of its two values, and
# the criteria with their run, each with no key this release adds.


class ReviewedBefore(msgspec.Struct, kw_only=True):
    """The keys of a review that the release before requires, with their values."""

    attempt: int
    tip: str
    of: Literal["change", "resolution"]
    scope: Literal["resolution", "whole"]
    floor: Literal["read", "round", "full"]
    kind: Literal["read", "round", "full"]
    proof: tuple[Proved, ...] = ()
    at: datetime


class CriteriaBefore(msgspec.Struct, kw_only=True):
    """The run of the criteria as the release before reads it."""

    red: Red | None = None


def test_the_release_before_reads_the_short_read_and_the_failed_run() -> None:
    record, now = reviewed(failed=True), world(now=READ_AT)
    made = review.decide(record, now, said(), FACTS)
    assert isinstance(made, Reviewed), made
    written = msgspec.json.encode(made)
    old = msgspec.json.decode(written, type=ReviewedBefore)
    assert (old.of, old.scope, old.kind, old.proof) == (
        "resolution",
        "resolution",
        "read",
        made.proof,
    )
    criteria = msgspec.json.encode(record.task.criteria)
    assert msgspec.json.decode(criteria, type=CriteriaBefore).red == run(ok=True)
