"""A pull request that GitHub shows behind its base, which a rule of the base branch does not
let merge (`moved_base.behind`, `phases.pending`, `base.moved`, `behind_kept.behind`): the open
phase takes a new round before any merge is tried, the round goes onto the newest base whatever
run covers the tip, and GitHub's refusal of a merge for it keeps no refusal and keeps the owner's
own word as his approval (ladder decision 6, the ruling of 2026-11-25). GitHub's refusal of the
merge agent's merge for a conflict, kept for the tip, takes a conflict round onto the newest base
the same way (`conflict_kept.py`, `moved_base.strict`)."""

from datetime import UTC, datetime

from msgspec.structs import replace

from lem.model.landing import (
    base,
    begin,
    checks,
    checks_next,
    merge,
    merge_approval,
    moved_base,
    phases,
    start,
)
from lem.model.landing.behind_kept import behind
from lem.model.landing.merge_asked import Asked
from lem.model.landing.merge_texts import digest_of
from lem.model.landing.world import Due, Held
from lem.records.journal.merge import LandAgain
from lem.records.journal.task import StateNoted
from lem.records.landing.merge import Refused
from lem.records.landing.propose import Standing
from lem.records.landing.start import Started
from unit.landing.merges import INTENT, code_of, facing, moved, opened
from unit.landing.worlds import (
    MOMENT,
    OTHER,
    PREPARED,
    PROPOSED,
    PULL,
    SEEN,
    TIP,
    TREE,
    task,
)

BEHIND = replace(SEEN, behind=True)
# The moment GitHub refused the merge, after the approval of `EARLIER`.
LATER = datetime(2026, 11, 30, 19, 9, tzinfo=UTC)
OWNERS = Asked(by="owner", via="board", tip=TIP)
MERGERS = Asked(by="merger", via="server")
SERVERS = Asked(by="owner", via="server", standing=True)
# GitHub's refusal of the merge agent's merge of the proposed tip for a conflict.
CONFLICT = Refused(
    tip=TIP,
    source="github",
    kind="base",
    line="Pull Request has merge conflicts",
    by="merger",
    at=MOMENT,
)
EARLIER = Standing(
    tip=TIP,
    reasons_digest=digest_of(PROPOSED.reasons, PROPOSED.contract),
    by_act="session",
    at=MOMENT,
)


def test_an_open_pull_request_behind_its_base_takes_a_new_round_before_any_merge() -> (
    None
):
    record = opened()
    assert phases.due(record, facing()).step == "merge"
    assert phases.due(record, moved()).step == "merge-review"
    assert phases.due(record, moved(pull=BEHIND, base_in_tip=False)) == Due(
        step="start", why=f"{moved_base.BEHIND}: a new round"
    )


def test_a_tip_that_holds_the_base_waits_for_its_push_and_takes_no_round() -> None:
    assert phases.due(opened(), facing(pull=BEHIND)).step == "merge"


def test_githubs_conflict_kept_for_the_tip_takes_a_new_round_onto_the_base() -> None:
    record = opened(refused=CONFLICT)
    seen = facing(pull=replace(SEEN, behind=False))
    assert phases.due(record, seen) == Due(
        step="start",
        why="GitHub refused the merge of this tip: Pull Request has merge conflicts: a new "
        "round onto the base",
    )
    assert code_of(merge.decide(record, seen, MERGERS, TREE)) == "github"
    started = start.decide(record, seen, start.Facts(), conflicting=False)
    assert isinstance(started, Started)
    assert started.conflicting
    journal = begin.begun(record, started, seen).journal
    assert journal[-2:] == (
        LandAgain(at=MOMENT, round=2, relands=1, conflicting=True),
        StateNoted(
            at=MOMENT,
            status="landing",
            line="the forge calls the pull request conflicting: the branch goes onto the "
            "base",
        ),
    )


def test_the_conflict_round_goes_onto_the_newest_base_whatever_run_covers_the_tip() -> (
    None
):
    record = opened(refused=CONFLICT)
    started = start.decide(record, facing(), start.Facts(), conflicting=False)
    assert isinstance(started, Started)
    preparing = begin.begun(record, started, facing())
    lagging = moved(pull=replace(SEEN, behind=False), base_in_tip=False)
    assert not lagging.base_conflict
    assert isinstance(checks.holds(task(**PREPARED), lagging), Held)
    why = (
        "the branch is not on origin's base as it is now: GitHub called the pull request "
        "conflicting, and its run is on origin's base as it is now"
    )
    assert base.holds(preparing, lagging) == Due(step="base", why=why)
    assert phases.due(preparing, lagging) == Due(step="base", why=why)
    assert base.holds(preparing, facing()) == Held(why="the branch is on origin's base")


def test_lems_own_refusal_for_a_moved_base_still_takes_a_fresh_read() -> None:
    own = Refused(
        tip=TIP,
        source="lem",
        kind="base",
        line="the base moved after the checks ran",
        by="merger",
        at=MOMENT,
    )
    assert phases.due(opened(refused=own), moved()) == Due(
        step="merge-review",
        why="no read of the merge agent covers this tip on origin's base as it is now",
    )


def test_githubs_other_refusals_and_its_refusal_of_the_owners_merge_keep_their_step() -> (
    None
):
    seen = facing(pull=replace(SEEN, behind=False))
    rule = replace(CONFLICT, kind="rule", line="Required status check is expected")
    assert phases.due(opened(refused=rule), seen) == Due(
        step="merge",
        why="GitHub refused the merge of this tip: Required status check is expected; the "
        "owner's word merges it",
        by="owner",
    )
    owners = opened(refused=replace(CONFLICT, by="owner"))
    assert phases.due(owners, seen) == Due(
        step="merge", why="the merge agent's read says merge", by="merger"
    )
    assert phases.due(owners, moved()) == Due(
        step="merge-review",
        why="no read of the merge agent covers this tip on origin's base as it is now",
    )


def test_the_new_round_goes_onto_the_newest_base_whatever_run_covers_the_tip() -> None:
    record = task(**{**PREPARED, "pull": PULL, "pushed": TIP})
    stays = moved(pull=SEEN, base_in_tip=False)
    assert base.holds(record, stays) == Held(why=base.STAYS)
    assert phases.due(record, stays).step == "propose"
    lagging = moved(pull=BEHIND, base_in_tip=False)
    why = f"{base.OFF}: {moved_base.BEHIND}"
    assert base.holds(record, lagging) == Due(step="base", why=why)
    assert phases.due(record, lagging).step == "base"
    on_it = moved(pull=BEHIND, base_in_tip=True, tip=OTHER)
    assert moved_base.behind(on_it) is None


def test_the_line_after_a_green_run_says_the_branch_goes_onto_the_base_for_github() -> (
    None
):
    due = Due(step="base", why=f"{base.OFF}: {moved_base.BEHIND}")
    after = checks_next.After(due=due, base="a" * 40)
    assert checks_next.line("fix-the-login", after) == (
        "fix-the-login: the checks passed; origin's base moved to aaaaaaaaa, and GitHub "
        "shows the pull request behind origin's base, which a rule of the base branch does "
        "not let merge: the task goes onto it and the checks run again, nothing for you"
    )
    start = Due(step="start", why=f"{moved_base.BEHIND}: a new round")
    said = checks_next.line(
        "fix-the-login", checks_next.After(due=start, base="a" * 40)
    )
    assert said == (
        "fix-the-login: the checks passed; a new round starts, as GitHub shows the pull "
        "request behind origin's base, which a rule of the base branch does not let merge, "
        "nothing for you"
    )


def test_githubs_refusal_of_his_own_word_as_behind_keeps_his_approval_and_no_refusal() -> (
    None
):
    kept = Refused(
        tip=TIP, source="github", kind="rule", line="checks", by="merger", at=MOMENT
    )
    record = opened(intent=INTENT, refused=kept)
    landing = behind(record, OWNERS, LATER)
    assert (landing.intent, landing.refused) == (None, None)
    assert landing.standing == Standing(
        tip=TIP, reasons_digest=EARLIER.reasons_digest, by_act="board", at=LATER
    )
    stood = replace(record, landing=landing)
    assert merge_approval.stands(stood).standing == landing.standing
    assert phases.due(stood, moved(pull=BEHIND, base_in_tip=False)).step == "start"


def test_githubs_refusal_as_behind_keeps_nothing_for_another_merge() -> None:
    other = Refused(
        tip=OTHER, source="lem", kind="rule", line="red", by="owner", at=MOMENT
    )
    record = opened(intent=INTENT, refused=other)
    for asked in (MERGERS, SERVERS):
        landing = behind(record, asked, LATER)
        assert (landing.intent, landing.refused, landing.standing) == (
            None,
            other,
            None,
        )
    standing = opened(intent=INTENT, standing=EARLIER)
    assert behind(standing, OWNERS, LATER).standing == EARLIER
