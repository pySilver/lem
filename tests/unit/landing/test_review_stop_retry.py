"""A saved merge call keeps its result, while a new call needs the review stop's answer."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.owner_turns import heard
from fakes.ports import fake_ports
from lem.app.landing import frame, merge
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing import merge as model_merge
from lem.model.landing import phases
from lem.records.landing.merge import Merged
from lem.records.landing.record import StopAnswer
from lem.store import tasks
from unit.landing.merges import BY_OWNER, DONE, INTENT, facing, opened
from unit.landing.test_review_stop import at, attempt, held
from unit.landing.worlds import CHECKED, SEEN, TREE
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import PullSeen
    from lem.records.landing.record import StopWord
    from lem.records.record import Record

RETRY = replace(BY_OWNER, checked=clock.compact(INTENT.at))


def legacy() -> Record:
    """An open request with a lost merge reply and three reviews the prior release kept."""
    return opened(
        intent=INTENT,
        reviews=(attempt(1, 11), attempt(2, 9), attempt(3, 2)),
    )


def context(path: Path, record: Record, pull: PullSeen) -> frame.Context:
    """The record and the forge's answer under the merge lock, with test ports."""
    git = ModelGit.init(path, {})
    base = git.tip(path, "refs/heads/main")
    assert base is not None
    space = workspace(path)
    assert record.landing is not None
    landing = replace(record.landing, checked=replace(CHECKED, base=base))
    stored = tasks.create(space.state, replace(record, landing=landing))
    if pull.state == "merged":
        pull = replace(pull, base_parent=base)
    return frame.Context(
        ports=fake_ports(git, LocalForge(remote=git)),
        workspace=space,
        record=stored,
        world=facing(pull=pull, base=base, base_tree=git.tree(path, base), now=at(5)),
    )


def test_an_unknown_merge_result_does_not_hide_the_review_stop() -> None:
    record = legacy()
    assert phases.due(record, facing()).step == "stop"
    assert phases.due(held(record), facing()).step == "wait"


def test_an_explicit_retry_before_the_stop_answer_keeps_the_old_intent(
    tmp_path: Path,
) -> None:
    look = context(tmp_path, legacy(), SEEN)
    with pytest.raises(Refusal) as error:
        merge.locked(look, RETRY, hear=heard)
    assert error.value.code == "review-stop"
    assert tasks.read(look.workspace.state, look.record.task.slug) == look.record


def test_a_new_call_without_an_intent_also_needs_the_stop_answer() -> None:
    record = legacy()
    assert record.landing is not None
    record = replace(record, landing=replace(record.landing, intent=None))
    found = model_merge.decide(record, facing(), BY_OWNER, TREE)
    assert isinstance(found, Refusal)
    assert found.code == "review-stop"


def test_a_confirmed_merge_can_still_replace_the_intent(tmp_path: Path) -> None:
    look = context(tmp_path, legacy(), DONE)
    assert phases.due(look.record, look.world).step == "merged"
    found = merge.locked(look, RETRY, hear=heard)
    assert isinstance(found, Merged)
    assert (found.by, found.via) == (INTENT.by, INTENT.via)
    saved = tasks.read(look.workspace.state, look.record.task.slug)
    assert saved.landing is not None
    assert saved.landing.merged == found
    assert saved.landing.intent is None


@pytest.mark.parametrize("word", ["repair", "merge"])
def test_a_retry_after_the_stop_answer_clears_the_intent_for_a_new_proposal(
    tmp_path: Path, word: StopWord
) -> None:
    record = legacy()
    assert record.landing is not None
    answer = StopAnswer(round=3, answer=word, at=at(4))
    record = replace(record, landing=replace(record.landing, answers=(answer,)))
    look = context(tmp_path, record, SEEN)
    assert phases.due(look.record, look.world).step == "merge"
    with pytest.raises(Refusal) as error:
        merge.locked(look, RETRY, hear=heard)
    assert error.value.code == "review-answer"
    saved = tasks.read(look.workspace.state, look.record.task.slug)
    assert saved.landing is not None
    assert saved.landing.intent is None
    assert saved.landing.answers == (answer,)
    assert phases.due(saved, look.world).step == "start"
