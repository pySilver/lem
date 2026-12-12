"""The explainer pages of a task's approvals: their kinds and their names in the task's
`explainer/` folder (task 1 of the plan `docs/plans/2026-12-07-explainer-at-each-approval.md`).

A page of an approval is `explainer/KIND-N.html`, N the next free number of its kind, a breaker's
page too: a breaker's own number is given only by the write of `lem decisions breaker`, after the
page, so the page cannot take it. The record of the ask or the stop names the file it took. The
page of a merge keeps its own form, `explainer/TIP/explainer.html` (`model/landing/explainer.py`).
The board's address of a page is `explainer_address.py`'s.
"""

import re
from typing import TYPE_CHECKING, Literal, cast

from lem.model.landing.explainer import FOLDER, PAGE

if TYPE_CHECKING:
    from collections.abc import Iterable

type Kind = Literal["interview", "criteria", "question", "breaker", "plan"]

KINDS: tuple[Kind, ...] = ("interview", "criteria", "question", "breaker", "plan")
SUFFIX = ".html"
KIND_WORDS = "|".join(KINDS)
NAMED = re.compile(f"(?P<kind>{KIND_WORDS})-(?P<number>[1-9][0-9]*)[.]html")
# The page of a merge inside `explainer/`: its tip's full sha, then the page's file name.
MERGE_NAMED = re.compile(f"[0-9a-f]{{40}}/{re.escape(PAGE)}")
# The largest page of the criteria, in bytes, that their review opens as a document of its own:
# Plannotator 0.29.29 opens an annotate review of a file of 2,097,152 bytes and refuses one of
# 2,097,153 at once, "File too large to annotate (max 2MB)" (measured 2026-12-11, case O12 of
# the probe of `docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`, task 1).
LIMIT = 2_097_152


def name_of(kind: Kind, number: int) -> str:
    """The file's name of the page `number` of `kind`."""
    return f"{kind}-{number}{SUFFIX}"


def parsed(name: str) -> tuple[Kind, int] | None:
    """The kind and the number of a page's file name, or None for a name of no page of an
    approval."""
    found = NAMED.fullmatch(name)
    if found is None:
        return None
    return cast("Kind", found["kind"]), int(found["number"])


def page_named(name: str) -> bool:
    """Whether `name` is the name inside `explainer/` of a page of the task: of an approval
    (`criteria-1.html`) or of a merge (`TIP/explainer.html`), and so of no file outside the
    folder."""
    return parsed(name) is not None or MERGE_NAMED.fullmatch(name) is not None


def number_of(name: str, kind: Kind) -> int:
    """The number of the page `name` when it is of `kind`, else 0."""
    found = parsed(name)
    if found is None or found[0] != kind:
        return 0
    return found[1]


def next_number(names: Iterable[str], kind: Kind) -> int:
    """The next free number of `kind` among the file names `names`: one more than the highest
    taken, so a page removed by hand never gives its number to a new one."""
    taken = (number_of(name, kind) for name in names)
    return max(taken, default=0) + 1


def relative(name: str) -> str:
    """The path of the page `name` in the task's folder."""
    return f"{FOLDER}/{name}"


def too_large(kind: Kind, size: int) -> bool:
    """Whether a page of `kind` of `size` bytes is a page of the criteria past `LIMIT`, which
    their review cannot open."""
    return kind == "criteria" and size > LIMIT
