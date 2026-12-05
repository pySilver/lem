"""The owner's notes on a Markdown file that a message of Lem's attached, as his Inbox reply
carries them: the part of the reply on that file, read entry by entry (`file_entries.py`).

Plannotator 0.29.18 writes the notes on attached files after his words and his answers
(`attachmentFeedback` of `packages/inbox/attachments.ts`, and `exportLinkedDocAnnotations` of
`packages/ui/utils/parser.ts`, source at the tag `v0.29.18`): the heading `# Feedback on the
attached files` (`INBOX_ATTACHMENT_FEEDBACK_TITLE` of `packages/core/inbox-review.ts`) after a
blank line, a line on what follows, then one `## PATH` part for each file and version, the path
from the project's folder when the file is in it, else whole, and ` (the version you sent)`
after it when his notes are on the version sent (`SENT_VERSION_SUFFIX`); the section ends with a
line `---`. The line numbers are the file's own, from 1. A part on another file, and the rest of
the reply, are not read here (`feedback.py` reads the answers).
"""

import re
from pathlib import PurePosixPath

from lem.model.asks.fenced_lines import outside, split, starts_of
from lem.model.asks.file_entries import FileNote, entries_of

TITLE = "# Feedback on the attached files"
CLOSE = "---"
PART = "## "
# A level-1 heading of the next part of the reply (the notes on a running app or a guided review).
NEXT = re.compile(r"# \S")
# What a file's heading adds when the notes are on a version that was sent, not on the file as
# it is now (`SENT_VERSION_SUFFIX` of `packages/inbox/attachments.ts`, v0.29.18).
VERSIONS = (
    " (the version you sent)",
    " (the version I first saw)",
    " (the version I sent)",
)

type Part = tuple[str, list[str]]


def opens(lines: list[str], index: int) -> bool:
    """Whether the line at `index` opens the reply's notes on attached files: their heading,
    first or after a blank line."""
    first = index == 0 or not lines[index - 1].strip()
    return first and lines[index].rstrip() == TITLE


def closes(line: str) -> bool:
    """Whether `line`, outside a fence, ends the notes on attached files."""
    return line.rstrip() == CLOSE or bool(NEXT.match(line))


def end_of(after: list[str]) -> int:
    """Where the notes on attached files end in the lines `after` their heading."""
    flags = outside(after)
    ends = [index for index, line in enumerate(after) if closes(line)]
    return next((index for index in ends if flags[index]), len(after))


def section_of(lines: list[str]) -> list[str]:
    """The lines of the reply's notes on attached files, after their heading; none when the
    reply has none."""
    heads = (index for index in range(len(lines)) if opens(lines, index))
    start = next(heads, None)
    if start is None:
        return []
    after = lines[start + 1 :]
    return after[: end_of(after)]


def parts_of(section: list[str]) -> list[Part]:
    """Each file's part of the section: its heading's path and the lines under it."""
    found = split(section, starts_of(section, PART))
    return [(heading.removeprefix(PART).rstrip(), under) for heading, under in found]


def named(label: str) -> str:
    """The file name of a part's heading, the version it adds taken off."""
    for version in VERSIONS:
        label = label.removesuffix(version)
    return PurePosixPath(label).name


def notes_on(body: str, name: str) -> tuple[FileNote, ...]:
    """The owner's notes in the reply `body` on the attached file named `name`, in their order;
    a fault for a part of that file in a form Lem does not read."""
    parts = parts_of(section_of(body.split("\n")))
    mine = (lines for label, lines in parts if named(label) == name)
    return tuple(note for lines in mine for note in entries_of(lines))
