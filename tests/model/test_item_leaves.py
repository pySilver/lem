"""The decision of the cleanup on the untracked backlog item a task started from
(`model/landing/item_leaves.py`; `docs/plans/2026-12-15-untracked-item-leaves-with-its-task.md`,
task 2, criterion 4): only a landed task removes it, and a dropped or answered task keeps it,
whatever the other facts say.

The facts, read before the cleanup acts: the task's `status`; the `item`'s path as the record
names it; the bytes of `item-at-open.md` in the task directory (`at_open`, None when it holds
none); the bytes at the item's path in the main checkout (`on_disk`, None when no file is
there); whether the path resolves to itself inside the checkout and is no symbolic link
(`itself`); whether git tracks it in the main checkout's index (`tracked`); and the
`backlog_item` of each other task that has not ended (`holders`). `decide` gives `Goes` when the
item goes.
"""

import pytest
from msgspec.structs import replace

from lem.model.landing import item_leaves

ITEM = "docs/backlog/slow-release-tests.md"
BODY = b"# The release tests are slow\n"
# The facts of an item that goes when its task landed: untracked, unchanged since the open, in
# the backlog folder, and held by no other task.
GOES = item_leaves.Facts(
    status="landed",
    item=ITEM,
    at_open=BODY,
    on_disk=BODY,
    itself=True,
    tracked=False,
    holders=(),
)


@pytest.mark.parametrize("status", ["dropped", "answered"])
def test_a_task_that_did_not_land_keeps_its_untracked_item(status: str) -> None:
    assert isinstance(item_leaves.decide(GOES), item_leaves.Goes), (
        "the facts of the case keep the item of a landed task too"
    )
    found = item_leaves.decide(replace(GOES, status=status))
    assert not isinstance(found, item_leaves.Goes), f"a {status} task removes its item"
