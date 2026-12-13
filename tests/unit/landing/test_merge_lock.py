"""The workspace's merge lock (`app/landing/merge_lock.py`, `held`; `merge_mutex.holder_of`): one
holder at a time; a merge that finds it held notes whose merge it waits behind and waits for the
lock (C043).

No thread and no clock: the waiter's blocking take of the lock is seen by a stand-in for
`fcntl.flock`, which lets the first holder go at that moment and then takes the lock for the
waiter."""

import fcntl
from contextlib import ExitStack
from typing import TYPE_CHECKING
from unittest.mock import Mock

from lem.app.landing import merge_lock, merge_mutex
from lem.records.journal.landing import MergeWait
from unit.landing.merges import opened
from unit.landing.worlds import MOMENT

if TYPE_CHECKING:
    from io import TextIOWrapper
    from pathlib import Path

    import pytest


def merging(state: Path, slug: str) -> Mock:
    """The context of the merge of task `slug` in a workspace whose state is `state`; its
    `write` is the mock that takes the journal's note."""
    context = Mock()
    context.workspace.state = state
    context.record.task.slug = slug
    context.world.now = MOMENT
    return context


def test_merge_lock_admits_one_holder_and_the_waiter_waits_behind_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = merge_mutex.folder(tmp_path, "first") / merge_lock.LOCK
    first, second = merging(tmp_path, "first"), merging(tmp_path, "second")
    said: list[str] = []
    taken = fcntl.flock
    holding = ExitStack()

    def flock(stream: TextIOWrapper, how: int) -> None:
        """A blocking take lets the first holder go first; a take that does not wait is
        the real one."""
        if how == fcntl.LOCK_EX:
            said.append(f"waits for the lock, held by {merge_mutex.holder_of(path)}")
            holding.close()
            said.append("the first lets it go")
        taken(stream, how)

    monkeypatch.setattr(fcntl, "flock", flock)
    holding.enter_context(merge_lock.held(first))
    with merge_lock.held(second):
        said.append(f"the waiter holds it, as {merge_mutex.holder_of(path)}")
    assert said == [
        "waits for the lock, held by first",
        "the first lets it go",
        "the waiter holds it, as second",
    ]
    first.write.assert_not_called()
    second.write.assert_called_once()
    journal = second.write.call_args.args[1](opened()).journal
    assert journal[-1] == MergeWait(at=MOMENT, behind="first")
    assert merge_mutex.holder_of(path) is None
