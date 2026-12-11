"""The tab Artifacts of a task: the page of the task that the tab opens on,
`/HOST/WORKSPACE/tasks/SLUG/artifacts` (`Page`, `docs/plans/2026-12-11-artifacts-tab-rethought.md`):
the merge review's verdict with its facts, the request, the criteria, the explainer pages as
cards, and the link to all the files; and the list behind that link, `...artifacts?files=all`,
or a file named, `...artifacts/PATH/`: the task's files on one map, the same seven sections in
every project and its working files, and the file shown."""

from typing import Literal

from lem.board.inputs.explainer import Explainer
from lem.board.inputs.parts import Document, Input, Link
from lem.board.inputs.task.cards import Picture
from lem.board.inputs.text import Href, Icon, Inline, Plain

# How a file is shown, by its kind.
type Kind = Literal[
    "markdown", "text", "json", "jsonl", "log", "html", "image", "binary"
]


class Doc(Input, frozen=True, kw_only=True):
    """A file on the map: its id (made from its path), its path and title, its icon, its
    address on the tab, whether it is the one shown, and the records and pictures that go with
    it."""

    id: Plain
    path: Plain
    title: Plain
    icon: Icon
    href: Href
    selected: bool = False
    attached: tuple[Link, ...] = ()


class Section(Input, frozen=True, kw_only=True):
    """A section of the map (The request, Criteria, The plan, The build, The checks, The review,
    The pull request): its key and name, its documents, and why it has none (`not yet: the lead
    writes it`)."""

    key: Plain
    name: Plain
    docs: tuple[Doc, ...] = ()
    empty: Plain | None = None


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


class Whole(Input, frozen=True, kw_only=True):
    """A document of the page shown whole in the place of its parts: its file name, the link
    that opens it on the list of the task's files, and its whole text as the board shows a text
    file, when the board cannot read it in its parts; or, with no text (a file over the board's
    read limit, or one that does not read), why the page shows none."""

    name: Plain
    link: Link
    text: Plain | None = None
    said: Plain | None = None


class Fact(Input, frozen=True, kw_only=True):
    """A fact of the merge review's strip: its label (`Checks`, `Not yet seen`), or none, and
    its words."""

    label: Plain | None = None
    text: Inline


class Band(Input, frozen=True, kw_only=True):
    """The merge review's verdict at the top of the page: its word (`merge`, `call`), what
    happens or happened in plain words, from the task's record (`You merged it`), or none; the
    review's own first line, the lines under it (`Base: safe. ...`, `Gap: ...`), the strip of
    its facts, the commits that moved on the base, the pull request, and the link that opens the
    whole review on the list."""

    word: Plain
    said: Plain | None = None
    first: Inline
    lines: tuple[Inline, ...] = ()
    facts: tuple[Fact, ...] = ()
    moved: tuple[Inline, ...] = ()
    pull: Link | None = None
    whole: Link


class Request(Input, frozen=True, kw_only=True):
    """What was asked: the owner's words, then the outcome of `task.md` rendered; or `task.md`
    whole when it has no outcome, or the line in the outcome's place (`No task.md yet`)."""

    ask: Plain | None = None
    outcome: Document | None = None
    whole: Whole | None = None
    missing: Plain | None = None


class Expected(Input, frozen=True, kw_only=True):
    """An approved criterion as the task's contract holds it: its number, its sentence, the
    steps of its case, and the mark of one that a change after the approval added or
    changed."""

    number: int
    text: Inline
    case: tuple[Inline, ...] = ()
    mark: Plain | None = None


class Agreed(Input, frozen=True, kw_only=True):
    """The criteria on the page: the approved ones as they stand; with none, the line in their
    place (`No criteria yet`) and the draft of `criteria.md` under it, marked as not approved,
    rendered, or whole when the board has no text of it."""

    criteria: tuple[Expected, ...] = ()
    missing: Plain | None = None
    draft: Document | None = None
    draft_whole: Whole | None = None
    draft_mark: Plain | None = None


class Page(Input, frozen=True, kw_only=True):
    """The page the tab Artifacts opens on: the merge review's band, or the review whole, or
    the line in its place (`No merge review yet`); the request; the criteria; the explainer
    pages as cards, newest first, or the line in their place; and the words of the link to the
    list of all the task's files (`All 153 files`), with their count."""

    band: Band | None = None
    review: Whole | None = None
    no_review: Plain | None = None
    request: Request
    criteria: Agreed
    pages: tuple[Explainer, ...] = ()
    no_pages: Plain | None = None
    files: Plain
    count: int


class Artifacts(Input, frozen=True, kw_only=True):
    """The tab: the task's page, which the tab shows in the place of the map when its address
    names no file and asks for no list; or the map: the sections, the working files and their
    count, the line under the map (`9 documents, read 16:00`, or what did not read), the file
    shown or the words in its place, whether a file is chosen in the address, and whether it is
    an HTML page the whole width shows. The address of the list of all the task's files (`All
    153 files` on the page, `The files` over a file shown), and of the page (the map's way back
    to it)."""

    page: Page | None = None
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
    paged: Href
