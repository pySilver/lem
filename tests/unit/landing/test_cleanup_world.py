"""The world of a cleanup (`app/landing/cleanup_world.py`): a task that ended reads this
machine's git alone, with no fetch and no forge, and a checkout with no origin base is a fact
there, not a refusal; a landed task's cleanup reads `gather`."""

from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from msgspec.structs import replace

from lem.app.landing import cleanup_world
from lem.ports.faults import Unanswered
from unit.landing.worlds import BRANCH, MOMENT, TIP, task
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from pathlib import Path

FEATURE = "save-items"
FEATURE_BRANCH = f"feature/{FEATURE}"


@pytest.mark.parametrize("status", ["dropped", "answered"])
def test_an_ended_tasks_cleanup_reads_git_as_last_fetched_and_takes_no_base_as_a_fact(
    tmp_path: Path, status: str
) -> None:
    where = workspace(tmp_path, '[branch]\nbase = "stable"\n')
    ports = Mock()
    ports.git.remote_head.return_value = None
    ports.git.tip.return_value = TIP
    found = cleanup_world.cleanup(ports, where, task(status), MOMENT)
    assert found is not None
    assert (found.rules.base, found.branch, found.base) == ("stable", BRANCH, "")
    assert (found.local, found.local_in_base, found.remote) == (TIP, False, None)
    ports.git.fetch.assert_not_called()
    ports.git.is_ancestor.assert_not_called()
    assert ports.forge.method_calls == []


@pytest.mark.parametrize(
    ("feature", "base"),
    [
        ({"branch": FEATURE_BRANCH}, FEATURE_BRANCH),
        ({"branch": None}, ""),
        (None, ""),
    ],
)
def test_an_ended_parts_cleanup_takes_its_features_branch_by_name_and_fetches_nothing(
    tmp_path: Path, feature: dict[str, object] | None, base: str
) -> None:
    where = workspace(tmp_path, '[branch]\nbase = "stable"\n')
    if feature is not None:
        made(where, FEATURE, **feature)
    dropped = task("dropped")
    dropped = replace(dropped, task=replace(dropped.task, part_of=FEATURE))
    ports = Mock()
    ports.git.remote_head.return_value = None
    ports.git.tip.return_value = TIP
    ports.git.fetch.side_effect = Unanswered("git", "origin cannot be reached")
    found = cleanup_world.cleanup(ports, where, dropped, MOMENT)
    assert found is not None
    assert (found.rules.base, found.base, found.local) == (base, "", TIP)
    ports.git.fetch.assert_not_called()
    assert ports.forge.method_calls == []


def test_a_landed_tasks_cleanup_is_left_to_the_full_world(tmp_path: Path) -> None:
    ports = Mock()
    found = cleanup_world.cleanup(ports, workspace(tmp_path), task("landed"), MOMENT)
    assert found is None
    assert ports.method_calls == []
