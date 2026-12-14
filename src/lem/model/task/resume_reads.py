"""What a resume reads of a dropped task's folder, by the paths in it: the documents a fresh agent
goes on from (`NOTES`, with `learned.md` of a start again, `model/task/learned.py`), each
breaker's document (`BREAKERS`), the explainer pages of the task's approvals and stops
(`approval_page`), the pictures of `MEDIA` whole, and the brief (`BRIEF`).

`app/tasks/carry.py` reads these files from the folder, and the list of the files an ended task
keeps (`model/retention/permitted.py`) keeps them for a dropped task: the resume and the list read
one source, so a file a resume comes to read is one a dropped task keeps.
"""

from fnmatch import fnmatchcase

from lem.model.landing.explainer import FOLDER
from lem.model.task import explainers

LEARNED = "learned.md"
NOTES = (
    "task.md",
    "talk.md",
    "directions.md",
    "interview-notes.md",
    "scout.md",
    "investigation.md",
    "outside.md",
    "criteria.md",
    "criteria-read.md",
    "handoff.md",
    LEARNED,
)
BREAKERS = "breaker-*.md"
MEDIA = "media"
BRIEF = "brief.md"
PAGES = f"{FOLDER}/"


def approval_page(path: str) -> bool:
    """Whether `path` of the task's folder is the page of an approval or a stop,
    `explainer/KIND-N.html`; no page of a merge (`explainer/TIP/`)."""
    name = path.removeprefix(PAGES)
    return path.startswith(PAGES) and explainers.parsed(name) is not None


def breaker_document(path: str) -> bool:
    """Whether `path` of the task's folder is a breaker's document at its top,
    `breaker-N.md`."""
    return "/" not in path and fnmatchcase(path, BREAKERS)


def read(path: str) -> bool:
    """Whether a resume reads the file at `path` of the task's folder, its brief too."""
    top = path in NOTES or path == BRIEF or breaker_document(path)
    return top or approval_page(path) or path.startswith(f"{MEDIA}/")
