"""The merge duty's one test before the wake of an open task's own step (`board/duties/merge.py`,
`merge_wakes.py`; criteria 1, 2 and 4 of
`docs/plans/2026-12-12-server-wakes-only-for-a-step-that-can-run.md`, task 1).

The duty wakes a task's session with `lem: SLUG refused` once for its proposed tip and origin's
base, and only for a step that the rule of who takes the due step gives its session
(`model/owner/due.py`, `model/landing/taker.py`), that is no rest, and that is free: no hold on
the task, no builder of the task at work, no merge agent started on the tip and the base as it is
now that has not answered, and no turn of its session that runs now.

Each case runs `merge.tick` on a workspace in the test's own folder, on the fakes: origin's base
is the fake git's fetched `main`, each wake is an act of the task's session on record, and a
restart of the server is a new `Kept`.
"""

from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import pytest
from msgspec.structs import replace

from fakes import sessions as on_record
from fakes.git import ModelGit
from fakes.records import MOMENT
from lem.app.sessions import acts, log, opening
from lem.board.duties import merge
from lem.board.duties.memory import Kept
from lem.model.criteria import contract
from lem.model.landing import dispatches, merge_gap, merge_texts
from lem.model.task import span_forms, spans
from lem.ports.harness import Signs, Transcript
from lem.records.holds import Blocked
from lem.records.landing.merge import Refused
from lem.records.landing.propose import GapRound, MergeDispatch, MergeRead, Standing
from lem.records.sessions import SessionLine
from lem.store import tasks
from unit.board.duties.world import duty_of, landing_of, opened
from unit.landing.worlds import CHECKED
from unit.owner.looked import TIP, proposed
from unit.sessions.harness import SigningHarness
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.record import Record

SLUG = "export-notes"
OTHER = "import-notes"
REFUSED = "notes-search"
QUEUED = "notes-tags"
# The moment of the first look; the proposal, the checks and the approvals are at MOMENT, the
# merge agent's reads of the tip at MOMENT + 30 minutes.
NOW = MOMENT + timedelta(hours=1)
# The server looks at each open task every 20 seconds.
LOOK = timedelta(seconds=20)
# The builder at work in the case of criterion 1: the explainer page of the owner's merge.
JOB = span_forms.EXPLAINER_JOB
# The transcript of the task's live session in the cases of criterion 4.
TRANSCRIPT = "export-notes.jsonl"
# The merge agent's reads of the tip, and the start of the gap round after them.
READ_AT = MOMENT + timedelta(minutes=30)
GAP_AT = MOMENT + timedelta(minutes=35)
HOLD = Blocked(
    why="a breaker stopped the task", fix="the owner lifts the hold", since=MOMENT
)

# One wake on record: its why, the tip it was for, and origin's base it was for.
type Woken = tuple[str, str | None, str | None]


class Shop:
    """A workspace with Lem set up on the fakes, origin's commits `a1`, `b2`, `d4` and `e5` of
    `main` (each with a tree of its own), and the server's memory, which a restart drops."""

    def __init__(self, tmp_path: Path, harness: SigningHarness | None = None) -> None:
        self.here: Here = here_of(tmp_path, harness=harness)
        checkout = self.here.where.checkout
        (checkout / ".lem" / "settings.toml").write_text('[branch]\nbase = "main"\n')
        git = self.here.ports.git
        assert isinstance(git, ModelGit)
        self.git = git
        self.commits: dict[str, str] = {}
        parents: tuple[str, ...] = ()
        for name in ("a1", "b2", "d4", "e5"):
            sha = git.store({"notes.md": name.encode()}, parents, name)
            self.commits[name] = sha
            parents = (sha,)
        self.kept = Kept()
        self.now = NOW

    def sha(self, name: str) -> str:
        """The commit `name` of origin's `main`."""
        return self.commits[name]

    def tree(self, name: str) -> str:
        """The tree of the commit `name`."""
        return self.git.tree(self.here.where.checkout, self.sha(name))

    def base(self, name: str) -> None:
        """Origin's base moves to the commit `name`, as the last fetch saw it."""
        self.git.fetched["main"] = self.sha(name)

    def change(self, slug: str, how: Callable[[Record], Record]) -> None:
        """The task's record, changed by `how`."""
        state = self.here.where.state
        revision = tasks.read(state, slug).revision
        tasks.update(state, slug, how, revision)

    def record(self, slug: str = SLUG) -> Record:
        """The task's record as it is now."""
        return tasks.read(self.here.where.state, slug)

    def look(self) -> list[Woken]:
        """One look of the merge duty at the workspace, 20 seconds after the one before, and
        each wake of the task's session on record since the first look."""
        merge.tick(duty_of(self.here, self.now, self.kept))
        self.now += LOOK
        return self.wakes()

    def restart(self) -> None:
        """The server starts again: it keeps nothing of the looks before."""
        self.kept = Kept()

    def wakes(self, slug: str = SLUG) -> list[Woken]:
        """Each wake of the task's session on record, with its why, tip and base."""
        found = log.read(self.here.folder(slug))
        return [
            (act.why, act.head, act.base) for act in found if isinstance(act, acts.Wake)
        ]


def with_task(**fields: object) -> Callable[[Record], Record]:
    """A change of the task's `fields`."""
    return lambda found: replace(found, task=replace(found.task, **fields))


def with_landing(**fields: object) -> Callable[[Record], Record]:
    """A change of the landing's `fields`."""
    return lambda found: replace(found, landing=replace(landing_of(found), **fields))


def approved(found: Record) -> Record:
    """The record with the owner's approval of its proposed tip standing, for the reasons and
    the criteria of the proposal."""
    digest = merge_texts.digest_of(
        merge_texts.reasons_now(found), contract.mark(found.task)
    )
    kept = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=MOMENT)
    return replace(found, landing=replace(landing_of(found), standing=kept))


def his_approval(shop: Shop, slug: str, checked_on: str) -> None:
    """An open task of the owner's merge (a review must-fix), with its checks and its proposal
    on the commit `checked_on`, and his approval standing."""
    base = shop.sha(checked_on)
    made = replace(proposed(green=False, who="owner"), base=base)
    opened(shop.here, slug, proposed=made, checked=replace(CHECKED, tip=TIP, base=base))
    shop.change(slug, approved)


def builder(job: str, moment: datetime) -> Callable[[Record], Record]:
    """The start of the span of the task's builder of `job` at `moment`."""
    given = span_forms.Given(name="builder", edge="start", job=job)
    return lambda found: spans.started(found, given, moment)


def ended(job: str, moment: datetime) -> Callable[[Record], Record]:
    """The end of the open span of the task's builder of `job` at `moment`."""

    def closed(found: Record) -> Record:
        at = spans.open_at(found.task.spans, "builder", job)
        assert at is not None
        return spans.closed(found, at, moment)

    return closed


def test_the_session_is_woken_once_for_its_free_step_on_a_tip_and_base(
    tmp_path: Path,
) -> None:
    """Criterion 1: `export-notes` is open on its tip with the owner's approval standing, its
    checks ran on `a1`, and origin's base is `b2`. While another task's recheck holds the front
    of the merge line, while a hold stands on the task and while a builder of the task works,
    nothing wakes its session; then one wake that the recheck is due, for the tip and `b2`, and
    the look 20 seconds later and the look after a restart send nothing more. The merge duty
    never wakes `notes-search`, whose one wake for its refusal is the conflict duty's, nor
    `notes-tags`, proposed with no read, whose merge agent's read waits while `export-notes`
    holds the front."""
    shop = Shop(tmp_path)
    shop.base("b2")
    his_approval(shop, SLUG, "a1")
    refused_for_the_base(shop)
    his_approval(shop, OTHER, "a1")
    shop.change(OTHER, with_task(status="landing"))
    assert shop.look() == []
    shop.change(OTHER, with_task(status="landed"))
    shop.change(OTHER, with_landing(phase="merged"))
    shop.change(SLUG, with_task(hold=HOLD))
    assert shop.look() == []
    shop.change(SLUG, with_task(hold=None))
    first_proposal(shop, QUEUED)
    shop.change(SLUG, builder(JOB, shop.now))
    assert shop.look() == []
    shop.change(SLUG, ended(JOB, shop.now))
    once = [("refused", TIP, shop.sha("b2"))]
    assert shop.look() == once
    assert shop.look() == once
    shop.restart()
    assert shop.look() == once
    assert shop.wakes(REFUSED) == []
    assert shop.wakes(QUEUED) == []


def refused_for_the_base(shop: Shop) -> None:
    """`notes-search`, whose merge by the merge agent Lem refused because the base moved: its
    session's step is the merge agent's read of the new base, which the conflict duty wakes once
    after the refusal (`conflict.refused`), and the merge duty never."""
    base = shop.sha("a1")
    read = MergeRead(
        tip=TIP, base=base, base_tree=shop.tree("a1"), verdict="merge", at=READ_AT
    )
    refused = Refused(
        tip=TIP,
        source="lem",
        kind="base",
        line="the base moved",
        by="merger",
        at=READ_AT + timedelta(minutes=1),
    )
    opened(
        shop.here,
        REFUSED,
        proposed=replace(proposed(), base=base),
        checked=replace(CHECKED, tip=TIP, base=base),
        reads=(read,),
        refused=refused,
    )


def gap_read(shop: Shop) -> None:
    """`export-notes`, a careful change open on its tip (`c3` of the criterion) with its checks
    on `b2`, whose merge agent's read on `b2` calls with a gap a builder closes, and the gap's
    builder at work on the tip; then origin's base moves to `d4`."""
    base = shop.sha("b2")
    made = replace(proposed(), base=base, careful=True)
    read = MergeRead(
        tip=TIP,
        base=base,
        base_tree=shop.tree("b2"),
        verdict="call",
        why="Verdict: call.",
        gap="a case for an empty note is missing",
        at=READ_AT,
    )
    opened(
        shop.here,
        SLUG,
        proposed=made,
        checked=replace(CHECKED, tip=TIP, base=base),
        reads=(read,),
    )
    made_round = GapRound(tip=TIP, gap=read.gap or "", at=GAP_AT)
    shop.change(SLUG, lambda found: merge_gap.begun(found, gap_round=made_round))
    shop.base("d4")


def a_gap_builder_at_work_then_his_careful_word(shop: Shop) -> None:
    """Criterion 2, its case: while the gap's builder works on the tip, nothing wakes the
    session, after the base moved and after the owner's careful word asked a new round; once
    the builder's span ends, one wake for the tip and `d4`, and no second one."""
    gap_read(shop)
    assert shop.look() == []
    shop.change(SLUG, with_task(owner_careful=shop.now))
    assert shop.look() == []
    shop.change(SLUG, ended(merge_gap.BUILDER, shop.now))
    once = [("refused", TIP, shop.sha("d4"))]
    assert shop.look() == once
    assert shop.look() == once


def a_gap_builder_that_committed_nothing(shop: Shop) -> None:
    """Criterion 2: while the gap's builder works on the tip, nothing wakes the session after
    the base moved; its span ends with no commit and no word of the owner's, so the merge is
    his, and nothing wakes it then either."""
    gap_read(shop)
    assert shop.look() == []
    shop.change(SLUG, ended(merge_gap.BUILDER, shop.now))
    assert shop.look() == []
    assert shop.look() == []


def a_merge_agent_at_work(shop: Shop) -> None:
    """Criterion 2: the merge agent's read of the tip on `b2` said merge, the base moved to
    `d4`, and its session started the merge agent on the tip and `d4`: nothing wakes the session
    while no settled read names that start, a first reply Lem refused among them; a new base,
    `e5`, is a new brief, and gets one wake."""
    base = shop.sha("b2")
    read = MergeRead(
        tip=TIP, base=base, base_tree=shop.tree("b2"), verdict="merge", at=READ_AT
    )
    opened(
        shop.here,
        SLUG,
        proposed=replace(proposed(), base=base),
        checked=replace(CHECKED, tip=TIP, base=base),
        reads=(read,),
    )
    shop.base("d4")
    moved = shop.sha("d4")
    rounded = landing_of(shop.record()).round
    started = MergeDispatch(
        number=1,
        tip=TIP,
        base=moved,
        round=rounded,
        seat="claude/opus:high",
        brief=dispatches.BRIEF.format(TIP, moved, rounded, 1),
        at=shop.now,
    )
    shop.change(SLUG, with_landing(dispatches=(started,)))
    assert shop.look() == []
    refused = MergeRead(
        tip=TIP,
        base=moved,
        base_tree=shop.tree("d4"),
        why="the reply has no verdict line",
        dispatch=1,
        at=shop.now,
    )
    shop.change(SLUG, with_landing(reads=(read, refused)))
    assert shop.look() == []
    shop.base("e5")
    once = [("refused", TIP, shop.sha("e5"))]
    assert shop.look() == once
    assert shop.look() == once


JOBS: dict[str, Callable[[Shop], None]] = {
    "a gap builder, then the owner's careful word": (
        a_gap_builder_at_work_then_his_careful_word
    ),
    "a gap builder that committed nothing": a_gap_builder_that_committed_nothing,
    "a merge agent that has not answered": a_merge_agent_at_work,
}


@pytest.mark.parametrize("story", JOBS.values(), ids=JOBS.keys())
def test_no_wake_while_a_job_of_the_task_runs_on_its_tip(
    story: Callable[[Shop], None], tmp_path: Path
) -> None:
    story(Shop(tmp_path))


def first_proposal(shop: Shop, slug: str = SLUG) -> None:
    """The task `slug` proposed on `a1` with no read of the merge agent yet: its session starts
    the merge agent's read (`merge-review`)."""
    base = shop.sha("a1")
    opened(
        shop.here,
        slug,
        proposed=replace(proposed(), base=base),
        checked=replace(CHECKED, tip=TIP, base=base),
    )


def holders_read(shop: Shop) -> None:
    """`export-notes` holds the front of the merge line with the owner's approval standing on a
    tip with no read carried to it, its checks on origin's base as it is now: its session starts
    the merge agent's read (`merge-review`)."""
    his_approval(shop, SLUG, "b2")


def githubs_refusal_then_his_careful_word(shop: Shop) -> None:
    """GitHub refused the owner's merge of `export-notes` for a rule, then the owner said the
    change is careful: its session starts a new round (`start`)."""
    base = shop.sha("a1")
    refused = Refused(
        tip=TIP,
        source="github",
        kind="rule",
        line="a required status check is expected",
        by="owner",
        at=MOMENT + timedelta(minutes=10),
    )
    opened(
        shop.here,
        SLUG,
        proposed=replace(proposed(green=False, who="owner"), base=base),
        checked=replace(CHECKED, tip=TIP, base=base),
        refused=refused,
    )
    shop.change(SLUG, with_task(owner_careful=MOMENT + timedelta(minutes=20)))


def turning(
    shop: Shop, harness: SigningHarness, turn: Literal["runs", "ended"]
) -> None:
    """The newest turn of the task's live session, as its transcript's signs read."""
    ended_at = None if turn == "runs" else shop.now
    harness.signs_of[TRANSCRIPT] = Signs(sign=shop.now, turn=turn, ended=ended_at)


def live(shop: Shop, harness: SigningHarness) -> None:
    """The task's live session, whose Claude Code session the hook put on record."""
    session = opening.open_session(shop.here, SLUG, "new", None, MOMENT).session
    line = SessionLine(
        at=MOMENT,
        source="startup",
        claude="claude-1",
        transcript=TRANSCRIPT,
        pane=session,
        task=SLUG,
    )
    on_record.append(shop.here.folder(SLUG), line)
    harness.by_task[SLUG] = (Transcript(path=TRANSCRIPT, claude="claude-1"),)


OWN_STEPS: dict[str, Callable[[Shop], None]] = {
    "a first proposal with no read": first_proposal,
    "the read of the task that holds the front": holders_read,
    "GitHub's refusal of his merge, then his careful word": (
        githubs_refusal_then_his_careful_word
    ),
}


@pytest.mark.parametrize("task", OWN_STEPS.values(), ids=OWN_STEPS.keys())
def test_an_open_tasks_own_free_step_gets_one_wake_once_no_turn_runs(
    task: Callable[[Shop], None], tmp_path: Path
) -> None:
    """Criterion 4: after another task merged and origin's base moved from `a1` to `b2`, an
    open task whose next step is its session's and free gets no wake while a turn of its
    session runs, then one wake for its tip and `b2` once the turn ended, and no second one.
    It is the workspace's one open task, so that no other task's read gives its base."""
    harness = SigningHarness()
    shop = Shop(tmp_path, harness)
    task(shop)
    shop.base("b2")
    live(shop, harness)
    turning(shop, harness, "runs")
    assert shop.look() == []
    turning(shop, harness, "ended")
    once = [("refused", TIP, shop.sha("b2"))]
    assert shop.look() == once
    assert shop.look() == once
