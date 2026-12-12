"""What the forge reports after a merge call, as `lem land merged` and a second `lem land merge`
read it (`model/landing/reconcile.py`, `reconcile_queue.queued`; `merge_step.allowed`;
`board/duties/merge.py`, `merger_of`): a merge reported into another base keeps the task open
with `target` and makes no cleanup due (C041); a queue's receipt keeps the task open, refuses a
second merge as not due, names no merger for the server and refuses `merged` with `queued`, until
the forge reports the merge, which `merged` records, and the cleanup is due (C042).

The cases run the app on a workspace in the case's folder, `ModelGit` and `LocalForge`
(`wiring.bound` replaced, `test_merge_authority.shop_of`)."""

from typing import TYPE_CHECKING

import pytest

from lem.app.landing import merge, merge_world, merged
from lem.app.landing import next as landing_next
from lem.app.owner import forge
from lem.app.tasks import where
from lem.board.duties import merge as duty
from lem.kernel.errors import Refusal
from lem.model.landing.merge_asked import Asked
from lem.records.landing.record import Landing
from unit.landing.export_notes import SLUG
from unit.landing.merges import SUBJECT
from unit.landing.test_merge_authority import TEAM, shop_of

if TYPE_CHECKING:
    from pathlib import Path

MERGER = Asked(by="merger", via="session", subject=SUBJECT)


def test_reconcile_a_merge_into_another_base_keeps_the_task_open_and_cleans_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shop = shop_of(tmp_path, monkeypatch, TEAM.format(land="agent"), None)
    branch = where.branch(shop.record)
    tip = shop.git.head_of(branch)
    shop.git.remote["release"] = shop.git.remote["main"]
    shop.forge.retarget(1, "release")
    shop.forge.outside_merge(1)
    with pytest.raises(Refusal) as refused:
        merged.run(shop.space.checkout, SLUG)
    assert refused.value.code == "target"
    record = shop.record
    landing = record.landing or Landing()
    assert (record.task.status, landing.merged) == ("open", None)
    assert landing_next.due_of(shop.space, record).step != "clean"
    assert shop.git.head_of(branch) == tip
    assert where.worktree(shop.space, SLUG).is_dir()


def test_reconcile_a_queue_receipt_keeps_the_task_until_the_forge_reports_the_merge(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shop = shop_of(tmp_path, monkeypatch, TEAM.format(land="agent"), None)
    monkeypatch.setattr(merge_world, "base_checkout", lambda context: None)
    shop.forge.queue = True
    checkout = shop.space.checkout
    merge.run(checkout, SLUG, MERGER)
    assert (shop.record.landing or Landing()).accepted is not None
    assert landing_next.due_of(shop.space, shop.record).step == "merged"
    with pytest.raises(Refusal) as again:
        merge.run(checkout, SLUG, MERGER)
    assert again.value.code == "not-due"
    assert duty.merger_of(shop.record, forge.Look(), ()) is None
    with pytest.raises(Refusal) as waiting:
        merged.run(checkout, SLUG)
    assert (waiting.value.code, shop.record.task.status) == ("queued", "open")
    shop.forge.settle(1)
    merged.run(checkout, SLUG)
    landing = shop.record.landing or Landing()
    assert (landing.merged is not None, landing.accepted) == (True, None)
    assert shop.record.task.status == "landed"
    assert landing_next.due_of(shop.space, shop.record).step == "clean"
    assert len(shop.forge.merge_calls) == 1
