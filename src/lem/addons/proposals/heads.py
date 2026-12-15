"""The head of an item, a reviewer's or one of the backlog folder, as python-frontmatter reads
it: its `worth`, and the proposals it names (`project.item_front` and `item_proposals` on
`main`).

An item whose file or head does not read (bytes that are not UTF-8, a head that is not YAML, or a
value YAML cannot make, as the day `2026-02-30`) has an empty head, so it names no proposal and
stops no reader that serves the other items: the backlog folder of the checkout holds the items a
person writes too (`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`, "The readers of an
item that does not read"). `read` names that file and why in one warning of the log, once in a
process, so the board server's log has it once and not at each look.
"""

import functools
import importlib
from typing import TYPE_CHECKING

import frontmatter
import yaml

from lem.addons.proposals import names
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path


class Head(Frozen, frozen=True, kw_only=True):
    """An item's worth as written (YAML's `no` is the word again), and the names of the
    proposals it names, none when it names no proposal of a record."""

    worth: str | None = None
    proposals: tuple[str, ...] = ()


def head_of(text: str) -> Head:
    """The head of the item `text`; an item with no head, or a head that does not read, has
    an empty one."""
    found = parsed(text)
    return Head() if isinstance(found, str) else found


def parsed(text: str) -> Head | str:
    """The head of the item `text`, or why it does not read: YAML that does not parse, or a
    value YAML cannot make (a `ValueError`, as of the day `2026-02-30`)."""
    try:
        meta = frontmatter.loads(text).metadata
    except (yaml.YAMLError, ValueError) as error:
        return f"its head does not read: {error}"
    return Head(
        worth=worth_of(meta.get("worth")), proposals=proposals_of(meta.get("proposals"))
    )


def worth_of(said: object) -> str | None:
    """An item's `worth` as the word written: YAML reads a bare `no` or `yes` as a truth
    value, which is the word here again."""
    if isinstance(said, bool):
        return "yes" if said else "no"
    return None if said is None else str(said).strip().lower()


def proposals_of(given: object) -> tuple[str, ...]:
    """The names of a head's `proposals`, a list or one line joined by commas; none when one
    of them is no proposal's name."""
    listed = given.split(",") if isinstance(given, str) else given
    if not isinstance(listed, list):
        return ()
    stripped = (str(name).strip() for name in listed)
    found = tuple(filter(None, stripped))
    known = all(map(names.parsed, found))
    return found if known else ()


def read(path: Path) -> Head:
    """The head of an item. An absent file or a link holds no proposal. A file that does not
    read, or whose head does not, holds none either, and the log names it with why."""
    if path.is_symlink():
        return Head()
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError, IsADirectoryError:
        return Head()
    except UnicodeDecodeError as error:
        return unread(path, f"its bytes are not UTF-8: {error}")
    except OSError as error:
        return unread(path, error.strerror or str(error))
    found = parsed(text)
    return unread(path, found) if isinstance(found, str) else found


@functools.cache
def unread(path: Path, why: str) -> Head:
    """The empty head of the item at `path`, which does not read for the reason `why`, after
    one warning of the log that names it; once in a process for the same file and reason. A
    command imports `logging` only here, as `kernel/logs.py` keeps it out of a command."""
    logging = importlib.import_module("logging")
    logging.getLogger(__name__).warning(
        "lem: the item %s does not read, so it names no proposal: %s", path, why
    )
    return Head()


def refuted_items(existing: dict[Path, Head]) -> dict[str, list[Path]]:
    """The `worth: no` items of the reviewer's folder, by the one proposal each names: what a
    verdict wrote for a refuted proposal."""
    found: dict[str, list[Path]] = {}
    for path, head in existing.items():
        if head.worth == "no" and len(head.proposals) == 1:
            found.setdefault(head.proposals[0], []).append(path)
    return found
