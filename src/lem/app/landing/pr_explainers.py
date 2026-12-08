"""The explainer pages the pull request's text names after its results
(`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 5 and task 5): each page of the
task's approvals, `explainer/KIND-N.html` (`model/task/explainers.py`), by its kind and number,
then the merge page of the proposed tip, `explainer/TIP/explainer.html`, each where its file is.

Each is named by its path from the repository's root, `.lem/state/tasks/SLUG/explainer/NAME`, as
`store/places.py` puts the state folder in every workspace, never by its absolute path, which
would publish the account's and the checkout's names on a public repository; the board's "Copy
path" gives the absolute one. The merge agent's brief names the merge page the same way
(`merge_brief.py`).
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing.pr_inputs import Block
from lem.model.landing.explainer import FOLDER, PAGE
from lem.model.task import explainers
from lem.store.places import STATE

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.pr_inputs import Lines

LEAD = "**Explainers**, by their paths from the repository's root:"
MERGE = "this pull request"
KIND_WORDS = MappingProxyType(
    {
        "interview": "the interview",
        "criteria": "the criteria",
        "question": "a question",
        "breaker": "a safety stop",
        "plan": "the plan",
    }
)


def path_of(slug: str, name: str) -> str:
    """The path of the page `name` (a path inside `explainer/`) of the task `slug`, from the
    repository's root."""
    return (STATE / "tasks" / slug / FOLDER / name).as_posix()


def made(folder: Path, tip: str) -> tuple[str, ...]:
    """The name inside `explainer/` of the merge page of `tip` in the task's folder `folder`,
    when its file is there."""
    name = f"{tip}/{PAGE}"
    return (name,) if (folder / FOLDER / name).is_file() else ()


def rank(name: str) -> tuple[int, int]:
    """Where the page `name` of an approval comes in the list: by its kind, then its
    number."""
    parsed = explainers.parsed(name)
    if parsed is None:
        return len(explainers.KINDS), 0
    return explainers.KINDS.index(parsed[0]), parsed[1]


def names(folder: Path, tip: str) -> tuple[str, ...]:
    """The names inside `explainer/` of the task's folder `folder` of each page of an
    approval, by its kind and number, then of the merge page of `tip` when it is there."""
    pages = folder / FOLDER
    files = (one.name for one in pages.iterdir()) if pages.is_dir() else ()
    own = sorted(filter(explainers.parsed, files), key=rank)
    return (*own, *made(folder, tip))


def what(name: str) -> str:
    """What the page `name` is for, in the owner's words."""
    parsed = explainers.parsed(name)
    return MERGE if parsed is None else KIND_WORDS[parsed[0]]


def line_of(slug: str, name: str) -> str:
    """The line of one page: what it is for, and its path."""
    return f"- {what(name)}: `{path_of(slug, name)}`"


def block(slug: str, named: tuple[str, ...]) -> tuple[Block, ...]:
    """The lead line and each page's line, or nothing when the task has no page."""
    if not named:
        return ()
    shown: Lines = tuple(line_of(slug, name) for name in named)
    return (Block(lines=(LEAD, "", *shown)),)
