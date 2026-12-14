"""The brief of a grilling and each agent's answer file (`lem criteria grill SLUG start`).

One brief for every agent, `grilling/brief.md` in the task's folder: its first line names
`prompts/grilling.md` by its absolute path under Lem's root, named through Homebrew's `opt` link
where one holds it (`paths.lasting`), never by the folder of the Lem that wrote it, which an
update removes; then the files to read, and what must never go wrong here (`flow.topics`), so
that an agent with no shell, or in a read-only sandbox, runs no command for them.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import asdict

from lem.app.criteria import grill_seats
from lem.kernel import files, paths
from lem.kernel.errors import Refusal
from lem.model.criteria import grill_rows
from lem.model.criteria.grilling import BOUND
from lem.settings.load import settings_of

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.criteria.where import Here

FOLDER = "grilling"
ROOT = paths.lasting(paths.root())
STANDING = ROOT / "skills" / "lem" / "prompts" / "grilling.md"
FOLLOW = (
    f"Read `{STANDING}` and follow it; Lem's root, which holds each file of Lem that it names, "
    f"is `{ROOT}`. When you cannot read it, stop and say so. Your reply is your answer, in the "
    "form that file gives, and nothing else."
)
BODY = """{follow}

You have until {until} UTC, {minutes} minutes after the start of the grilling. At that time the
session closes your seat, and an answer after that close is not taken.

request: {folder}/task.md
criteria: {sheet}
the scout's report: {report}
checkout: {checkout}
task directory: {folder}

What must never go wrong here (`flow.topics`):

{topics}
"""
# The facts of the code that the criteria were written from: the scout's report, a fix's
# investigation, or the report of a fast-track builder that found a full change
# (`stages/interview.md`, step 1).
REPORTS = ("scout.md", "investigation.md", "report.md")


class Assigned(grill_seats.Seated, frozen=True, kw_only=True, omit_defaults=False):
    """One agent to start, and the file its last message goes into, word for word."""

    answer: str


def text_of(here: Here, until: datetime) -> str:
    """The brief every agent of the grilling reads: the standing text, the time it has, then
    the facts."""
    folder = here.folder
    reports = [folder / name for name in REPORTS if (folder / name).is_file()]
    topics = settings_of(here.workspace.checkout).settings.flow.topics
    listed = "\n".join(f"- {topic}" for topic in topics)
    return BODY.format(
        follow=FOLLOW,
        minutes=int(BOUND.total_seconds() // 60),
        until=until.strftime("%H:%M:%S"),
        folder=folder,
        sheet=here.sheet,
        report=reports[0] if reports else "none",
        checkout=here.workspace.checkout,
        topics=listed or "- none is set",
    )


def written_brief(here: Here, until: datetime) -> Path:
    """The brief, written into the grilling's folder of the task."""
    brief = here.folder / FOLDER / "brief.md"
    brief.parent.mkdir(exist_ok=True)
    files.write_whole(brief, text_of(here, until).encode())
    return brief


def assigned(
    here: Here, seated: tuple[grill_seats.Seated, ...]
) -> tuple[Assigned, ...]:
    """Each agent to start, with its answer file in the grilling's folder of the task."""
    place = here.folder / FOLDER
    answers = (str(place / f"{one.number}.md") for one in seated)
    return tuple(
        Assigned(**asdict(one), answer=answer)
        for one, answer in zip(seated, answers, strict=True)
    )


def answer_of(path: str) -> str:
    """An agent's answer file as text; refused when it does not read."""
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError, UnicodeError:
        raise Refusal(
            grill_rows.CODE,
            f"the answer {path} does not read as a UTF-8 file",
            grill_rows.FIX,
        ) from None
