"""Which task takes `lem task sync` (`model/task/sync.py`): a feature that waits `queued` on its
branch, and no other; the subject of the sync's merge commit; and what the sync does when git
refuses its push (`app/tasks/sync_push.py`)."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from fakes.records import record
from lem.app.tasks import sync_checks, sync_push, sync_tip
from lem.kernel.errors import Refusal
from lem.model.task import sync
from lem.model.task.sync_stops import Place
from lem.ports.git_facts import LEASE, GitRefused

if TYPE_CHECKING:
    from pathlib import Path

FEATURE = "save-items"
BEFORE = "a" * 40
MERGE = "b" * 40


def test_a_feature_queued_on_its_branch_takes_a_sync() -> None:
    feature = record(FEATURE, branch="feature/save-items").task
    part = record("save-endpoint", part_of=FEATURE).task
    assert sync.named(FEATURE, (feature, part))
    assert sync.refused(feature, feature=True) is None


@pytest.mark.parametrize(
    ("fields", "feature", "words"),
    [
        pytest.param({}, False, "no task names it", id="no-part"),
        pytest.param({"status": "building"}, True, "is building", id="its-end"),
        pytest.param({"branch": None}, True, "has no branch", id="no-branch"),
    ],
)
def test_a_task_that_is_no_waiting_feature_is_refused(
    fields: dict[str, object], *, feature: bool, words: str
) -> None:
    task = record(FEATURE, **{"branch": "feature/save-items", **fields}).task
    refused = sync.refused(task, feature=feature)
    assert refused is not None
    assert (refused.code, words in refused.why) == ("feature", True)


def test_no_part_names_a_task_of_its_own() -> None:
    alone = record(FEATURE).task
    other = record("other", part_of="another-feature").task
    assert not sync.named(FEATURE, (alone, other))


def test_the_merge_subject_names_the_base_and_the_branch() -> None:
    assert sync.message("main", "feature/x") == "Merge origin/main into feature/x"


def test_a_push_a_hook_refuses_in_words_that_begin_as_the_lease_does_stops_the_sync(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    place = Place(
        slug=FEATURE, branch="feature/save-items", base="main", worktree=tmp_path
    )
    found = sync_push.Synced(
        task=FEATURE,
        branch=place.branch,
        base="main",
        base_commit=BEFORE,
        before=BEFORE,
        head=MERGE,
        merge=MERGE,
    )
    taken_back: list[object] = []
    monkeypatch.setattr(sync_checks, "checked", lambda _: ())
    monkeypatch.setattr(sync_tip, "undone", lambda *given: taken_back.append(given))
    said = "stale information: regenerate metadata / error: failed to push some refs"
    assert said.startswith(LEASE)
    monkeypatch.setattr(sync_push, "pushed", lambda *_: GitRefused(said=said))
    with pytest.raises(Refusal) as refused:
        sync_push.published(Mock(place=place), found, BEFORE)
    assert (refused.value.code, said in refused.value.why) == ("git", True)
    assert not taken_back
    lease = GitRefused(said=f"{LEASE}: moved", lease=True)
    monkeypatch.setattr(sync_push, "pushed", lambda *_: lease)
    assert sync_push.published(Mock(place=place), found, BEFORE) is None
    assert len(taken_back) == 1
