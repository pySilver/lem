"""Where a file of a task's folder goes on the tab Artifacts of every task (`artifacts.place` on
`main`): its section, a title a person reads, and its role.

A file is a document, which a person reads and which is a row of its section; a record, the
machine's file that a tab of the board shows readable, which hangs as a small link on the row of
its document; or a working file, which every file the tab does not know is, so that nothing is
unreachable and nothing new makes a section of its own.
"""

from types import MappingProxyType
from typing import Literal

from lem.model.task import mockups
from lem.records.base import Frozen

type Role = Literal["doc", "record", "work"]

# The sections of every task's files, in the order a task runs, and the group of the working
# files after them.
REQUEST = "request"
CRITERIA = "criteria"
PLAN = "plan"
BUILD = "build"
CHECKS = "checks"
REVIEW = "review"
PR = "pr"
SECTIONS = (
    (REQUEST, "Request"),
    (CRITERIA, "Criteria"),
    (PLAN, "Plan"),
    (BUILD, "Build"),
    (CHECKS, "Checks"),
    (REVIEW, "Review"),
    (PR, "Pull request"),
)
WORK = "work"
GROUPS = (*(key for key, _ in SECTIONS), WORK)
CRITERIA_DOC = "criteria.md"
# The key of the pull request's text, which the tab gives the file the proposal names
# (`pr-N-DIGEST.md`; `listing.entry_of`).
PR_DOC = "pr.md"
MEDIA_FOLDER = "media/"


class Spot(Frozen, frozen=True, kw_only=True):
    """A file's place on the tab: its section (`group`), its title and role; for a record the
    document it belongs to, its link's word and the tab that shows it; for a working file its
    folder."""

    group: str
    title: str
    role: Role = "doc"
    of: str | None = None
    label: str | None = None
    tab: str | None = None
    folder: str | None = None


class Hang(Frozen, frozen=True, kw_only=True):
    """Where a record hangs: its document, the word of its link, and the tab that shows it."""

    of: str
    label: str
    tab: str | None = None


# The documents of a task's folder, by their name: their section and their title.
DOCS = MappingProxyType(
    {
        "task.md": Spot(group=REQUEST, title="The task"),
        "brief.md": Spot(group=REQUEST, title="The brief"),
        "talk.md": Spot(group=REQUEST, title="The talk that led to the request"),
        "interview-notes.md": Spot(group=REQUEST, title="Interview notes"),
        "session.md": Spot(group=REQUEST, title="The task session's first read"),
        "outside.md": Spot(group=REQUEST, title="Outside the change"),
        CRITERIA_DOC: Spot(group=CRITERIA, title="Acceptance criteria"),
        "criteria-read.md": Spot(
            group=CRITERIA, title="The personas' read of the criteria"
        ),
        "criteria-change.md": Spot(
            group=CRITERIA,
            title="The changed criteria, as the session wrote them for the change",
        ),
        "directions.md": Spot(group=PLAN, title="The owner's directions"),
        "scout.md": Spot(group=PLAN, title="The scout's report"),
        "investigation.md": Spot(group=PLAN, title="Investigation"),
        "handoff.md": Spot(group=PLAN, title="Handoff"),
        "talk-turns.md": Spot(group=PLAN, title="The plan talk's turns"),
        "report.md": Spot(group=BUILD, title="Report"),
        "breaker.md": Spot(group=BUILD, title="What stopped the build"),
        "setup.log": Spot(group=CHECKS, title="Worktree setup output"),
        PR_DOC: Spot(group=PR, title="Pull request text"),
        "notes.md": Spot(group=PR, title="Notes for the pull request"),
        "merge-review.md": Spot(group=PR, title="The merge review"),
    }
)
# The records, by their name: the document they belong to, the word of their link, and the
# tab of the board that shows them readable. The other facts of a task (its criteria, its
# decisions, its landing, its ticket, the task it was resumed from, its release) are fields of
# its record, `task.json`, which the board reads as such.
RECORDS = MappingProxyType(
    {
        "polish.json": Hang(of="report.md", label="polish pass", tab=CHECKS),
    }
)


def known(path: str) -> Spot | None:
    """The place of a document or a record the tab knows by its name, or None."""
    return DOCS.get(path) or recorded(path) or mockup(path)


def mockup(path: str) -> Spot | None:
    """The place of a version of the mockup at the folder's top, `mockup-N.html`: a document of
    the criteria, which the owner clicked before them (`model/task/mockups.py`)."""
    number = mockups.number_of(path)
    if number is None:
        return None
    return Spot(group=CRITERIA, title=f"Mockup {number}")


def recorded(path: str) -> Spot | None:
    """The place of a record the tab knows by its name: on the row of its document."""
    hang = RECORDS.get(path)
    if hang is None:
        return None
    doc = DOCS[hang.of]
    return Spot(
        group=doc.group,
        title=f"{doc.title} ({hang.label})",
        role="record",
        of=hang.of,
        label=hang.label,
        tab=hang.tab,
    )
