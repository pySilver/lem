"""The list of permitted files of an ended task (task 1 of
`docs/plans/2026-12-13-landed-task-keeps-only-what-a-step-reads.md`): once a task landed, was
answered or was dropped and its cleanup ran, its folder keeps only the files a later step of Lem
reads, and every other file goes. The owner's ruling of 2026-12-13: "Artifacts in general should
be thinner unless its proven value for other Agents and processes".

Each pattern below names its reader. The list has two parts, and the status chooses only the
second. The common part holds for every ended status: the record, the sessions and the locks,
the texts a later step reads, the reviews and their results, the log of each command that failed
in any run (and each log the record does not place, once a failed command on record names no
log), the explainer pages and the record beside each merge page, the owner's pictures (each
picture a kept document or a kept explainer page of the task names too, `named_pictures`), each
ask whose questions still wait or that waits for its send, the proof a kept document of any task
names (`named_proof`, `proof.py`), and the approved version of the mockup that the line of
`directions.md` names (`model/task/mockups.py`), which the cut gets among the named paths. A
dropped task adds what a resume reads (`model/task/resume_reads.py`), its brief too. A landed or
answered task adds nothing: its brief has no later reader.

The rule takes paths only: it reads no file. `kept(record, files, named)` takes the task's
record, each path of its folder (relative, in POSIX form), and the paths of its folder that a
kept document names; a bare name keeps the file of that name at the folder's top, a named
folder keeps each file under it, and a named file inside an ask's
folder (`ask/ID/`) keeps that whole folder, since the ask's answer is beside its text
(`ask/ID/page-N/answer.json`). The cut that applies the rule, and when, is `app/retention/`'s.
"""

import re
from html import unescape
from typing import TYPE_CHECKING

from lem.model.landing.explainer import RECORD
from lem.model.retention import proof, record_files
from lem.model.task import explainers, media, resume_reads

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.record import Record

# The files at the top of the folder that every ended task keeps, each with its reader.
COMMON = frozenset(
    (
        "task.json",  # the board and the retro read the record (`board/views/gather.py`)
        "sessions.jsonl",  # the scan finds the transcripts (`store/sessions.py`)
        "session-acts.jsonl",  # the scan and the prune (`store/retention/activity.py`)
        "task.md",  # the Overview's outcome (`board/views/panel/building.py`)
        "criteria.md",  # `lem task show`'s first line (`app/tasks/first_line.py`)
        "session.md",  # a session that wakes after the cut (`hooks/precompact.py`)
        "report.md",  # the retro's step 2 (`skills/lem/stages/learn.md`)
        "notes.md",  # the landing's notes the retro reads (`skills/lem/stages/land.md`)
        "interview-notes.md",  # the owner's words of the interview (`stages/interview.md`)
        "directions.md",  # the approved mockup's line at each cut (`app/retention/named.py`)
        "handoff.md",  # the next session's start (`skills/lem/stages/start.md`)
        "investigation.md",  # the Overview's report (`board/views/panel/now.py`)
        "merge-review.md",  # Artifacts' first file (`board/views/artifacts/front.py`)
    )
)
# The locks at the top: a writer and the prune take the same file (`store/tasks.py`).
LOCK = ".lock"
# The builders', the tester's and the writer's reports, whose decisions the retro counts
# (`skills/lem/stages/learn.md`, step 2).
REPORTS = re.compile(r"reports/[^/]+\.md")
# The reviews' texts, of this landing and of each landing before, which the feature review
# takes (`skills/lem/prompts/feature-review.md`).
REVIEWS = re.compile(r"reviews/(?:landing-[0-9]+/)?review-[0-9]+\.md")
# The reviews' results, each direct `.json` (decision 7 of the plan's lead): the record of each
# review and the files of the review tool's run, which Artifacts places beside the review
# (`board/views/artifacts/reviewed.py`).
REVIEW_JSON = re.compile(r"reviews/(?:landing-[0-9]+/)?[^/]+\.json")
# The explainer pages of the approvals and the merges, which the Overview lists
# (`board/views/panel/explainers.py`) and `lem task explainer --read` reads
# (`app/tasks/explainers.py`); not the copies under `explainer/looks/`, which only a live
# landing reads (`app/landing/explainer_since.py`). The pictures a kept page shows by its path
# stay (`named_pictures`).
PAGES = "explainer/"
# The kept Markdown documents, whose pictures stay (`named_pictures`).
MARKDOWN = ".md"
# The folder of the asks: a named file in `ask/ID/` keeps that ask's folder whole.
ASK = "ask"
ASK_DEPTH = 2


def named_proof(text: str, slug: str, slugs: proof.Slugs) -> frozenset[proof.Pair]:
    """The paths the kept document `text` of the task `slug` names, each as the task whose
    folder holds it (one of `slugs`, the tasks of the state folder, or `slug`) and the path in
    that folder (`proof.py`)."""
    found = (proof.placed(path, slug, slugs) for path in proof.paths_in(text))
    return frozenset(pair for pair in found if pair is not None)


def named_pictures(
    text: str, document: str, slug: str, slugs: proof.Slugs
) -> frozenset[proof.Pair]:
    """The pictures that the kept document `text` at `document` of the task `slug` names, in any
    form, each where `proof.picture_places` says it may be; an explainer page's text is read
    with its HTML entities undone (`&quot;`), as its reader sees it."""
    shown = unescape(text) if document.endswith(explainers.SUFFIX) else text
    return frozenset(
        pair
        for path in proof.pictures_in(shown)
        for pair in proof.picture_places(path, document, slug, slugs)
    )


def kept_document(record: Record, path: str) -> bool:
    """Whether `path` is a document of the task of `record` whose pictures stay
    (`named_pictures`): a Markdown document it keeps by its name or by its record, or an
    explainer page it keeps, which shows a picture of `media/` by its path."""
    if path.startswith(PAGES):
        return common(path)
    by_record = (
        record_files.breaker_files(record)
        | record_files.report_of(record)
        | record_files.followed_review(record)
    )
    dropped = record.task.status == "dropped"
    listed = path in by_record or by_name(path, dropped=dropped)
    return path.endswith(MARKDOWN) and listed


def kept(record: Record, files: Iterable[str], named: frozenset[str]) -> frozenset[str]:
    """The paths of `files` that the task of `record` keeps, `named` being the paths of its
    folder that a kept document of any task names: a bare name keeps only a file of that name at
    the folder's top, and a path with a folder in it keeps what `folder_of` gives."""
    listed = frozenset(files)
    exact = (
        named_by_record(record, listed)
        | named_files(named, listed)
        | merge_records(listed)
    )
    whole = record_files.ask_folders(record) | named_folders(named)
    dropped = record.task.status == "dropped"
    return frozenset(
        path
        for path in listed
        if path in exact or by_name(path, dropped=dropped) or under(path, whole)
    )


def named_by_record(record: Record, files: frozenset[str]) -> frozenset[str]:
    """The paths that the record names and a later step reads, and the owner's pictures: each
    pair with an after, which the Overview shows (`board/views/panel/shots.py`), and each
    picture his request names."""
    return (
        record_files.failed_logs(record)
        | record_files.unplaced_logs(record, files)
        | record_files.followed_review(record)
        | record_files.breaker_files(record)
        | record_files.report_of(record)
        | record_files.ask_files(record)
        | media.paired(files, media.BOARD)
        | record_files.requested(record, files)
    )


def merge_records(files: frozenset[str]) -> frozenset[str]:
    """The record beside each merge page of `files` (`explainer/TIP/explainer.json`), whose made
    time and round order the Overview's rows (`board/views/panel/explainers.py`, `merge_row`;
    `board/views/previews.py`, `made_at`), since a later write moves the page's file time."""
    inside = (path for path in files if path.startswith(PAGES))
    pages = (path.removeprefix(PAGES) for path in inside)
    merges = filter(explainers.MERGE_NAMED.fullmatch, pages)
    tips = (name.partition("/")[0] for name in merges)
    records = (f"{PAGES}{tip}/{RECORD}" for tip in tips)
    return frozenset(records) & files


def named_files(named: frozenset[str], files: frozenset[str]) -> frozenset[str]:
    """The files of `files` at the folder's top that a bare name of `named` names."""
    return frozenset(path for path in named if at_top(path)) & files


def named_folders(named: frozenset[str]) -> frozenset[str]:
    """What each path of `named` with a folder in it keeps whole (`folder_of`)."""
    return frozenset(folder_of(path) for path in named if not at_top(path))


def by_name(path: str, *, dropped: bool) -> bool:
    """Whether the task keeps the file at `path` by its name alone: of the common part, or
    read by a resume when the task was `dropped`."""
    return common(path) or (dropped and resume_reads.read(path))


def common(path: str) -> bool:
    """Whether every ended task keeps the file at `path` by its name alone."""
    if path in COMMON or lock_file(path):
        return True
    if path.startswith(PAGES):
        return explainers.page_named(path.removeprefix(PAGES))
    patterns = (REPORTS, REVIEWS, REVIEW_JSON)
    return any(pattern.fullmatch(path) for pattern in patterns)


def lock_file(path: str) -> bool:
    """Whether `path` of a task's folder is a lock file at its top."""
    return at_top(path) and path.endswith(LOCK)


def at_top(path: str) -> bool:
    """Whether `path` of a task's folder names a thing at its top, with no folder in it."""
    return "/" not in path


def folder_of(path: str) -> str:
    """What a named path keeps whole: the ask's folder for a file inside one, else the path
    itself, a folder with each file under it."""
    parts = path.split("/")
    if parts[0] == ASK and len(parts) > ASK_DEPTH:
        return "/".join(parts[:ASK_DEPTH])
    return path.rstrip("/")


def under(path: str, folders: frozenset[str]) -> bool:
    """Whether `path` is one of `folders` or a file under one."""
    prefixes = tuple(f"{one}/" for one in folders if one)
    return path in folders or path.startswith(prefixes)
