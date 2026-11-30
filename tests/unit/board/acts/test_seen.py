"""The owner's "Seen" of what the merge agent merged, from the board (criterion 6): it writes his
Seen and his act from where he pressed it, so the row of Waits for you goes; a second press
writes nothing new, and a task with no careful merge of the merge agent is refused."""

from typing import TYPE_CHECKING

from lem.board.acts import seen
from lem.records.journal.task import OwnerAct
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.board.acts.acts import note_of, read
from unit.owner.merged_tasks import SLUG, landed

if TYPE_CHECKING:
    from unit.board.acts.conftest import Board

SEEN = f"/tasks/{SLUG}/seen"


def test_seen_on_the_board_ends_the_row_once_and_says_so(board: Board) -> None:
    tasks.create(board.state, landed())
    first = note_of(board.post(SEEN, {"in": "waits"}))
    assert (first.state, first.said) == ("done", seen.DONE)
    record = read(board, SLUG)
    assert (record.landing or Landing()).seen is not None
    acts = [(one.act, one.via) for one in record.journal if isinstance(one, OwnerAct)]
    assert acts == [("seen", "local")]
    again = note_of(board.post(SEEN, {}))
    assert (again.state, again.said) == ("done", seen.BEFORE)
    assert read(board, SLUG).landing == record.landing


def test_seen_of_a_task_with_no_careful_merge_of_the_agent_is_refused(
    board: Board,
) -> None:
    plain = landed(careful=False)
    tasks.create(board.state, plain)
    note = note_of(board.post(SEEN, {}))
    assert note.state == "refused"
    assert "has no careful change that the merge agent merged" in note.said
    assert read(board, SLUG).landing == plain.landing
