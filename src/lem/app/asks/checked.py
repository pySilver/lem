"""The check of an ask's file before anything of it is written: its Markdown, the whole picture of a
page past the owner's yes that is no talk's, each picture it shows, and the old card question it
asks again (`model/asks/checks.py`). Each fault is one part of the refusal, which names them all at
once.

Each `<details>` fold of it closes (`words_read.balanced`). Then its length (`within`), counted on
the text as it is stored, after the line of its explainer and with each chart out of its fold
(`recorded.py`, `written`), before any write: the words the owner reads of each part of it
(`model/asks/word_parts.py`), past its first heading and, for a line, past what the terminal says
of its one question block (its marks, its prompt, its options and its `Recommended:` line), are
100 at most for its frame and 120 at most for each question (criterion 8 of
`docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`). Every other line of that
block counts. A line that is only its heading and those lines of its block counts none, so a bare
yes or no, or one question for his words, meets no limit; a file of prose around one bare yes or
no, which the Inbox sends whole, counts as a page (criteria 6 and 11 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import stored
from lem.kernel.errors import Refusal
from lem.model.asks import (
    blocks,
    checks,
    kind,
    place,
    reading,
    waits,
    word_parts,
    words_read,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

FIX = (
    "write the ask as Plannotator's question blocks (plannotator inbox --help, \"Asking the "
    'reviewer questions"): a first heading `# TITLE`; each block `:::question`, '
    "`:::question-multi` or `:::question-text`, ended by `:::`, with its question as its first "
    "line; each choice question with two options or more (`- [ ] LABEL`) and one "
    "`Recommended: LABEL`. A choice question whose options are not a bare Yes and No also holds, "
    "inside its block, a line of context after its question, a story of one run in two "
    "numbered steps or more with real names and values, each option as "
    "`- [ ] LABEL — pro: ...; cost: ...`, and a `Why:` line for its pick. Past the owner's yes a "
    "page also holds `Agreed: ...`, a numbered case, what he would see with each option "
    "(`- [ ] LABEL — WHAT HE SEES`), and `Holds up:` or `Stopped:` in each block. Then run this "
    "again"
)
WORDS_FIX = (
    "cut that part, or move its detail into a closed fold (a line `<details><summary>TITLE"
    "</summary>`, a blank line, the detail, a line `</details>`); a chart of a question stands "
    "just above its block, never in a fold. Put the ask again: nothing went out"
)


def text_of(path: Path) -> str:
    """The session's file; refused when it cannot be read."""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise Refusal(
            "ask-file",
            f"the ask's file {path} cannot be read: {error}",
            "write the ask's Markdown to a file, then name it with --file",
        ) from error


def replaced_fault(record: Record, replaces: str | None) -> list[str]:
    """The fault of `--replaces` that names no open card question of the task."""
    cards = sorted(wait.question for wait in waits.cards(record.task))
    if replaces is None or replaces in cards:
        return []
    listed = ", ".join(cards) or "it has none"
    return [f"--replaces {replaces} names no open card question of the task ({listed})"]


def faults_of(record: Record, parsed: reading.Parsed) -> list[str]:
    """What the ask's Markdown lacks, and the whole picture of a page past the owner's yes; a
    talk's page, which goes to his Inbox too (`Ask.at_mac`), is still a talk's and needs no
    such part."""
    found = list(checks.faults(parsed))
    task = record.task
    page = kind.kind_of(parsed) == "page"
    if page and kind.past_yes(task) and not place.at_mac(task, "page"):
        found.extend(checks.picture_faults(parsed))
    return found


def checked(
    record: Record, path: Path, text: str, replaces: str | None
) -> reading.Parsed:
    """The parts of the ask `text`, the file `path`; refused with each fault when it lacks
    one."""
    parsed = reading.read(text, str(path))
    found = [
        *faults_of(record, parsed),
        *stored.missing(text, path),
        *replaced_fault(record, replaces),
    ]
    if found:
        listed = "; ".join(found)
        raise Refusal("ask-markdown", f"{path} lacks: {listed}", FIX)
    words_read.balanced(text, f"{path}: the page", "ask-words")
    return parsed


def within(path: Path, text: str) -> None:
    """Refuse the ask `text`, the stored form of the file `path`, when a part of it holds more
    words outside its closed folds than its limit; each such part named at once."""
    parsed = reading.read(text, str(path))
    lines = text.split("\n")
    for index in unread_lines(lines, parsed):
        lines[index] = ""
    found = word_parts.over(word_parts.parts_of(lines, parsed.blocks))
    if found:
        listed = "; ".join(found)
        raise Refusal(
            "ask-words", f"{path}: {listed}, outside its closed folds", WORDS_FIX
        )


def unread_lines(lines: list[str], parsed: reading.Parsed) -> set[int]:
    """The places of the lines of an ask that its count leaves out: its first heading, and, of
    the one question block of a line, the lines the terminal says as one line."""
    unread: set[int] = set()
    if parsed.heading is not None:
        said = [index for index, line in enumerate(lines) if line.strip()]
        unread.add(said[0])
    if kind.kind_of(parsed) == "line":
        unread.update(blocks.said_lines(lines, parsed.blocks[0]))
    return unread
