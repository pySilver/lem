"""A merge that calls the owner, whose one place is his Inbox (criteria 4 and 5 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 3): the merge review that calls him says
one line with the whole tip it covers and the board's address of the task's thread; `lem land
next` prints, beside the step, the tip of the merge question his Inbox holds now, which his typed
"merge" passes; while the Inbox holds no question of the proposed tip it says that the question
reaches the Inbox soon, and a typed merge of the older tip merges nothing."""

from typing import TYPE_CHECKING, Any
from unittest.mock import Mock

import msgspec
from msgspec.structs import replace

from lem.app.landing import called_line, frame
from lem.app.landing import next as next_step
from lem.board.views.inbox_read import Delivery, Inbox, Receipt, Saved, Sent
from lem.cli.land import next as next_command
from lem.model.landing import merge_asked
from lem.model.landing.world import Due, Rules
from lem.records.landing.propose import MergeRead
from lem.store import tasks
from unit.landing.merges import BY_OWNER, facing, opened
from unit.landing.worlds import MOMENT, TIP
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.store.places import Workspace

SLUG = "fix-the-login"
OLDER = "c" * 40
LINK = f"http://127.0.0.1:4537/studio/shop/inbox/{SLUG}"
OWNERS = Rules(base="main", land="owner", commands=("true",))
READ = MergeRead(tip=TIP, base="b" * 40, base_tree="e" * 40, verdict="merge", at=MOMENT)
SOON = (
    f"The owner's Inbox does not hold the merge question of {TIP} yet: it reaches the Inbox "
    "soon, and the owner may type “merge” again then."
)


def next_of(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, inbox_tip: str | None
) -> dict[str, Any]:
    """What `lem land next` prints of an open task whose merge waits for the owner, with the
    tip `inbox_tip` of the merge question his Inbox holds."""
    where = workspace(tmp_path / "repo")
    made = tasks.create(where.state, opened())
    monkeypatch.setattr(frame, "bound", Mock())
    monkeypatch.setattr(next_step, "gather", lambda *_, **__: facing(rules=OWNERS))
    said = next_step.due_now(where.checkout, made.task.slug, inbox_tip)
    printed = msgspec.json.decode(msgspec.json.encode(said))
    assert isinstance(printed, dict)
    return printed


def test_criterion_4_the_merge_review_that_calls_the_owner_says_its_line_with_its_tip() -> (
    None
):
    owners = Due(step="merge", why="the owner merges it: a careful change", by="owner")
    said = called_line.called(SLUG, LINK, READ, owners)
    assert said == (
        f"The merge of {SLUG} at {TIP} waits for the owner: a careful change. Answer in "
        f"the Inbox ({LINK}), or type your answer here."
    )
    merger = Due(step="merge", why="the merge agent's read says merge", by="merger")
    assert called_line.called(SLUG, LINK, READ, merger) is None
    assert called_line.called(SLUG, LINK, READ, replace(owners, standing=True)) is None
    assert called_line.called(SLUG, LINK, object(), owners) is None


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
