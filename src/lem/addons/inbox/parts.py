"""The parts of a merge message that Lem reads before the send (`shown.py`): each picture of the
task's `media/` folder, its Before and After pairs first, and each file it attaches, each with its
absolute path when it goes, or why it does not (`checked.py`)."""

from lem.records.base import Frozen


class Part(Frozen, frozen=True, kw_only=True):
    """A file of the message, by its path in the task's folder: its absolute path when it goes,
    else why it does not."""

    name: str
    path: str | None = None
    why: str | None = None


class Attached(Frozen, frozen=True, kw_only=True):
    """A file the message attaches, with what it is (the merge agent's review)."""

    what: str
    part: Part


class Pair(Frozen, frozen=True, kw_only=True):
    """A Before and After pair of `media/`, by its name (`media/row`); no before is a view that
    is new."""

    name: str
    after: Part
    before: Part | None = None


class Pictures(Frozen, frozen=True, kw_only=True):
    """The pictures of `media/`: the pairs first, by their names, then the others."""

    pairs: tuple[Pair, ...] = ()
    others: tuple[Part, ...] = ()
