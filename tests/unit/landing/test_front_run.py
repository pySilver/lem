"""The rules of the board server's run of the front of the merge line (`lem land run SLUG
--front`; `docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3):

- a step is taken only by its actor (`fixed.taking`): a session's `lem land run` takes no step of
  the server's run, and the server's run takes no step that is the session's, so that neither
  runs a step of the other's while both look (criteria 7 and 10); after a red run of its checks,
  the server's run takes no further step, so that nothing is pushed (criterion 3);
- the run's end before its proposal writes the stop line of its kind (`front_end.kind_of`): a
  conflict, a changed tree and a red run (also one refused for its criteria, which a recheck
  counts as red) take the task out of the front, and a step it does not
  take, a refusal and a proposal that does not keep its authority give the step to the session
  (criteria 3 to 7);
- the proposal is judged before its page and its push (`front_judge.refusal`): it goes on only
  while it keeps the authority that holds the task's place in the line, and the run's `lem land
  propose` pushes nothing and opens no pull request for one that does not (criterion 6).
"""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import (
    fixed_look,
    fixed_said,
    frame,
    front_end,
    propose_onto,
    propose_seen,
)
from lem.app.landing import propose as land_propose
from lem.kernel.errors import Refusal
from lem.model.criteria import plan
from lem.model.landing import (
    begin,
    checks_red,
    fixed,
    front_judge,
    front_round,
    front_stop,
    polish,
    propose,
)
from lem.model.landing.propose_facts import Facts
from lem.records.journal.landing import CheckEnd
from lem.records.landing.propose import MergeRead, OwnerMerge, Standing
from lem.store import tasks
from unit.landing.front_line import (
    EXPORT,
    GIFT,
    REBASED,
    at,
    authorized,
    checked,
    cleared,
    in_round,
    rebased,
    stopped,
    waiting,
)
from unit.landing.merges import MOVED, MOVED_TREE, moved
from unit.landing.test_autonomous_pull import SLUG, TITLE, pictured, way
from unit.landing.worlds import BRANCH, PREPARED, PROPOSED, READ, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import Verb, World
    from lem.records.base import Moment
    from lem.records.landing.merge import Merger
    from lem.records.record import Record

# The world of the round on the moved base `b2`, its branch rebased into `t2`.
ROUND = world(tip=REBASED, base=MOVED, base_tree=MOVED_TREE)
# What the run reads beside the record in that round: the task at the front, the base, who lands
# and the proof of the same change.
SEEN = front_round.Seen(holder=EXPORT, base=MOVED, land="agent", same=True)


def begun() -> Record:
    """`export-notes`, approved at 10:00, in the round the server's start opened at 10:30."""
    return in_round(authorized(waiting(EXPORT, at(10))), at(10, 30), line=begin.FRONT)


def red(record: Record, when: Moment) -> Record:
    """The record with its checks on the rebased tip ended red at `when`."""
    landing = record.landing
    assert landing is not None
    assert landing.checked is not None
    run = replace(landing.checked, outcome="red")
    end = CheckEnd(at=when, outcome="red", say="a test failed", tip=REBASED)
    return replace(
        record, landing=replace(landing, checked=run), journal=(*record.journal, end)
    )


# Each record of the server's round, the world it is read in, and whether the session's run and
# the server's run take its due step: (session, server).
TAKERS: dict[str, tuple[Record, World, tuple[bool, bool]]] = {
    "the start of the open task at the front": (
        authorized(waiting(EXPORT, at(10))),
        moved(front=EXPORT),
        (False, True),
    ),
    "the checks after the server's rebase": (
        rebased(begun(), at(10, 31)),
        ROUND,
        (False, True),
    ),
    "the review after the checks, which did not carry": (
        checked(rebased(begun(), at(10, 31), carried=False), at(10, 35)),
        ROUND,
        (False, False),
    ),
    "the checks after a stop line of the run": (
        stopped(rebased(begun(), at(10, 31)), front_stop.STEP, REBASED, at(10, 32)),
        ROUND,
        (True, False),
    ),
    "the step after a red run of the checks": (
        red(checked(rebased(begun(), at(10, 31)), at(10, 35)), at(10, 35)),
        ROUND,
        (False, False),
    ),
}


@pytest.mark.parametrize("row", TAKERS)
def test_a_step_of_the_fronts_run_is_taken_only_by_its_actor(row: str) -> None:
    record, now, (session, server) = TAKERS[row]
    seen = front_round.of_world(now) if row.startswith("the start") else SEEN
    found = [fixed.taking(record, now, seen=seen, server=by)[1] for by in (False, True)]
    assert found == [session, server], fixed.taking(record, now, seen=seen)


def look(record: Record, *, held: str | None, same: bool) -> fixed_look.Look:
    """The run's look at `record` in its round: the end of the checks that holds it (`held`),
    and the proof of the same change (`same`)."""
    due = fixed.taking(record, ROUND, seen=SEEN, server=True)[0]
    end = None
    if held is not None:
        end = CheckEnd(at=at(10, 35), outcome="red", say="a test failed", tip=REBASED)
    seen = replace(SEEN, same=same)
    return fixed_look.Look(record=record, due=due, takes=False, held=end, seen=seen)


def refused(step: Verb, code: str) -> fixed_said.StepRefused:
    """The refusal of the step `step` with the code `code`."""
    return fixed_said.StepRefused(step=step, code=code, why="it refused", fix="none")


# Each end of the run before its proposal: the step's refusal, whether a red run holds the task,
# whether git shows the same change, and the stop line it writes.
ENDS: dict[str, tuple[fixed_said.StepRefused | None, str | None, bool, str]] = {
    "the rebase met a conflict": (
        refused("base", "conflict"),
        None,
        True,
        front_stop.CONFLICT,
    ),
    "git's merge of the approved tip is not the rebased tree": (
        None,
        None,
        False,
        front_stop.TREE,
    ),
    "the checks on the new base are red": (None, "red", True, front_stop.RED),
    "the checks step refuses its red run on the new base": (
        refused("checks", "red"),
        "red",
        True,
        front_stop.RED,
    ),
    "the criteria's check on the new base fails": (
        refused("checks", checks_red.CODE),
        None,
        True,
        front_stop.RED,
    ),
    "the new base broke a test of the criteria": (
        refused("checks", polish.BASE_BROKE),
        None,
        True,
        front_stop.RED,
    ),
    "the checks refuse a criterion reworded with no record": (
        refused("checks", plan.CODE),
        None,
        True,
        front_stop.RED,
    ),
    "a step the server does not take": (None, None, True, front_stop.STEP),
    "a step refused": (refused("checks", "setup"), None, True, front_stop.REFUSED),
    "the proposal does not keep the authority": (
        refused("explainer", front_judge.CODE),
        None,
        True,
        front_stop.JUDGED,
    ),
}


@pytest.mark.parametrize("row", ENDS)
def test_each_end_of_the_run_writes_the_stop_line_of_its_kind(row: str) -> None:
    refusal, held, same, line = ENDS[row]
    seen = look(rebased(begun(), at(10, 31)), held=held, same=same)
    assert front_end.kind_of(seen, refusal, contended=False) == line


def test_a_refused_start_writes_its_stop_line_and_the_server_claims_the_task_no_more(
    tmp_path: Path,
) -> None:
    """Criterion 7, a step that refuses: the server's `start` of `export-notes`, open at the
    front on the moved base, is refused (a file nobody committed in its worktree) and writes
    nothing of a round. The run's end writes the stop line `REFUSED` for the proposed tip, so
    the server claims the task no more and the front duty owes its session a wake."""
    space = workspace(tmp_path)
    record = tasks.create(space.state, authorized(waiting(EXPORT, at(10))))
    assert front_round.claims(record, "agent")
    now = moved(front=EXPORT)
    due = fixed.taking(record, now, seen=front_round.of_world(now), server=True)[0]
    end = fixed_look.Look(record=record, due=due, takes=False, held=None)
    driver = fixed_look.Driver(
        workspace=space, slug=EXPORT, pause=fixed_look.Pause(), front=True
    )
    front_end.stopped(driver, end, refused("start", "dirty"))
    after = tasks.read(space.state, EXPORT)
    line = front_stop.newest(after, front_stop.STOPS)
    assert line is not None
    assert (line.line, line.head) == (front_stop.REFUSED, TIP)
    assert not front_round.claims(after, "agent")


def proposal(
    *,
    approval: Standing | None = None,
    owner_merge: OwnerMerge | None = None,
    read: MergeRead | None = None,
    who_acts: Merger = "merger",
) -> propose.Proposal:
    """A proposal of the rebased tip on the moved base: the owner's approval it carries and its
    judgment of his merge, or the merge agent's read it carries, and who merges."""
    proposed = replace(
        PROPOSED,
        tip=REBASED,
        base=MOVED,
        owner_merge=owner_merge,
        merge_review=None if read is None else "carried",
        who_acts=who_acts,
    )
    return propose.Proposal(push=True, proposed=proposed, read=read, approval=approval)


def test_the_proposal_goes_on_only_while_it_keeps_the_runs_authority() -> None:
    """Criterion 6: for the owner's approval, the proposal carries it and his merge stands; for
    the merge agent's clearance, the proposal carries its read that says merge and gives the
    merge to the merge agent. Any other proposal is refused, with nothing pushed."""
    his = waiting(EXPORT, at(10))
    assert his.landing is not None
    approval = his.landing.standing
    stands = OwnerMerge(state="stands", why="the change and its reasons stay")
    ended = OwnerMerge(state="ended", why="a criterion changed")
    kept = proposal(approval=approval, owner_merge=stands, who_acts="owner")
    assert front_judge.refusal(his, "agent", kept) is None
    lost = (
        proposal(approval=None, owner_merge=ended, who_acts="owner"),
        proposal(approval=approval, owner_merge=ended, who_acts="owner"),
    )
    agent = cleared(GIFT, at(10, 5))
    read = replace(READ, tip=REBASED, base=MOVED, carried_from=READ.tip)
    assert front_judge.refusal(agent, "agent", proposal(read=read)) is None
    others = (
        proposal(read=read, who_acts="owner"),
        proposal(read=replace(read, verdict="call")),
        proposal(),
    )
    found = [front_judge.refusal(his, "agent", one) for one in lost]
    found += [front_judge.refusal(agent, "agent", one) for one in others]
    assert [one.code if one else None for one in found] == [front_judge.CODE] * 5


def test_the_runs_propose_pushes_nothing_for_a_proposal_that_does_not_keep_its_authority(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 6, where the run pushes: `lem land propose --front` of a task that holds no
    authority of the merge by now is refused with the code of the judgment, and the forge holds
    no pull request; the same proposal with no `--front` opens one, as today."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    space = workspace(tmp_path)
    record = tasks.create(space.state, way(task(**PREPARED)))
    monkeypatch.setattr(
        propose_seen, "gathered", lambda _context, _notes: Facts(notes="none\n")
    )
    monkeypatch.setattr(propose_onto, "seen", lambda _context: False)
    picture = pictured(tmp_path)
    monkeypatch.setattr(land_propose, "picture_ready", lambda _context: picture)
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=world(remote=TIP, remote_in_tip=True),
    )
    with pytest.raises(Refusal) as refused:
        land_propose.act(context, title=TITLE, notes="notes.md", front=True)
    assert (refused.value.code, len(forge.pulls)) == (front_judge.CODE, 0)
    assert tasks.read(space.state, SLUG).landing == record.landing
    land_propose.act(context, title=TITLE, notes="notes.md")
    assert len(forge.pulls) == 1
