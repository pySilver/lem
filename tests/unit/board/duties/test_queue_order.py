"""The board gives the turns of one feature's parts in the order of their headings
(`docs/plans/2026-12-12-split-names-what-each-part-needs.md`, task 2, criterion 1, step 4): when
save-endpoint lands, ios-save-button and android-saved-list both get their turn, ios-save-button
first because the feature's `after` holds it first, though its slug sorts after the other's.

The case runs one look of the queue duty on the fake terminal and reads the order of the
sessions it opened."""

from datetime import timedelta
from typing import TYPE_CHECKING

from fakes.records import MOMENT
from lem.board.duties import queue
from unit.board.duties.world import duty_of
from unit.sessions.terminal import with_caller
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from pathlib import Path

FEATURE = "saved-items"
SAVE = "save-endpoint"
IOS = "ios-save-button"
ANDROID = "android-saved-list"


def test_two_parts_freed_by_one_landing_get_their_turns_in_the_order_of_the_headings(
    tmp_path: Path,
) -> None:
    terminal = with_caller()
    here = here_of(tmp_path, terminal)
    made(here, FEATURE, status="queued", after=(SAVE, IOS, ANDROID))
    made(here, SAVE, status="landed", part_of=FEATURE)
    made(here, IOS, status="queued", after=(SAVE,), part_of=FEATURE)
    made(here, ANDROID, status="queued", after=(SAVE,), part_of=FEATURE)
    assert sorted((IOS, ANDROID)) == [ANDROID, IOS]
    queue.tick(duty_of(here, MOMENT + timedelta(minutes=10)))
    assert [one.name for one in terminal.openings] == [IOS, ANDROID]
