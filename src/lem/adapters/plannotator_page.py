"""One page's files and its command line.

Each page gets a folder of its own, `NAME-N` in the folder the caller names: the document, the
ready file, the program's output (`answer.json`, whose last line is the decision)
and its errors. Plannotator keys an annotate page's history by its file's path, so no two pages
share one (the plan's decision 4).
"""

import itertools
import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.plannotator_run import PROGRAM
from lem.kernel.errors import Fault

if TYPE_CHECKING:
    from lem.ports.plannotator import PageFile

NAME = re.compile(r"[a-z0-9][a-z0-9-]*")
# The first line of a document for an annotate page: a `# ` heading with a word.
HEADING = re.compile(r"# \S")
# An annotate page that holds its program until the owner's decision, which it prints as JSON.
GATED = ("--gate", "--json")


@dataclass(frozen=True, kw_only=True)
class PageFiles:
    """The files of one page, all in its own folder, and the documents it shows before its
    own, where they are."""

    document: Path
    before: tuple[str, ...] = ()

    @property
    def ready(self) -> Path:
        """The ready file Plannotator appends its ready line to."""
        return self.document.parent / "ready.jsonl"

    @property
    def answer(self) -> Path:
        """The program's output, whose last line is the decision."""
        return self.document.parent / "answer.json"

    @property
    def errors(self) -> Path:
        """The program's errors."""
        return self.document.parent / "errors.txt"


def claimed(where: PageFile) -> PageFiles:
    """A new folder `NAME-N` for one page in `where.folder`, and its files: the page's
    Markdown document `NAME.md` among them, and the documents `where.before` it."""
    if not NAME.fullmatch(where.name):
        raise Fault(
            "a page's name is a word of small letters, digits and dashes, "
            f"not {where.name!r}"
        )
    root = Path(where.folder)
    root.mkdir(parents=True, exist_ok=True)
    names = (f"{where.name}-{number}" for number in itertools.count(1))
    folder = next(filter(made, map(root.joinpath, names)))
    return PageFiles(document=folder / f"{where.name}.md", before=where.before)


def made(folder: Path) -> bool:
    """Whether this call made `folder`; False when it was there."""
    try:
        folder.mkdir()
    except FileExistsError:
        return False
    return True


def headless(document: Path) -> Fault:
    """The fault of a document with no heading of its own, which names its file."""
    return Fault(
        f"{document}: a document Lem writes for a page opens with a heading of its own (a "
        "first line `# TITLE`), and this one has none; no page started"
    )


def arguments(
    document: Path, *, before: tuple[str, ...] = (), tailscale: bool
) -> tuple[str, ...]:
    """The arguments of `plannotator` for an annotate page on `document`, with the documents
    `before` it in one review, in their order (Plannotator 0.29.29 takes several files after
    `annotate`)."""
    flags = ("--tailscale",) if tailscale else ()
    documents = (*before, str(document))
    return ("annotate", *documents, *GATED, *flags)


def command(document: Path, before: tuple[str, ...] = ()) -> str:
    """The page's command as a fault names it."""
    return " ".join((PROGRAM, *arguments(document, before=before, tailscale=False)))


def errors_of(files: PageFiles) -> str:
    """What the program wrote on its standard error."""
    said = files.errors.read_text(errors="replace").strip()
    return said or "nothing on its standard error"
