"""The paths a kept document of a task names as its proof (`permitted.named_proof`), each placed
in the folder of the task that holds it.

A document names a path in backticks or as a Markdown link's target, with a line or a symbol after
a colon allowed (`load-probe/sample2.py:40`). The path takes one of three forms: relative to the
document's own task (`load-probe/`), under the state folder's tasks
(`.lem/state/tasks/SLUG/ask/q1/question.md`, absolute too), or with the slug of a task of the
state folder as its first part (`SLUG/ask/q1/question.md`), since an answer may cite another
task's files. A bare name (`choice-2.md`, `./mac-mini-probe.txt`) is placed in the document's own
task, where it keeps a file of that name at the folder's top and nothing else (`permitted.kept`):
a word of the text that names no such file keeps nothing, and a slug alone names no proof. A
glob, a web address, a path of another place of the disk and a whole task's folder name no
proof, and neither does a check log: whether a log stays is its command's outcome
(`permitted.py`, criterion 2 of the plan
`docs/plans/2026-12-13-landed-task-keeps-only-what-a-step-reads.md`).

A picture is the owner's evidence, which nothing rebuilds, so any kept document names one in any
form (`permitted.named_pictures`): in backticks, as a link's or an image's target, or as a word
of its text ("The owner's picture is owner-screenshot.png in this task directory"). A picture of
its own task is placed both where a path of the task's folder is and beside the document, as a
Markdown link takes it (`../media/NAME.png` in `reports/`); only a file of that path stays.
"""

import re
from posixpath import dirname, join, normpath, splitext
from typing import TYPE_CHECKING

from lem.model.task import media

if TYPE_CHECKING:
    from collections.abc import Iterator

# A code span in backticks, and a Markdown link's target.
CODE = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s]+)\)")
# A word of a text, whatever marks it, and the marks of a sentence after a word.
WORD = re.compile(r"[^\s`'\"()<>\[\]]+")
PUNCTUATION = ".,;!?"
# Where the state folder keeps the tasks, in a path that names a file of a task.
STATE = ".lem/state/tasks/"
# The check logs, whose fate the command's outcome decides, not a document that names one.
CHECKS = "checks/"
# What a path of a task's folder never holds: a glob's marks, a space, and the home's sign.
NOT_A_PATH = re.compile(r"[*?\[\]{}<>$~\s]")
HERE = "./"
UP = ".."
# The slugs of the tasks of the state folder, and a path placed in the folder of one of them.
type Slugs = frozenset[str]
type Pair = tuple[str, str]


def paths_in(text: str) -> Iterator[str]:
    """Each path `text` names, in backticks or as a link's target, with no line or symbol after
    it and no anchor."""
    found = (*CODE.findall(text), *LINK.findall(text))
    bare = map(stripped, found)
    yield from filter(a_path, bare)


def stripped(raw: str) -> str:
    """`raw` with no anchor, no line or symbol after a colon, and no `./` before it."""
    path = raw.strip().partition("#")[0]
    return path.partition(":")[0].removeprefix(HERE)


def a_path(path: str) -> bool:
    """Whether `path` is a path or a bare name, with no glob, space or home's sign."""
    return bool(path) and NOT_A_PATH.search(path) is None


def placed(path: str, slug: str, slugs: Slugs) -> Pair | None:
    """The task whose folder holds `path`, named in a document of the task `slug`, and the path
    in that folder; None for a path that names no proof."""
    if STATE in path:
        owner, _, inside = path.partition(STATE)[2].partition("/")
    elif path.startswith("/"):
        return None
    else:
        first, _, rest = path.partition("/")
        owner, inside = (first, rest) if first in slugs else (slug, path)
    return (owner, inside) if proof(inside) else None


def proof(inside: str) -> bool:
    """Whether the path `inside` a task's folder names proof: a file or a folder in it, and no
    check log."""
    if not inside or inside.startswith(CHECKS):
        return False
    return UP not in inside.split("/")


def pictures_in(text: str) -> Iterator[str]:
    """Each picture's path `text` names in any form, of a kind the owner's Inbox shows
    (`media.INBOX`), with no line, anchor or mark of a sentence after it."""
    words = (stripped(word.rstrip(PUNCTUATION)) for word in WORD.findall(text))
    yield from (word for word in words if a_path(word) and picture(word))


def picture(path: str) -> bool:
    """Whether `path` names a picture, by its file's suffix."""
    return splitext(path)[1].lower() in media.INBOX


def picture_places(
    path: str, document: str, slug: str, slugs: Slugs
) -> frozenset[Pair]:
    """Where the picture `path` that the document at `document` of the task `slug` names may
    be: where `placed` puts it, and, for a path of the task's own folder, beside the document
    too."""
    found = {placed(path, slug, slugs)}
    if STATE not in path and not path.startswith("/"):
        beside = normpath(join(dirname(document), path))
        found.add((slug, beside) if proof(beside) else None)
    return frozenset(one for one in found if one is not None)
