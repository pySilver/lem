"""The check of an ask's file before anything of it is written: its Markdown, the whole picture
of a page past the owner's yes, each picture it shows, and the old card question it asks again
(`model/asks/checks.py`). Each fault is one part of the refusal, which names them all at once.
"""

from typing import TYPE_CHECKING

from lem.app.asks import stored
from lem.kernel.errors import Refusal
from lem.model.asks import checks, kind, reading, waits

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
    """What the ask's Markdown lacks, and the whole picture of a page past the owner's yes."""
    found = list(checks.faults(parsed))
    if kind.kind_of(parsed) == "page" and kind.past_yes(record.task):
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
    return parsed
