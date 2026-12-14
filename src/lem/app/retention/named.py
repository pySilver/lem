"""The proof that the kept documents of every task of one read name, by the task whose folder
holds it: the paths of each folder that the cut keeps for a document of any task (the plan's
decision "The proof is named across folders", 2026-12-13).

A task's kept documents are its `report.md`, its `merge-review.md`, its investigation's report
(`investigation.md`, and the path its record names) and the review the merge of a careful change
followed (`record_files.followed_review`). Each is read before any folder of the run is cut or
deleted, of every task whose record reads, ended or not, since an answer may cite another task's
files. A document that is a link, lies outside its task's folder, or is not there names
nothing; one that is there and does not read stops the run, so that no proof it names goes
unread. An answer that a task writes after this read, and that names a file of a folder the
same run cuts, finds that file gone: the gap the plan names (plan talk question 4).

Each Markdown document a task keeps by its name or by its record (`permitted.kept_document`),
`task.md`, `criteria.md`, its notes and its agents' reports too, names pictures that stay
(`permitted.named_pictures`): a picture is the owner's evidence, and he names it in the request
that `task.md` holds (review 2 of the task, should 1). So does each explainer page the task
keeps, which shows a picture of `media/` by its path (`../../media/NAME.png`, or in its caption).
The run reads those documents at the folder's top, in `reports/`, in `reviews/` and in
`explainer/`.

A task's `directions.md` names one path that stays, by its one line of the approved mockup
(`model/task/mockups.py`): the version the owner called right, at the folder's top. As a kept
document it names its pictures too; no other path of it stays, since it holds his words and no
proof.
"""

from collections import defaultdict
from itertools import chain
from typing import TYPE_CHECKING

from lem.model.retention import permitted, record_files
from lem.model.task import mockups
from lem.store.retention.old import TASKS

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from pathlib import Path

    from lem.model.retention.proof import Pair, Slugs
    from lem.records.record import Record

# The kept documents of every task by their name, each with its reader: the retro and the
# feature review read the report (`skills/lem/stages/learn.md`), Artifacts the merge review
# (`board/views/artifacts/front.py`), and the Overview the investigation's
# (`board/views/panel/now.py`).
DOCUMENTS = ("report.md", "merge-review.md", "investigation.md")
# Where a task's folder holds the documents it may keep whose pictures stay: the Markdown ones
# at its top, the reports of its agents and its reviews (`permitted.REPORTS`, `permitted.REVIEWS`),
# and its explainer pages (`permitted.PAGES`).
SHELVES = (
    "*.md",
    "reports/*.md",
    "reviews/*.md",
    "reviews/landing-*/*.md",
    "explainer/*.html",
    "explainer/*/*.html",
)
# The paths of each task's folder that a kept document names, by the task's slug.
type Named = Mapping[str, frozenset[str]]


def named_of(top: Path, records: tuple[Record, ...]) -> Named:
    """The paths of each task's folder, by its slug, that a kept document of any of `records`
    names, read from the state folder `top`."""
    slugs = frozenset(one.task.slug for one in records)
    found = (pairs_of(top, record, slugs) for record in records)
    return grouped(chain.from_iterable(found))


def grouped(pairs: Iterable[Pair]) -> Named:
    """The paths of `pairs` by the task whose folder holds them."""
    named: defaultdict[str, set[str]] = defaultdict(set)
    for owner, path in pairs:
        named[owner].add(path)
    return {slug: frozenset(paths) for slug, paths in named.items()}


def pairs_of(top: Path, record: Record, slugs: Slugs) -> frozenset[Pair]:
    """Each path that a kept document of the task of `record` names, as the task whose folder
    holds it and the path in that folder; `slugs` are the tasks of the state folder."""
    slug = record.task.slug
    folder = top / TASKS / slug
    texts = texts_of(folder, documents_of(record))
    named = (
        pair for text in texts for pair in permitted.named_proof(text, slug, slugs)
    )
    return frozenset(
        (*named, *pictures_of(folder, record, slugs), *approved_of(folder, slug))
    )


def approved_of(folder: Path, slug: str) -> frozenset[Pair]:
    """The approved version of the mockup that the line of the task's `directions.md` names, as
    the task `slug` and its name at the folder's top."""
    text = text_of(folder, mockups.DIRECTIONS)
    name = None if text is None else mockups.approved(text)
    if name is None:
        return frozenset()
    return frozenset(((slug, name),))


def pictures_of(folder: Path, record: Record, slugs: Slugs) -> frozenset[Pair]:
    """Each picture that a kept document of the task of `record` names, read from its
    `folder`; `slugs` are the tasks of the state folder."""
    slug = record.task.slug
    found = (
        permitted.named_pictures(text, path, slug, slugs)
        for path, text in pictured_of(folder, record)
    )
    return frozenset(chain.from_iterable(found))


def pictured_of(folder: Path, record: Record) -> list[tuple[str, str]]:
    """The path and the text of each document of `folder` whose pictures the task of `record`
    keeps (`permitted.kept_document`), and that is there, is no link and lies inside it."""
    found = (
        one.relative_to(folder).as_posix()
        for shelf in SHELVES
        for one in folder.glob(shelf)
    )
    kept = (path for path in set(found) if permitted.kept_document(record, path))
    texts = ((path, text_of(folder, path)) for path in sorted(kept))
    return [(path, text) for path, text in texts if text is not None]


def documents_of(record: Record) -> frozenset[str]:
    """The paths of the task's kept documents in its folder."""
    return (
        frozenset(DOCUMENTS)
        | record_files.report_of(record)
        | record_files.followed_review(record)
    )


def texts_of(folder: Path, paths: Iterable[str]) -> list[str]:
    """The text of each of `paths` in `folder` that is there, is no link and lies inside it."""
    texts = (text_of(folder, path) for path in sorted(paths))
    return [text for text in texts if text is not None]


def text_of(folder: Path, path: str) -> str | None:
    """The text of the document at `path` in `folder`; None when it is not there, is a link or
    lies outside the folder."""
    document = folder / path
    if document.is_symlink() or not document.is_file():
        return None
    if not document.resolve().is_relative_to(folder.resolve()):
        return None
    return document.read_text(encoding="utf-8", errors="replace")
