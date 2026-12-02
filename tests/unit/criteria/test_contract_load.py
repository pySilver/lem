"""The load the owner approved is part of a task's contract: another load moves its mark, so a
proposal made under the old load does not merge, and a contract with no load keeps the mark it had
before the load was kept, byte for byte. The pull request's text and the board's card of the
approval show it, and the board's change of only the load names the load before it."""

import hashlib
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import pr_criteria
from lem.board.views.criteria import approved, change
from lem.model.criteria import contract
from lem.model.decisions.changes import changes_of
from lem.model.landing import merge_asked
from lem.records.criteria import Change
from lem.records.landing.propose import Proposed
from unit.landing.proposals import approval, full, with_landing

if TYPE_CHECKING:
    from lem.records.record import Record

OLD = "40,000 orders a month; an export of one month still ends in a minute."
NEW = "90,000 orders a month; an export of one month still ends in a minute."


def loaded(load: str | None) -> Record:
    """A standard-track task whose one approval keeps `load`."""
    record = full()
    criteria = replace(
        record.task.criteria, approvals=(replace(approval(), load=load),)
    )
    return replace(record, task=replace(record.task, criteria=criteria))


def test_a_contract_with_no_load_keeps_its_mark_byte_for_byte() -> None:
    task = loaded(None).task
    found = changes_of(task)
    assert found.approved is not None
    assert found.expected is not None
    texts = [" ".join(text.split()) for text in found.expected]
    body = msgspec.json.encode([found.approved.size, texts])
    assert contract.mark(task) == hashlib.sha256(body).hexdigest()[:12]


def test_another_load_moves_the_mark_and_the_old_proposal_does_not_merge() -> None:
    before = loaded(OLD)
    marked = contract.mark(before.task)
    assert marked not in {
        contract.mark(loaded(None).task),
        contract.mark(loaded(NEW).task),
    }
    proposed = Proposed(
        tip="a" * 40,
        base="b" * 40,
        contract=marked,
        green=True,
        who_acts="merger",
        at=MOMENT,
    )
    held = with_landing(before, proposed=proposed)
    assert not merge_asked.contract_moved(held)
    moved = replace(held, task=loaded(NEW).task)
    assert merge_asked.contract_moved(moved)


def test_the_pull_request_and_the_board_card_show_the_approved_load() -> None:
    record = loaded(OLD)
    lines = pr_criteria.full(record)[0].lines
    assert lines[-1] == f"The load you approved: {OLD}"
    assert f"the load: {OLD}" in approved.subs_of(record.task.criteria.approvals[-1])
    assert "The load you approved" not in "\n".join(
        pr_criteria.full(loaded(None))[0].lines
    )


def test_the_boards_change_of_only_the_load_names_the_load_before_it() -> None:
    text = f"## Acceptance criteria\n\nSize: full, because x.\n\n1. A rule.\n\n## The load\n\n{OLD}\n"
    only = Change(at=MOMENT, text=text, words="90,000", before="d1")
    said = change.tail_of(only)
    assert OLD in said
    assert "Each changed criterion" not in said
