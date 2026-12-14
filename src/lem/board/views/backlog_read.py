"""The backlog as the views read it (`board.backlog` on `main`): the items of the backlog folder
and the items the owner's Keep wrote in a review, each with its head, its title and text, and
whether the place in the code it names is still there.

A file that does not read is an item that says so, never a backlog that stops.
"""

from lem.records.base import Frozen, Moment


class Entry(Frozen, frozen=True, kw_only=True):
    """One item: its path from the main checkout's root, its key on the page (the file's stem,
    `-STEM` for an item the owner's Keep wrote),
    its head's `worth`, `where` and `added`, its title and text, why its `where` no longer
    resolves, and why it does not read."""

    path: str
    key: str
    worth: str | None = None
    where: str | None = None
    added_on: str | None = None
    title: str = ""
    text: str = ""
    where_problem: str | None = None
    bad: str | None = None


class Shelved(Frozen, frozen=True, kw_only=True):
    """The read of the backlog: its folder, the items in the order read, the path of each item
    the review's record names as kept (there or not), when, and why it did not read."""

    folder: str
    entries: tuple[Entry, ...] = ()
    kept: tuple[str, ...] = ()
    read: Moment
    problem: str | None = None
