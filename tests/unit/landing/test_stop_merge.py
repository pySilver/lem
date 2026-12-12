"""The owner's answer "merge with the findings filed" to the stop after review rounds that keep
leaving a must-fix (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 5; criteria 7
and 8): `lem land answer SLUG --round N merge` writes one backlog item for each open must-fix of
the round, commits them on the task's branch and pushes it, and only then keeps the answer with
the tip it pushed and the criteria's contract mark; the review's row holds, not green, and
`propose` is due, whose approval of the owner's the answer grants for the change he answered.
When a step fails, nothing merges: no answer is kept, the stop still holds, and its hold is
written again with the refusal and git's words. Git is the model (`fakes.git.ModelGit`); the
push's refusal on real git is the contract case `tests/contract/test_stop_merge_push.py`."""

from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.owner_turns import SAID, heard
from fakes.ports import fake_ports
from lem.app.landing import merge_facts, pr_head, stop_answer, stop_merge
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
    merge_approval,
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
from lem.records.landing.propose import MergeRead, ReasonKey
from lem.records.landing.record import Landing, StopAnswer
from lem.records.landing.review import Filed, Finding, Named
from lem.records.work import Plan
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
from unit.landing.worlds import BASE, BRANCH, CHECKED, RULES, TREE, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app import wiring
    from lem.model.landing.world import PullSeen, World
    from lem.ports.git_facts import GitRefused
    from lem.records.base import Moment, Sha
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


def test_criterion_7_each_item_is_in_the_item_format_with_worth_later_and_where_it_was_found(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    facing(monkeypatch, git)
    answer(made.space, ports_of(git))
    text = git.objects[git.branches[BRANCH]].tree[GREEN_ITEM].decode()
    assert text == (
        "---\nworth: later\nwhere: src/lem/model/landing/green.py:changed\n"
        f"added: {ANSWERED.date().isoformat()}\n---\n"
        "# an open change ask does not stop a green pull request\n\n"
        "changed leaves out every change for which owners_change is true\n\n"
        f"A must-fix of the change of task {SLUG}, which review round 3 found "
        f"({at(3).date().isoformat()}); the owner chose to merge the change with it open, "
        "filed as this item.\n"
    )


@pytest.mark.parametrize("second_rejection", [False, True])
def test_merge_files_a_later_item_beside_rejected_items_and_reuses_it_on_retry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    second_rejection: bool,
) -> None:
    rejected = (
        f"---\nworth: no\nwhere: {GREEN.where}\n---\n"
        f"# {GREEN.title}\n\n{GREEN.what}\n\nDecided against: below the bar.\n"
    ).encode()
    longer = GREEN_ITEM.removesuffix(".md") + "-green-changed"
    files = {GREEN_ITEM: rejected}
    if second_rejection:
        files[f"{longer}.md"] = rejected
    path = f"{longer}-2.md" if second_rejection else f"{longer}.md"
    git, made = landed(tmp_path, files)
    git.outside_commit(BRANCH, {"other.py": b"theirs\n"})
    facing(monkeypatch, git)

    assert refused_answer(made.space, ports_of(git)).code == "git-refused"
    commit = git.branches[BRANCH]
    tree = git.objects[commit].tree
    assert {name: tree[name] for name in files} == files
    assert set(tree) - set(git.objects[made.tip].tree) == {path, PICTURES_ITEM}
    assert tree[path].startswith(b"---\nworth: later\n")
    assert (
        f"The same defect as `{GREEN_ITEM}`, now over the bar.".encode() in tree[path]
    )
    waiting = tasks.read(made.space.state, SLUG).landing or Landing()
    assert waiting.answers == ()

    del git.remote[BRANCH]
    after = answer(made.space, ports_of(git))

    landing = after.landing or Landing()
    assert git.branches[BRANCH] == git.remote[BRANCH] == commit
    assert [(one.round, one.answer, one.tip) for one in landing.answers] == [
        (3, "merge", commit)
    ]
    assert [(one.path, one.worth, one.cites) for one in landing.filed] == [
        (path, "later", GREEN_ITEM),
        (PICTURES_ITEM, "later", None),
    ]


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


def test_the_review_does_not_hold_by_his_answer_once_it_covers_no_longer() -> None:
    record = merged_record(TIP, AFTER)
    moved = world(tip=LATER)
    assert stop_merged.chosen(record, moved) is None
    assert phases.due(record, moved).step != "propose"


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


@pytest.mark.parametrize(
    ("plan", "owner_careful", "floor"),
    [(Plan(path="plan.md", tasks=4), None, "round"), (None, ANSWERED, "full")],
)
def test_merge_keeps_an_independent_increase_in_the_review_floor(
    plan: Plan | None, owner_careful: Moment | None, floor: str
) -> None:
    record = merged_record(TIP, AFTER)
    landing = record.landing or Landing()
    single = replace(landing.reviews[-1], floor="read", kind="read")
    checked = replace(
        CHECKED, tip=TIP, inputs=checks.inputs(RULES, plan.path if plan else None)
    )
    record = replace(
        record,
        landing=replace(landing, reviews=(single,), checked=checked),
        task=replace(record.task, plan=plan, owner_careful=owner_careful),
    )
    now = after_items()
    due = phases.due(record, now)
    assert (due.step, due.why) == (
        "read",
        f"it was read, and this change gets {floor} at the least",
    )
    proposed = propose.made(record, now, ())
    assert proposed.reason_keys is not None
    assert any(reason.kind == "uncovered" for reason in proposed.reason_keys)
    assert stop_grant.granted(record, now, proposed) is None


def test_a_later_round_is_not_the_one_his_answer_named() -> None:
    record = merged_record(TIP, AFTER)
    landing = record.landing or Landing()
    later = replace(attempt(11, 1), tip=AFTER)
    record = replace(
        record, landing=replace(landing, reviews=(*landing.reviews, later))
    )
    assert stop_merged.merged(record.landing or Landing()) is None
    assert stop_merged.chosen(record, world(tip=AFTER)) is None
    assert green.found(record, (), world(tip=AFTER))[0].text != CHOSE


# ---- the grant at the proposal ----


def test_criterion_7_the_proposal_of_the_pushed_tip_gets_his_approval_from_the_answer() -> (
    None
):
    record = merged_record(TIP, AFTER)
    now = after_items()
    proposed = propose.made(record, now, ())
    assert (proposed.green, proposed.reasons) == (False, (CHOSE,))
    standing = stop_grant.granted(record, now, proposed)
    assert standing is not None
    assert (standing.tip, standing.by_act, standing.reason_keys) == (
        AFTER,
        "stop-answer",
        proposed.reason_keys,
    )
    landing = record.landing or Landing()
    # his approval stands on the merge agent's read that says merge (`merge_read`)
    read = MergeRead(tip=AFTER, base=BASE, base_tree=TREE, verdict="merge", at=at(20))
    opened = replace(
        record,
        task=replace(record.task, status="open"),
        landing=replace(
            landing,
            phase="open",
            proposed=proposed,
            standing=standing,
            reads=(read,),
        ),
    )
    assert merge_approval.stands(opened, now).standing == standing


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


def test_his_word_before_his_answer_is_the_one_the_granted_approval_saw() -> None:
    record = stopped(TIP)
    record = replace(record, task=replace(record.task, owner_review=at(9)))
    record = answer_rule.merged(record, 3, ANSWERED, AFTER)
    now = after_items()
    standing = stop_grant.granted(record, now, propose.made(record, now, ()))
    assert standing is not None
    assert standing.review_seen == at(9)


def test_the_grant_takes_items_lem_filed_after_the_pushed_tip_as_git_proved() -> None:
    record = merged_record(TIP, AFTER)
    later = after_items(tip=LATER, item_chain=(TIP, AFTER, LATER))
    proposed = propose.made(record, later, ())
    assert stop_grant.granted(record, later, proposed) is not None
    unproven = world(tip=LATER)
    assert (
        stop_grant.granted(record, unproven, propose.made(record, unproven, ())) is None
    )


def test_no_grant_for_criteria_that_changed_after_his_answer() -> None:
    record = merged_record(TIP, AFTER)
    landing = record.landing or Landing()
    kept = replace(landing.answers[-1], contract="another mark")
    record = replace(record, landing=replace(landing, answers=(kept,)))
    now = after_items()
    assert stop_grant.granted(record, now, propose.made(record, now, ())) is None


def test_no_grant_for_a_proposal_with_another_reason() -> None:
    record = merged_record(TIP, AFTER)
    now = after_items()
    proposed = propose.made(record, now, ())
    other = ReasonKey(kind="unread", subject=None, facts="f")
    more = replace(proposed, reason_keys=(*(proposed.reason_keys or ()), other))
    assert stop_grant.granted(record, now, more) is None
    assert stop_grant.granted(record, now, replace(proposed, reason_keys=())) is None


def test_no_grant_from_a_repair_answer_or_with_no_answer() -> None:
    record = stopped(TIP)
    now = world(tip=TIP)
    assert stop_grant.granted(record, now, propose.made(record, now, ())) is None
    repaired = answer_rule.repaired(record, 3, ANSWERED)
    proposed = propose.made(repaired, now, ())
    assert stop_grant.granted(repaired, now, proposed) is None


def test_the_pull_request_names_his_choice_first_among_its_reasons() -> None:
    record = merged_record(TIP, AFTER)
    proposed = replace(
        propose.made(record, after_items(), ()),
        reasons=("the checks did not pass", CHOSE),
    )
    made = propose.Proposal(push=True, proposed=proposed)
    assert pr_head.verdict(made).lines == (
        "**Not green.**",
        "",
        f"- {CHOSE}",
        "- the checks did not pass",
    )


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


def test_criterion_8_a_second_answer_after_a_refused_push_writes_no_item_twice_and_pushes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    git.outside_commit(BRANCH, {"other.py": b"theirs\n"})
    facing(monkeypatch, git)
    refused_answer(made.space, ports_of(git))
    items = git.branches[BRANCH]
    del git.remote[BRANCH]  # the owner removed the commit nobody should have pushed
    later = ANSWERED + timedelta(minutes=5)
    monkeypatch.setattr(stop_answer.clock, "now", lambda: later)
    after = answer(made.space, ports_of(git))
    landing = after.landing or Landing()
    assert git.branches[BRANCH] == items
    assert git.remote[BRANCH] == items
    assert [(one.round, one.answer, one.tip) for one in landing.answers] == [
        (3, "merge", items)
    ]
    assert [one.path for one in landing.filed] == list(ITEMS)
    assert landing.checked is not None
    assert landing.checked.items_after == ITEMS
    assert after.task.hold is None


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


def test_a_commit_hook_s_refusal_leaves_the_items_written_and_names_the_answer_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    git.refused_commit = "the hook wants a ticket number in the message"
    facing(monkeypatch, git)
    error = refused_answer(made.space, ports_of(git))
    assert error.code == "commit"
    assert "the hook wants a ticket number in the message" in error.why
    answer_named(error.fix, "merge")
    worktree = places_of_tasks.worktree(made.space, SLUG)
    assert all((worktree / path).is_file() for path in ITEMS)
    assert git.branches[BRANCH] == made.tip
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).answers == ()
    assert isinstance(after.task.hold, Blocked)


def test_criterion_8_an_item_the_disk_refuses_names_its_finding_and_writes_the_hold_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    worktree = places_of_tasks.worktree(made.space, SLUG)
    # a file where the backlog folder goes: the item cannot be written there
    (worktree / "docs").mkdir()
    (worktree / "docs" / "backlog").write_text("not a folder\n")
    facing(monkeypatch, git)
    error = refused_answer(made.space, ports_of(git))
    unwritten = (
        f'the item {GREEN_ITEM} of the must-fix "{GREEN.title}" could not be written: '
        "File exists"
    )
    assert error.code == "item-write"
    assert unwritten in error.why
    answer_named(error.fix, "repair|merge|drop")
    assert git.branches[BRANCH] == made.tip
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).answers == ()
    hold = after.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why == f"{WHY}{REFUSED}{unwritten}"
    assert hold.since == ANSWERED


def test_a_later_item_the_disk_refuses_leaves_no_earlier_item_in_the_worktree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    worktree = places_of_tasks.worktree(made.space, SLUG)
    # a folder where the second item goes: the first is written, the second cannot be
    (worktree / PICTURES_ITEM).mkdir(parents=True)
    facing(monkeypatch, git)
    error = refused_answer(made.space, ports_of(git))
    assert error.code == "item-write"
    assert f'the item {PICTURES_ITEM} of the must-fix "{PICTURES.title}"' in error.why
    assert not (worktree / GREEN_ITEM).exists()
    assert git.branches[BRANCH] == made.tip
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).filed == ()
    assert isinstance(after.task.hold, Blocked)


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


def test_repair_after_a_refused_push_keeps_the_items_and_drops_their_places(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git, made = landed(tmp_path)
    git.outside_commit(BRANCH, {"other.py": b"theirs\n"})
    facing(monkeypatch, git)
    refused_answer(made.space, ports_of(git))
    said = stop_answer.run(made.space.checkout, SLUG, (3, "repair"), hear=heard)
    after = tasks.read(made.space.state, SLUG)
    assert (after.landing or Landing()).filed == ()
    assert (after.landing or Landing()).answers[-1].kept_paths == ITEMS
    assert said.following is not None
    assert said.following.why is not None
    assert all(path in said.following.why for path in ITEMS)
    assert (said.say or "").endswith(
        f" The items filed for its must-fix stay on the branch ({GREEN_ITEM}, "
        f"{PICTURES_ITEM}): the fix builder removes the item of each must-fix it fixes."
    )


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


def test_the_merge_agent_reads_each_bar_item_the_merge_answer_filed_as_accepted() -> (
    None
):
    # should 1 of the review: the merge agent's list of the must-fix he accepted names the
    # item of a file's lowered bars that no must-fix of the review names, beside its must-fix
    bars = (
        Named(
            name=REFUNDS, what="`test_c` deleted", reason="gone", holds=False, why="w"
        ),
    )
    record = stopped(TIP, (GREEN,))
    landing = record.landing or Landing()
    review_ = replace(landing.reviews[-1], lowered=bars)
    item = f"docs/backlog/lowered-bar-in-{REFUNDS}.md"
    filed = (
        Filed(finding=GREEN.id, disposition="item", path=GREEN_ITEM),
        Filed(finding="b3.1", disposition="item", path=item),
    )
    landing = replace(landing, reviews=(review_,), filed=filed)
    accepted = merge_facts.accepted_of(landing, review_)
    assert [(one.finding, one.where, one.path) for one in accepted] == [
        (GREEN.id, GREEN.where, GREEN_ITEM),
        ("b3.1", REFUNDS, item),
    ]
