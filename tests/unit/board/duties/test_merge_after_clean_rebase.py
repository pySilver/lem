"""The board server carries out the owner's approval that stands through a clean rebase (his
ruling of 2026-11-25): pull request 118 of 2026-11-30, whose review filed a backlog item after it,
proposed again after origin's base moved once or twice and each run on the rebased tip was green,
is merged by the server as `lem land merge SLUG --by owner --via server --standing`. So is pull
request 192 of 2026-12-03, whose last commit no review read: git's merge of the tip he approved
onto the new base carries his approval and the merge agent's `call` with no fresh read."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import propose_made
from lem.board.duties import merge as duty
from lem.board.duties.memory import Kept
from lem.model.landing import proposal_carry
from lem.store import tasks
from unit.board.duties.test_merge import asking, ended
from unit.board.duties.world import PULL, duty_of
from unit.landing import filed_story, uncovered_story
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = "settings-careful-agent-and-built-file"


def proposed_again(folder: Path, moves: int) -> Record:
    """The task after its new proposal, as `propose` writes it: open, with the read and the
    owner's approval carried to the rebased tip."""
    return written(filed_story.told(folder, moves))


def written(found: filed_story.Proposal) -> Record:
    """The record `propose` writes for the proposal `found`, which kept his approval."""
    assert found.proposed.owner_merge is not None
    assert found.proposed.owner_merge.state == "stands"
    approval = proposal_carry.approval(
        found.record, found.world, found.proposed, onto=found.onto
    )
    assert approval is not None
    record = propose_made.opened(
        found.record, made=found.proposed, pull=PULL, read=found.read, approval=approval
    )
    return replace(record, task=replace(record.task, slug=SLUG))


@pytest.mark.parametrize("moves", [1, 2])
def test_the_server_merges_his_approval_that_stood_through_a_clean_rebase(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, moves: int
) -> None:
    record = proposed_again(tmp_path / "story", moves)
    assert record.landing is not None and record.landing.proposed is not None
    tip = record.landing.proposed.tip
    here = here_of(tmp_path / "shop")
    tasks.create(here.where.state, record)
    asked = asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, MOMENT + timedelta(hours=1), kept))
    ended(kept)
    assert [(one.by, one.via, one.standing, one.tip) for one in asked] == [
        ("owner", "server", True, tip)
    ]


def test_the_server_merges_his_approval_of_a_tip_no_review_covers_after_a_clean_rebase(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = uncovered_story.told(tmp_path / "story")
    # the read of the tip he approved is carried with its verdict: no fresh read is due
    assert found.read is not None
    assert (found.read.verdict, found.read.tip) == ("call", found.proposed.tip)
    record = written(found)
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    assert landing.reads[-1] == found.read
    here = here_of(tmp_path / "shop")
    tasks.create(here.where.state, record)
    asked = asking(monkeypatch)
    kept = Kept()
    duty.tick(duty_of(here, MOMENT + timedelta(hours=1), kept))
    ended(kept)
    assert [(one.by, one.via, one.standing, one.tip) for one in asked] == [
        ("owner", "server", True, landing.proposed.tip)
    ]
