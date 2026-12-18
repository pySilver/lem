"""The owner's answer "merge with the findings filed" to the stop after review rounds that keep
leaving a must-fix (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 5; criteria 7
and 8): `lem land answer SLUG --round N merge` writes one backlog item for each open must-fix of
the round, commits them on the task's branch and pushes it, and only then keeps the answer with
the tip it pushed and the criteria's contract mark; the review's row holds, not green, and
`propose` is due, and the answer grants the owner's approval for no change but the one he
answered. When a step fails, nothing merges: no answer is kept, the stop still holds, and its
hold is written again with the refusal and git's words. Git is the model
(`fakes.git.ModelGit`); the push's refusal on real git is the contract case
`tests/contract/test_stop_merge_push.py`."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.owner_turns import SAID, heard
from fakes.ports import fake_ports
from lem.app.landing import stop_answer, stop_merge
from lem.app.landing.pull_identity import seen
from lem.app.tasks import where as places_of_tasks
from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.decisions import log, marks
from lem.model.landing import (
    checks,
    filing_place,
    green,
    green_review,
    merge_approval_keys,
    phases,
    propose,
    review,
    review_run,
    stop_grant,
    stop_merged,
)
from lem.model.landing import stop_answer as answer_rule
from lem.model.landing.world import Held
from lem.ports.forge_facts import Pull
from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted
from lem.records.landing.propose import ReasonKey
from lem.records.landing.record import Landing, StopAnswer
from lem.records.landing.review import Filed, Finding, Named
from lem.store import tasks
from unit.landing.test_review_stop import (
    FIX,
    SLUG,
    WHY,
    LandingBefore,
    at,
    attempt,
    held,
    pr_242,
)
from unit.landing.worlds import BRANCH, CHECKED, RULES, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app import wiring
    from lem.model.landing.world import PullSeen, World
    from lem.ports.git_facts import GitRefused
    from lem.records.base import Moment, Sha
    from lem.records.landing.propose import Proposed
    from lem.records.record import Record
    from lem.store.places import Workspace

# The two open must-fix of round 3 of PR 242 (reviews/landing-2/review-1.md of
# decision-pages-put-the-decision-first).
GREEN = Finding(
    id="m3.1",
    level="must-fix",
    where="src/lem/model/landing/green.py:changed",
    title="an open change ask does not stop a green pull request",
    what="changed leaves out every change for which owners_change is true",
    against="over",
)
PICTURES = Finding(
    id="m3.2",
    level="must-fix",
    where="src/lem/app/asks/change_ask.py:stored_ask",
    title=(
        "the change ask and the question after his No resolve pictures from the wrong "
        "folder"
    ),
    what="stored.sources resolves each picture against the folder above the task's",
    against="over",
)
GREEN_ITEM = "docs/backlog/an-open-change-ask-does-not-stop-a-green-pull-request.md"
PICTURES_ITEM = (
    "docs/backlog/the-change-ask-and-the-question-after-his-no-resolve-pictures-from-the-"
    "wrong.md"
)
ITEMS = (GREEN_ITEM, PICTURES_ITEM)
MESSAGE = f"docs(backlog): the must-fix of review round 3 of {SLUG}, filed on the owner's merge"
REFUSED = "; the answer merge with the findings filed was refused, and nothing merged: "
CHOSE = (
    "the owner chose to merge with the 2 must-fix of review round 3 open, each filed as a "
    f"backlog item: `{GREEN_ITEM}`, `{PICTURES_ITEM}`"
)
ANSWERED = at(10)
TIP = "1" * 40
AFTER = "2" * 40
LATER = "3" * 40


@dataclass(frozen=True, kw_only=True)
class Landed:
    """The task of PR 242 stopped at round 3 in a workspace, with its worktree on the model."""

    space: Workspace
    tip: str
    record: Record


def stopped(tip: str, must: tuple[Finding, ...] = (GREEN, PICTURES)) -> Record:
    """PR 242 stopped at round 3, a review round that read `tip`, lists `must` and saw no
    defect outside the change."""
    third = replace(
        attempt(3, 2),
        tip=tip,
        must=must,
        kind="round",
        floor="round",
        findings=(),
        to_file=(),
    )
    return held(pr_242(reviews=(third,), checked=replace(CHECKED, tip=tip)))


def landed(
    tmp_path: Path, files: dict[str, bytes] | None = None
) -> tuple[ModelGit, Landed]:
    """A checkout whose `main` is on origin, the task's branch one commit over it in its
    worktree, and the task stopped at round 3 with that commit reviewed."""
    git = ModelGit.init(tmp_path, {"login.py": b"enabled = True\n", **(files or {})})
    space = workspace(tmp_path)
    parent = git.fetched["main"]
    tree = {**git.objects[parent].tree, "login.py": b"enabled = False\n"}
    tip = git.branches[BRANCH] = git.store(tree, (parent,), "fix: the login")
    path = places_of_tasks.worktree(space, SLUG)
    git.worktree_add(space.checkout, path, BRANCH, None)
    (path / ".git").write_text("gitdir: elsewhere\n")
    record = tasks.create(space.state, stopped(tip))
    return git, Landed(space=space, tip=tip, record=record)


def ports_of(git: ModelGit, forge: LocalForge | None = None) -> wiring.Ports:
    """The ports over the model."""
    return fake_ports(git, forge or LocalForge(remote=git))


def facing(monkeypatch: pytest.MonkeyPatch, git: ModelGit, **fields: object) -> None:
    """The world the answer reads: the branch's tip in a clean worktree, origin's base, and
    `fields` over it."""

    def gathered(
        ports: wiring.Ports,
        space: Workspace,
        record: Record,
        now: Moment,
        *,
        fetch: bool,
    ) -> World:
        assert fetch
        found = world(
            base=git.fetched["main"],
            tip=git.branches[BRANCH],
            now=now,
            remote=git.remote.get(BRANCH),
        )
        return replace(found, candidates=pull_of(ports), **fields)

    monkeypatch.setattr(stop_merge, "gather", gathered)
    monkeypatch.setattr(stop_answer.clock, "now", lambda: ANSWERED)


def pull_of(ports: wiring.Ports) -> tuple[PullSeen, ...]:
    """The open pull requests on the branch, as the world names them."""
    forge = ports.forge
    assert isinstance(forge, LocalForge)
    return tuple(seen(pull) for pull in forge.find_pulls(BRANCH, "main"))


def answer(space: Workspace, ports: wiring.Ports) -> Record:
    """The owner's merge answer to round 3, and the record after it."""
    stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    return tasks.read(space.state, SLUG)


def refused_answer(space: Workspace, ports: wiring.Ports) -> Refusal:
    """The owner's merge answer to round 3, refused."""
    with pytest.raises(Refusal) as error:
        stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    return error.value


# ---- criterion 7: the items, the push, the answer ----


def answer_named(fix: str, answers: str) -> None:
    """The refusal's fix names the owner's answer to the stop again, and the proof of his word
    it takes (criterion 17 of
    docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md)."""
    assert f"lem land answer {SLUG} --round 3 {answers}" in fix, fix
    assert "--typed" in fix, fix
    assert "--reply" in fix, fix


def test_criterion_7_each_open_must_fix_is_an_item_committed_and_pushed_before_the_answer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    facing(monkeypatch, git)
    said = stop_answer.run(
        made.space.checkout, SLUG, (3, "merge"), ports_of(git), hear=heard
    )
    after = tasks.read(made.space.state, SLUG)
    landing = after.landing or Landing()
    tip = git.branches[BRANCH]
    commit = git.objects[tip]
    assert (commit.parents, commit.message) == ((made.tip,), MESSAGE)
    added = set(commit.tree) - set(git.objects[made.tip].tree)
    assert added == set(ITEMS)
    assert git.remote[BRANCH] == tip
    assert (landing.pushed, landing.unconfirmed) == (tip, (tip,))
    assert [
        (one.finding, one.disposition, one.path, one.worth) for one in landing.filed
    ] == [
        ("m3.1", "item", GREEN_ITEM, "later"),
        ("m3.2", "item", PICTURES_ITEM, "later"),
    ]
    assert landing.checked is not None
    assert landing.checked.items_after == ITEMS
    # the answer keeps his word for it (`StopAnswer.proof`, task 2 of
    # docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md)
    (kept,) = landing.answers
    assert kept.proof is not None
    assert kept.proof.quote == SAID
    assert replace(kept, proof=None) == StopAnswer(
        round=3,
        answer="merge",
        at=ANSWERED,
        tip=tip,
        contract=contract.mark(after.task),
        review_count=0,
    )
    assert after.task.hold is None
    assert review_run.stop(landing) is None
    entry = after.journal[-1]
    assert isinstance(entry, StateNoted)
    assert entry.line == (
        "the owner answered merge with the findings filed at round 3: its must-fix are "
        f"backlog items, pushed at {tip[:9]}"
    )
    assert said.say == (
        "The owner answered merge with the findings filed at round 3: its 2 must-fix are "
        f"backlog items on {BRANCH}, pushed at {tip[:9]}. lem land next {SLUG} names the "
        "next step. The proposal records whether the owner's answer covers its merge."
    )


def merged_record(tip: str, after: str) -> Record:
    """PR 242 after the owner's merge answer to round 3: the items at `after` over the
    reviewed `tip`, recorded as `lem land answer` records them."""
    record = stopped(tip)
    landing = record.landing or Landing()
    places = (
        Filed(finding="m3.1", disposition="item", path=GREEN_ITEM, worth="later"),
        Filed(finding="m3.2", disposition="item", path=PICTURES_ITEM, worth="later"),
    )
    checked = replace(CHECKED, tip=tip, items_after=ITEMS)
    record = replace(record, landing=replace(landing, filed=places, checked=checked))
    return answer_rule.merged(record, 3, ANSWERED, after)


def after_items(**fields: object) -> World:
    """The world at the commit of the items, which Git proves adds them alone."""
    return world(**{"tip": AFTER, "item_chain": (TIP, AFTER), **fields})


def test_criterion_7_the_review_holds_not_green_and_the_proposal_is_due() -> None:
    record = merged_record(TIP, AFTER)
    found = review.holds(record, after_items())
    assert found == Held(why="the owner chose to merge with 2 must-fix filed")
    assert phases.due(record, after_items()).step == "propose"
    reasons = green.found(record, (), after_items())
    assert [one.text for one in reasons] == [CHOSE]
    newest = (record.landing or Landing()).reviews[-1]
    assert [(one.key.kind, one.key.subject) for one in reasons] == [
        ("must-fix", green_review.identity(newest))
    ]


def a_moved_tip() -> tuple[Record, World]:
    """His answer, and a tip it does not cover."""
    return merged_record(TIP, AFTER), world(tip=LATER)


def a_later_round() -> tuple[Record, World]:
    """His answer, and a round after the one it named."""
    record = merged_record(TIP, AFTER)
    landing = record.landing or Landing()
    later = replace(attempt(11, 1), tip=AFTER)
    reviews = (*landing.reviews, later)
    return replace(record, landing=replace(landing, reviews=reviews)), world(tip=AFTER)


@pytest.mark.parametrize(
    ("made", "unanswered"),
    [
        pytest.param(a_moved_tip, False, id="it-covers-no-longer"),
        pytest.param(a_later_round, True, id="a-later-round-is-not-the-one-it-named"),
    ],
)
def test_the_review_does_not_hold_by_his_answer_once_it_covers_no_longer(
    made: Callable[[], tuple[Record, World]], *, unanswered: bool
) -> None:
    record, now = made()
    assert (stop_merged.merged(record.landing or Landing()) is None) == unanswered
    assert stop_merged.chosen(record, now) is None
    assert phases.due(record, now).step != "propose"
    assert green.found(record, (), now)[0].text != CHOSE


@pytest.mark.parametrize("by_lem", [False, True])
def test_only_the_commit_lem_filed_carries_the_stopped_review(*, by_lem: bool) -> None:
    record = merged_record(TIP, AFTER)
    landing = record.landing or Landing()
    second = replace(landing.archived[-1], findings=(), to_file=())
    checked = landing.checked if by_lem else replace(CHECKED, tip=AFTER)
    record = replace(
        record,
        landing=replace(
            landing,
            archived=landing.archived[:1],
            reviews=(second, *landing.reviews),
            checked=checked,
        ),
    )
    now = after_items() if by_lem else world(tip=AFTER)

    assert isinstance(checks.holds(record, now), Held)
    assert phases.due(record, now).step == ("propose" if by_lem else "read")


def test_his_word_that_he_reviews_this_one_after_his_answer_holds_the_granted_approval() -> (
    None
):
    record = merged_record(TIP, AFTER)
    asked = log.Logged(
        what=marks.REVIEW, chose=marks.REVIEWER, why="I review this one", by="owner"
    )
    record = log.logged(record, asked=asked, now=at(11))
    now = after_items()
    proposed = propose.made(record, now, ())
    standing = stop_grant.granted(record, now, proposed)
    assert standing is not None
    assert (standing.review_seen, standing.review_count) == (None, 0)
    landing = record.landing or Landing()
    opened = replace(
        record, landing=replace(landing, proposed=proposed, standing=standing)
    )
    assert merge_approval_keys.heard(opened) == merge_approval_keys.REVIEWS


# ---- the grant at the proposal ----


def criteria_changed_after_his_answer() -> list[tuple[Record, World, Proposed]]:
    record = merged_record(TIP, AFTER)
    landing = record.landing or Landing()
    kept = replace(landing.answers[-1], contract="another mark")
    record = replace(record, landing=replace(landing, answers=(kept,)))
    now = after_items()
    return [(record, now, propose.made(record, now, ()))]


def a_proposal_with_another_reason() -> list[tuple[Record, World, Proposed]]:
    record = merged_record(TIP, AFTER)
    now = after_items()
    proposed = propose.made(record, now, ())
    other = ReasonKey(kind="unread", subject=None, facts="f")
    more = replace(proposed, reason_keys=(*(proposed.reason_keys or ()), other))
    return [(record, now, more), (record, now, replace(proposed, reason_keys=()))]


def a_repair_answer_or_no_answer() -> list[tuple[Record, World, Proposed]]:
    record = stopped(TIP)
    now = world(tip=TIP)
    repaired = answer_rule.repaired(record, 3, ANSWERED)
    return [
        (record, now, propose.made(record, now, ())),
        (repaired, now, propose.made(repaired, now, ())),
    ]


@pytest.mark.parametrize(
    "made",
    [
        pytest.param(
            criteria_changed_after_his_answer,
            id="criteria-that-changed-after-his-answer",
        ),
        pytest.param(
            a_proposal_with_another_reason, id="a-proposal-with-another-reason"
        ),
        pytest.param(a_repair_answer_or_no_answer, id="a-repair-answer-or-no-answer"),
    ],
)
def test_no_grant_for_another_change_than_the_one_he_answered(
    made: Callable[[], list[tuple[Record, World, Proposed]]],
) -> None:
    for record, now, proposed in made():
        assert stop_grant.granted(record, now, proposed) is None


# ---- criterion 8: nothing merges when a step fails ----


def test_criterion_8_a_refused_push_keeps_no_answer_and_writes_the_hold_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    theirs = git.outside_commit(BRANCH, {"other.py": b"theirs\n"})
    facing(monkeypatch, git)
    error = refused_answer(made.space, ports_of(git))
    assert error.code == "git-refused"
    assert error.why.startswith(
        f"nothing merged, and the stop of {SLUG} at round 3 waits for the owner's answer: "
        f"the answer merge with the findings filed was refused: git refused the push of "
        f"{BRANCH}: "
    )
    answer_named(error.fix, "repair|merge|drop")
    after = tasks.read(made.space.state, SLUG)
    landing = after.landing or Landing()
    assert git.remote[BRANCH] == theirs
    assert landing.answers == ()
    assert landing.pushed is None
    assert review_run.stop(landing) is not None
    hold = after.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why.startswith(f"{WHY}{REFUSED}git refused the push of {BRANCH}: ")
    assert (hold.fix, hold.since) == (FIX, ANSWERED)
    assert phases.due(after, world(tip=git.branches[BRANCH])).step == "wait"
    entry = after.journal[-1]
    assert isinstance(entry, StateNoted)
    assert (entry.hold, entry.line) == ("blocked", hold.why)
    # what it did before the push stays: the commit of the items and their places
    assert git.objects[git.branches[BRANCH]].parents == (made.tip,)
    assert [one.path for one in landing.filed] == list(ITEMS)


def test_criterion_8_a_round_the_release_before_recorded_cannot_be_filed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    record = tasks.read(made.space.state, SLUG)
    landing = record.landing or Landing()
    old = replace(landing.reviews[-1], must=(), review="reviews/review-3.md")
    tasks.update(
        made.space.state,
        SLUG,
        lambda one: replace(one, landing=replace(landing, reviews=(old,))),
        record.revision,
    )
    facing(monkeypatch, git)
    error = refused_answer(made.space, ports_of(git))
    assert error.code == "unlisted"
    assert "reviews/review-3.md" in error.why
    assert "round 3 left 2 must-fix" in error.why
    assert git.branches[BRANCH] == made.tip
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).answers == ()
    hold = after.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why.startswith(f"{WHY}{REFUSED}round 3 left 2 must-fix")


def test_a_pull_request_somebody_else_opened_on_the_branch_is_refused_before_any_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    theirs = Pull(
        number=7,
        url="https://github.com/owner/project/pull/7",
        title="Theirs",
        state="open",
        head=made.tip,
        head_ref=BRANCH,
        base="main",
    )
    forge = LocalForge(remote=git, pulls={7: theirs})
    facing(monkeypatch, git)
    error = refused_answer(made.space, ports_of(git, forge))
    assert error.code == "foreign-pull"
    assert git.branches[BRANCH] == made.tip
    assert BRANCH not in git.remote
    assert (tasks.read(made.space.state, SLUG).landing or Landing()).filed == ()


def test_a_dirty_worktree_is_refused_before_any_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    facing(monkeypatch, git, clean=False)
    error = refused_answer(made.space, ports_of(git))
    assert error.code == "dirty"
    assert f"lem land answer {SLUG} --round 3 merge" in error.fix
    assert git.branches[BRANCH] == made.tip


@pytest.mark.parametrize("on_branch", [None, "another-branch"])
def test_a_worktree_off_the_task_branch_cannot_file_or_push(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on_branch: str | None
) -> None:
    git, made = landed(tmp_path)
    facing(monkeypatch, git)
    worktree = places_of_tasks.worktree(made.space, SLUG)
    head = on_branch or "detached"
    git.branches[head] = made.tip
    git.worktree(worktree).branch = head
    monkeypatch.setattr(ModelGit, "branch_of", lambda _git, _where: on_branch)

    error = refused_answer(made.space, ports_of(git))

    assert error.code == "off-branch"
    assert f"switch {BRANCH}" in error.fix
    assert (git.branches[BRANCH], git.branches[head]) == (made.tip, made.tip)
    assert BRANCH not in git.remote
    assert not (worktree / "docs").exists()
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).filed == ()
    assert (after.landing or Landing()).answers == ()
    assert isinstance(after.task.hold, Blocked)


def test_a_branch_that_lost_the_item_commit_is_neither_pushed_nor_approved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    facing(monkeypatch, git)
    commit = ModelGit.commit

    def moved(
        model: ModelGit, worktree: Path, message: str, paths: tuple[str, ...]
    ) -> Sha | GitRefused:
        written = commit(model, worktree, message, paths)
        model.branches[BRANCH] = made.tip
        return written

    monkeypatch.setattr(ModelGit, "commit", moved)

    error = refused_answer(made.space, ports_of(git))

    assert error.code == "tip"
    assert BRANCH not in git.remote
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).filed == ()
    assert (after.landing or Landing()).answers == ()
    assert isinstance(after.task.hold, Blocked)


def test_merge_refuses_a_code_commit_that_appears_while_filing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    facing(monkeypatch, git)
    commit = ModelGit.commit

    def moved(
        model: ModelGit, worktree: Path, message: str, paths: tuple[str, ...]
    ) -> Sha | GitRefused:
        tree = {
            **model.objects[made.tip].tree,
            "login.py": b"enabled = user.is_active\n",
        }
        model.branches[BRANCH] = model.store(
            tree, (made.tip,), "fix: require an active user"
        )
        return commit(model, worktree, message, paths)

    monkeypatch.setattr(ModelGit, "commit", moved)

    error = refused_answer(made.space, ports_of(git))

    assert error.code == "stale-tip"
    assert BRANCH not in git.remote
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).filed == ()
    assert (after.landing or Landing()).answers == ()
    assert isinstance(after.task.hold, Blocked)


def test_a_protected_branch_is_refused_before_any_write_or_push(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    facing(monkeypatch, git, rules=replace(RULES, protected=(BRANCH,)))
    error = refused_answer(made.space, ports_of(git))
    protected = (
        f"{BRANCH} is in branch.protected of .lem/settings.toml: Lem pushes nothing"
    )
    assert error.code == "protected"
    assert error.why.endswith(f"was refused: {protected}")
    assert git.branches[BRANCH] == made.tip
    assert BRANCH not in git.remote
    worktree = places_of_tasks.worktree(made.space, SLUG)
    assert not (worktree / "docs").exists()
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).answers == ()
    hold = after.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why == f"{WHY}{REFUSED}{protected}"


# ---- the release before ----


def test_criterion_11_the_release_before_reads_past_a_merge_answer_and_finds_each_old_key() -> (
    None
):
    answer = StopAnswer(
        round=3,
        answer="merge",
        at=ANSWERED,
        tip=AFTER,
        contract="c",
        review_seen=ANSWERED,
    )
    made = replace(stopped(TIP).landing or Landing(), answers=(answer,))
    written = msgspec.json.encode(made)
    unanswered = msgspec.json.encode(replace(made, answers=()))
    new = msgspec.json.decode(written, type=dict[str, object])
    old = msgspec.json.decode(unanswered, type=dict[str, object])
    assert set(new) - set(old) == {"answers"}
    assert {key: new[key] for key in old} == old
    before = msgspec.json.decode(written, type=LandingBefore)
    assert before == msgspec.json.decode(unanswered, type=LandingBefore)


# ---- the items of the lowered bars: one for each file (criterion 4 of
# docs/plans/2026-12-11-lowered-bars-listed-by-file.md) ----

DATES = "tests/unit/test_dates.py"
REFUNDS = "tests/unit/test_refunds.py"


def test_the_merge_answer_files_one_item_for_each_file_whose_lowered_bars_do_not_hold() -> (
    None
):
    # the review holds none of three deleted tests in two files; its must-fix name the bar of
    # one file and another defect of the other file, which never stands in for that file's bar
    bars = tuple(
        Named(name=name, what=f"`{test}` deleted", reason="gone", holds=False, why="w")
        for name, test in ((DATES, "test_a"), (DATES, "test_b"), (REFUNDS, "test_c"))
    )
    must = (
        replace(GREEN, where=DATES, title=f"lowered bar in {DATES}"),
        replace(
            PICTURES,
            where=f"{REFUNDS}:test_currency",
            title="test_currency checks the wrong rate",
        ),
    )
    record = stopped(TIP, must)
    landing = record.landing or Landing()
    review_ = replace(landing.reviews[-1], lowered=bars)
    record = replace(record, landing=replace(landing, reviews=(review_,)))
    shelf = filing_place.Shelf(folder="docs/backlog")
    writes = stop_merged.placed(record, review_, shelf, "2026-12-11").writes
    assert sorted(one.defect.where.split(":")[0] for one in writes) == [
        DATES,
        REFUNDS,
        REFUNDS,
    ]
