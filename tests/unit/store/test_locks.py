"""C088 of the merged list: a lock of `kernel/locks.py` has one holder. While one thread holds
`held`, a `tried` in another thread gets nothing at once; a holder that ended, whose file is closed
as a process's files close when it dies, leaves the lock free. The case waits on events, never on
the clock."""

import threading
from typing import TYPE_CHECKING

from lem.kernel import locks

if TYPE_CHECKING:
    from pathlib import Path

# A bound on each wait for the other thread, so that a broken lock fails the case instead of
# hanging the run; no assertion rests on it.
BOUND = 30


def test_a_lock_has_one_holder_and_a_holder_that_ended_leaves_it_free(
    tmp_path: Path,
) -> None:
    lock = tmp_path / "task.lock"
    taken, done = threading.Event(), threading.Event()

    def holder() -> None:
        with locks.held(lock):
            taken.set()
            done.wait(BOUND)

    thread = threading.Thread(target=holder)
    thread.start()
    assert taken.wait(BOUND)
    with locks.tried(lock) as stream:
        held_by_other = stream is None
    done.set()
    thread.join(BOUND)

    assert held_by_other
    assert not thread.is_alive()
    with locks.tried(lock) as stream:
        assert stream is not None
