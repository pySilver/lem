"""The tab Artifacts of a task, `/HOST/WORKSPACE/tasks/SLUG/artifacts`: the map of the few files
a person reads (the request, the criteria or the plan, the report, the proof pictures, the pull
request text and the merge review), then every other file of the task in one fold, "All files",
in the same seven sections in every project and its working files; and the file shown beside the
map, the one the address names (`...artifacts/PATH/`), else on a wide screen the merge review,
the report or the request. The address `...artifacts?files=all` opens the fold."""

from typing import Literal

from lem.board.inputs.parts import Document, Input, Link
from lem.board.inputs.task.cards import Picture
from lem.board.inputs.text import Href, Icon, Plain

# How a file is shown, by its kind.
type Kind = Literal[
    "markdown", "text", "json", "jsonl", "log", "html", "image", "binary"
]


class Doc(Input, frozen=True, kw_only=True):
    """A file's row on the map or in the fold: its id (made from its path), its path and title,
    its icon, its address on the tab, whether it is the one shown, and the records and pictures
    that go with it."""

    id: Plain
    path: Plain
    title: Plain
    icon: Icon
    href: Href
    selected: bool = False
    attached: tuple[Link, ...] = ()


class Section(Input, frozen=True, kw_only=True):
    """A section of the fold (The request, Criteria, The plan, The build, The checks, The
    review, The pull request): its key and name, and its documents."""

    key: Plain
    name: Plain
    docs: tuple[Doc, ...] = ()


class Folder(Input, frozen=True, kw_only=True):
    """A folder of working files (`Pictures`, `Records with no document`, none for those at the
    top): its id and name, whether it is open (the file shown is in it), and its files."""

    id: Plain | None = None
    name: Plain | None = None
    open: bool = False
    docs: tuple[Doc, ...]


class Body(Input, frozen=True, kw_only=True):
    """The file as it is shown: rendered markdown, a JSON value or JSON lines marked up, the
    lines of a log or a text, an HTML page in a sandboxed frame, a picture; the tab that shows a
    record readable; why the board shows no text of it; and where the file is."""

    document: Document | None = None
    text: Plain | None = None
    lines: tuple[Plain, ...] = ()
    frame: Href | None = None
    picture: Picture | None = None
    record: Link | None = None
    said: Plain | None = None
    where: Plain


class Shown(Input, frozen=True, kw_only=True):
    """The file shown: its path, title and kind, its icon, its line (`pr.md · markdown · 1.2 KB
    · changed 08:32`), the address that opens an HTML page alone, and its body."""

    path: Plain
    title: Plain
    kind: Kind
    icon: Icon
    meta: Plain
    alone: Href | None = None
    body: Body


class Artifacts(Input, frozen=True, kw_only=True):
    """The tab: the map's files (`front`), or the line in their place (`Nothing to read yet`);
    the fold "All files" with the count of its files and whether it is open, its sections and
    its working files with their count; the line under the map (`9 documents, read 16:00`); the
    file shown or the words in its place; whether a file is chosen in the address, and whether
    it is an HTML page the whole width shows; and the address of the link "The files" over a
    file shown, back to the map."""

    front: tuple[Doc, ...] = ()
    nothing: Plain | None = None
    count: int = 0
    open: bool = False
    sections: tuple[Section, ...] = ()
    work: tuple[Folder, ...] = ()
    work_count: int = 0
    said: Plain = ""
    problem: bool = False
    shown: Shown | None = None
    empty: Plain | None = None
    chosen: bool = False
    wide: bool = False
    files: Href
