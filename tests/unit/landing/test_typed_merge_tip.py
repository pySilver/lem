"""His typed "merge" of a merge whose question waits in his Inbox (criterion 5 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 3): `lem land next` prints, beside the
step, the tip of the merge question his Inbox holds now, which his typed "merge" passes; while the
Inbox holds no question of the proposed tip it says that the question reaches the Inbox soon, and
a typed merge of the older tip merges nothing."""

from typing import TYPE_CHECKING, Any
from unittest.mock import Mock

import msgspec
from msgspec.structs import replace

from lem.app.landing import frame
from lem.app.landing import next as next_step
from lem.board.views.inbox_read import Delivery, Inbox, Receipt, Saved, Sent
from lem.cli.land import next as next_command
from lem.model.landing import merge, merge_asked, merge_call
from lem.model.landing.world import Rules
from lem.records.landing.merge import Refused
from lem.store import tasks
from unit.landing.merges import BY_OWNER, facing, opened
from unit.landing.worlds import MOMENT, TIP, TREE
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.records.record import Record
    from lem.store.places import Workspace

SLUG = "fix-the-login"
OLDER = "c" * 40
OWNERS = Rules(base="main", land="owner", commands=("true",))
SOON = (
    f"The owner's Inbox does not hold the merge question of {TIP} yet: it reaches the Inbox "
    "soon, and the owner may type “merge” again then."
)


def next_of(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    inbox_tip: str | None,
    record: Record | None = None,
) -> dict[str, Any]:
    """What `lem land next` prints of an open task whose merge waits for the owner (`record`,
    else one with no refusal), with the tip `inbox_tip` of the merge question his Inbox
    holds."""
    where = workspace(tmp_path / "repo")
    made = tasks.create(where.state, record or opened())
    monkeypatch.setattr(frame, "bound", Mock())
    monkeypatch.setattr(next_step, "gather", lambda *_, **__: facing(rules=OWNERS))
    said = next_step.due_now(where.checkout, made.task.slug, inbox_tip)
    printed = msgspec.json.decode(msgspec.json.encode(said))
    assert isinstance(printed, dict)
    return printed


def test_criterion_5_lem_land_next_prints_the_tip_of_the_inbox_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    held = next_of(tmp_path / "held", monkeypatch, TIP)
    assert (held["result"]["step"], held["result"]["inbox_tip"]) == ("merge", TIP)
    assert "say" not in held
    for older in (None, OLDER):
        waits = next_of(tmp_path / str(older), monkeypatch, older)
        assert waits["result"].get("inbox_tip") == older
        assert waits["say"] == SOON


def test_criterion_5_a_typed_merge_of_the_older_tip_merges_nothing() -> None:
    """While the server holds the newer row for its explainer, the Inbox still shows the older
    tip's question; his typed merge passes that tip, and `tip_why` refuses it."""
    typed = replace(BY_OWNER, tip=OLDER)
    why = merge_asked.tip_why(opened(), typed, facing(rules=OWNERS))
    assert why == f"the owner's merge names {OLDER}, and the proposal is {TIP}"
    assert merge_asked.tip_why(opened(), BY_OWNER, facing(rules=OWNERS)) is None


def test_after_githubs_refusal_his_typed_merge_passes_the_refused_proposed_tip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GitHub refused the merge of the proposed tip, so the server sent the refusal as a note
    and holds no merge question of it: his typed "merge" passes that tip, and it merges."""
    refused = Refused(
        tip=TIP, source="github", kind="rule", line="checks", by="owner", at=MOMENT
    )
    record = opened(refused=refused)
    for held in (None, OLDER):
        printed = next_of(tmp_path / str(held), monkeypatch, held, record)
        assert (printed["result"]["step"], printed["result"]["inbox_tip"]) == (
            "merge",
            TIP,
        )
        assert "say" not in printed
    typed = replace(BY_OWNER, tip=printed["result"]["inbox_tip"])
    world = facing(rules=OWNERS)
    assert merge_asked.tip_why(record, typed, world) is None
    assert isinstance(merge.decide(record, world, typed, TREE), merge_call.Merging)


def written(where: Workspace, *sent: tuple[str, str | None]) -> None:
    """The board server's record of the Inbox, with the merge question of each tip and its
    thread (none while the Inbox did not receive it)."""
    entries = tuple(
        Delivery(
            wait=Sent(key=f"merge:{SLUG}", task=SLUG, kind="merge", asks=True, tip=tip),
            sent=Receipt(thread_id=thread) if thread else None,
        )
        for tip, thread in sent
    )
    saved = Saved(door=Inbox(running=True), entries=entries)
    (where.state / "inbox.json").write_bytes(msgspec.json.encode(saved))


def test_the_command_line_reads_the_tip_of_the_merge_question_the_inbox_received(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    assert next_command.inbox_tip(where, SLUG) is None
    written(where, (OLDER, "msg_1"), (TIP, None))
    assert next_command.inbox_tip(where, SLUG) == OLDER
    written(where, (TIP, "msg_1"))
    assert next_command.inbox_tip(where, SLUG) == TIP
