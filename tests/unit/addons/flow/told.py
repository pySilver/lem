"""The night of 2026-12-06 told to the owner's Inbox, and his reply with notes on its file, for
the cases of his notes (the plan of 2026-12-05, criterion 8).

The reply is written as Plannotator 0.29.18 writes it after his words (`attachmentFeedback` of
`packages/inbox/attachments.ts`, `exportLinkedDocAnnotations` and `renderAnnotationEntries` of
`packages/ui/utils/parser.ts`, source at the tag `v0.29.18`): the heading of the notes on
attached files, a line on what follows, one `## PATH` part for the file, the count of its
notes, each note, and a closing `---`.
"""

import datetime as dt
from typing import TYPE_CHECKING

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import telling, told_files
from unit.addons.flow.runs import add, judge, proposal

if TYPE_CHECKING:
    from pathlib import Path

NIGHT = dt.date(2026, 12, 6)
JUDGED = dt.date(2026, 12, 7)
SENT = dt.datetime(2026, 12, 7, 7, 30, tzinfo=dt.UTC)
FIRST = "night of 2026-12-06 #1"
SECOND = "night of 2026-12-06 #2"
THIRD = "night of 2026-12-06 #3"
LABEL = ".lem/state/told/night-2026-12-06-1.md"
NAME = "night-2026-12-06-1.md"
SPLIT = "too big, split it"
# The items the verdicts write: proposal 2's and proposal 3's, and proposal 1's refuted one.
FETCH = "the-fetch-tests-retry.md"
AGE = "the-row-shows-its-age.md"
PORT = "wait-for-the-port.md"


def night_of_three(state: Path, *, third: str = "board") -> None:
    """The night of 2026-12-06 with three proposals: the first refuted, the second filed
    under `tests`, the third under `third`."""
    add(
        state,
        "night",
        [
            proposal("tests", "Wait for the port", "tests/serve.py"),
            proposal("tests", "Retry the flaky fetch", "tests/fetch.py"),
            proposal(third, "Show the row's age", "skills/lem/assets/board.css"),
        ],
        day=NIGHT,
        now=dt.datetime(2026, 12, 6, 23, 0, tzinfo=dt.UTC),
    )
    judge(
        state,
        [
            {"proposal": FIRST, "refuted": "the port waits already"},
            {"proposal": SECOND, "passed": "tests"},
            {"proposal": THIRD, "passed": third},
        ],
        {"tests": "The fetch tests retry"}
        | ({} if third == "tests" else {third: "The row shows its age"}),
        today=JUDGED,
    )


def told_night(checkout: Path, state: Path, *, third: str = "board") -> FakePlannotator:
    """The night of three proposals judged and told: the owner's Inbox with its message."""
    night_of_three(state, third=third)
    inbox = FakePlannotator()
    telling.told(inbox, checkout, state, SENT)
    return inbox


def told_text(state: Path) -> str:
    """The told file of the night, as the Inbox keeps it."""
    return (state / told_files.FOLDER / NAME).read_text(encoding="utf-8")


def line_of(state: Path, name: str, starts: str) -> int:
    """The line (from 1) of the told file under the heading of `name` that starts with
    `starts`."""
    lines = told_text(state).splitlines()
    heading = lines.index(told_files.heading_of(name))
    after = (index for index in range(heading, len(lines)))
    return next(index for index in after if lines[index].startswith(starts)) + 1


def words_at(state: Path, line: int) -> str:
    """The words of the told file's line `line`, as a note marks them."""
    return told_text(state).splitlines()[line - 1].removeprefix("> ")


def comment(number: int, line: int, words: str, note: str) -> str:
    """One note on a line, as Plannotator writes a comment."""
    return f'### {number}. (line {line}) Feedback on: "{words}"\n> {note}\n'


def attached(label: str, *entries: str) -> str:
    """The notes on the attached file `label`, each of `entries`."""
    count = len(entries)
    pieces = "1 piece" if count == 1 else f"{count} pieces"
    notes = "".join(f"{entry}\n" for entry in entries)
    return (
        "# Feedback on the attached files\n\n"
        "The following feedback is on the files you attached, one section per file and "
        "version.\n\n"
        f"## {label}\n\n"
        f"I've reviewed this document and have {pieces} of feedback:\n\n"
        f"{notes}---"
    )


def reply(*entries: str, words: str = "See my notes.") -> str:
    """The owner's reply: his words, then his notes on the told file."""
    return f"{words}\n\n{attached(LABEL, *entries)}"


def thread_of(inbox: FakePlannotator) -> str:
    """The thread of the night's told message."""
    sent, _ = inbox.messages[0]
    return sent.thread_id


def noted_on_second(state: Path, inbox: FakePlannotator) -> str:
    """The owner's reply with the note "too big, split it" on the verdict line of proposal 2:
    its id."""
    line = line_of(state, SECOND, "Verdict:")
    body = reply(comment(1, line, words_at(state, line), SPLIT))
    return inbox.owner_reply(thread_of(inbox), body)
