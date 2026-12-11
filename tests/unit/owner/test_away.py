"""The away rule (`model/owner/away.py`; `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`,
task 1): the Mac is away after 10 minutes with no key or mouse input (criterion 1), or after its
screen stayed locked for 1 minute, even when the last input came less than 10 minutes before
(criterion 2). Each limit has a case on each side of it."""

from datetime import UTC, datetime, timedelta

import pytest

from lem.model.owner.away import away

# The lock of criterion 2's story: 14:00, read again at 14:01.
LOCK = datetime(2026, 12, 10, 14, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("idle", "expected"),
    [
        (timedelta(minutes=9, seconds=59), False),
        (timedelta(minutes=10), True),
        (timedelta(seconds=612), True),
    ],
)
def test_ten_minutes_with_no_input_is_away(*, idle: timedelta, expected: bool) -> None:
    assert away(idle, None, LOCK) is expected


@pytest.mark.parametrize(
    ("locked_for", "expected"),
    [
        (timedelta(seconds=59), False),
        (timedelta(minutes=1), True),
        (timedelta(minutes=5), True),
    ],
)
def test_a_screen_locked_for_one_minute_is_away_with_recent_input(
    *, locked_for: timedelta, expected: bool
) -> None:
    idle = timedelta(seconds=30)
    assert away(idle, LOCK, LOCK + locked_for) is expected


def test_a_lock_dated_after_the_moment_is_not_away() -> None:
    assert not away(timedelta(seconds=30), LOCK, LOCK - timedelta(minutes=5))
