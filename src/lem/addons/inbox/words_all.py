"""The take of the owner's words at one look of Lem's board server, over every workspace of the
machine (`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 1 and decision 2).

The look first reads every fresh thread of every workspace (`words_taken.read`), before any word
runs. "busy" and "back" set one state of the machine, so of those it finds in all of them only the
newest runs, and each older one is kept on its task's record and runs nothing: a late "busy" that
a late "back" follows takes no question of today's tasks, whatever the order of the workspaces.
Then each workspace's words run in its own take (`words_taken.took`), a task's own words as
before. What a workspace's take reads and reaches is made when its read starts, so its call of the
Inbox has its own time from there (`door.SECONDS`). A workspace whose bind, read or take fails
gives its fault as its own line, and the words of the others still run.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.addons.inbox import words_taken
from lem.kernel.errors import Fault, Refusal
from lem.model.owner import words

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.addons.inbox.words_ears import Ears
    from lem.records.base import Moment
    from lem.store.places import Workspace

type Lines = tuple[str, ...]
# What a workspace's take reads and reaches, and the threads its read gave; or the line of the
# fault that stopped its bind or its read.
type Read = tuple[Ears, tuple[words_taken.Fresh, ...]] | str
# Each workspace with the call that makes what its take reads and reaches, in the order of the
# machine's board.
type Served = tuple[tuple[Workspace, Callable[[], Ears]], ...]


def guarded[Done](call: Callable[[], Done]) -> Done | str:
    """What `call` gives, or the line of the fault that stopped it."""
    try:
        return call()
    except (Fault, Refusal, OSError) as error:
        return error.why if isinstance(error, Refusal) else str(error)


def older_of(reads: tuple[Read, ...]) -> words_taken.Older:
    """Each "busy" or "back" of the threads `reads` gave but the newest by the moment the
    Inbox took it, by its reply: that newest one."""
    threads = (
        fresh for read in reads if not isinstance(read, str) for fresh in read[1]
    )
    said = [one for fresh in threads for one in fresh.said if one.word in words.MACHINE]
    if not said:
        return {}
    newest = max(said, key=lambda one: one.at)
    return {one.reply: newest for one in said if one.reply != newest.reply}


def bound_read(
    where: Workspace, bind: Callable[[], Ears]
) -> tuple[Ears, tuple[words_taken.Fresh, ...]]:
    """Make what the take of the workspace `where` reads and reaches, now, and read its fresh
    threads."""
    ears = bind()
    return ears, words_taken.read(where, ears)


def read_one(pair: tuple[Workspace, Callable[[], Ears]]) -> Read:
    """Bind one workspace and read its fresh threads, or the line of the fault that stopped
    it."""
    return guarded(partial(bound_read, *pair))


def took_one(
    where: Workspace, read: Read, older: words_taken.Older, now: Moment
) -> Lines:
    """Take the words of one workspace's threads `read`: why each word that waits does, or the
    fault that stopped its bind, its read or its take."""
    if isinstance(read, str):
        return (read,)
    ears, fresh = read
    done = guarded(partial(words_taken.took, where, ears, fresh, older, now))
    return (done,) if isinstance(done, str) else done


def taken_all(served: Served, now: Moment) -> tuple[Lines, ...]:
    """Bind each workspace of `served` and read its fresh threads, then take the words of
    each: why each word that waits does, or the fault that stopped its workspace, by the order
    of `served`."""
    reads = tuple(map(read_one, served))
    older = older_of(reads)
    return tuple(
        took_one(where, read, older, now)
        for (where, _), read in zip(served, reads, strict=True)
    )
