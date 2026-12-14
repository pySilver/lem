"""The parts of a task's files on the tab Artifacts: a file, a document with what hangs on it,
a section, a folder of working files, the fold "All files" whole, and the map with that fold."""

from lem.board.inputs.task.artifacts import Kind
from lem.board.views.artifacts.spots import Spot
from lem.records.base import Frozen


class Entry(Frozen, frozen=True, kw_only=True):
    """A file of the task: its path, its place, its kind, whether it comes first in its
    section (the plan), and the word of its link when it hangs on a document, or of its row on
    the map (`front.py`)."""

    path: str
    spot: Spot
    kind: Kind
    first: bool = False
    label: str | None = None


class Hung(Frozen, frozen=True, kw_only=True):
    """A document and what hangs on it."""

    doc: Entry
    attached: tuple[Entry, ...] = ()


class Shelf(Frozen, frozen=True, kw_only=True):
    """A section of the fold "All files": its key, its name, its documents."""

    key: str
    name: str
    docs: tuple[Hung, ...] = ()


class Pile(Frozen, frozen=True, kw_only=True):
    """The working files of one folder; none for those at the top."""

    folder: str | None = None
    files: tuple[Entry, ...] = ()


class Map(Frozen, frozen=True, kw_only=True):
    """The fold "All files": its sections, its working files by folder, the number of
    documents and of working files."""

    sections: tuple[Shelf, ...]
    work: tuple[Pile, ...] = ()
    count: int = 0
    work_count: int = 0


class Laid(Frozen, frozen=True, kw_only=True):
    """The files of the tab: each file of the map with what hangs on it, the files of the
    fold "All files", and that fold."""

    front: tuple[Hung, ...]
    rest: tuple[Entry, ...]
    fold: Map
