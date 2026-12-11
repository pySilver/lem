"""The check of an ask's file before anything of it is written: its Markdown, the whole picture of a
page past the owner's yes that is no talk's, each picture it shows, and the old card question it
asks again (`model/asks/checks.py`). Each fault is one part of the refusal, which names them all at
once.

Then its length: the words the owner reads of it (`model/asks/words_read.py`), past its first
heading and, for a line, past what the terminal says of its one question block (its marks, its
prompt, its options and its `Recommended:` line), are 300 at most, and each `<details>` fold of it
closes (`words_read.balanced`). Every other line of that block counts. A line that is only its
heading and those lines of its block counts none, so a bare yes or no, or one question for his
words, meets no limit; a file of prose around one bare yes or no, which the Inbox sends whole,
counts as a page (criteria 6 and 11 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import stored
from lem.kernel.errors import Refusal
from lem.model.asks import blocks, checks, kind, place, reading, waits, words_read

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

FIX = (
    "write the ask as Plannotator's question blocks (plannotator inbox --help, \"Asking the "
    'reviewer questions"): a first heading `# TITLE`; each block `:::question`, '
    "`:::question-multi` or `:::question-text`, ended by `:::`, with its question as its first "
    "line; each choice question with two options or more (`- [ ] LABEL`) and one "
    "`Recommended: LABEL`. Past the owner's yes a page also holds `Agreed: ...`, a numbered "
    "case, what he would see with each option (`- [ ] LABEL — WHAT HE SEES`), and `Holds up:` "
    "or `Stopped:` in each block. Then run this again"
)
WORDS_FIX = (
    "cut that text, or move its detail into a closed fold (a line `<details><summary>TITLE"
    "</summary>`, a blank line, the detail, a line `</details>`), and put the ask again: nothing "
    "went out"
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
    count = counted_of(text, parsed)
    if count > words_read.WHOLE:
        raise Refusal(
            "ask-words",
            f"{path}: the page has {count} words outside its closed folds, "
            f"{words_read.WHOLE} at most",
            WORDS_FIX,
        )
    return parsed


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


def counted_of(text: str, parsed: reading.Parsed) -> int:
    """The words the owner reads of the ask `text`, past its first heading and, when it is a
    line, past the lines of its one question block that the terminal says."""
    lines = text.split("\n")
    for index in unread_lines(lines, parsed):
        lines[index] = ""
    return words_read.counted("\n".join(lines))
