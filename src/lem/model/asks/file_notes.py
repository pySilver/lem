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

Plannotator writes his words as he typed them, so a line `---` or `# ...` of his own stands in the
section too. The section's `---` is the one that the end of the reply, or a part Plannotator writes
after the section (`FOLLOWERS`), follows; a `---` that his words follow is his. A `---` that an
unknown level-1 heading follows is a fault, never a guess: it may be his words or a new part of the
reply, and a guess could end his notes early or read another part as his note. So is a section
with no such `---`, as after a fence of his that he did not close. A `## ` line starts a file's
part only in the form `file_form.py` tells; in any other form it is his words.
"""

import re
from pathlib import PurePosixPath

from lem.kernel.errors import Fault
from lem.model.asks.fenced_lines import outside, split
from lem.model.asks.file_entries import FileNote, entries_of
from lem.model.asks.file_form import PART, part_starts

TITLE = "# Feedback on the attached files"
CLOSE = "---"
# A level-1 heading, which may start the next part of the reply.
NEXT = re.compile(r"# \S")
# What Plannotator 0.29.18 writes after the section, one blank line below its `---`: the notes on a
# running app (`INBOX_LIVE_SITE_FEEDBACK_TITLE`), on a guided review (`INBOX_GUIDE_FEEDBACK_TITLE`,
# both of `packages/core/inbox-review.ts`), and the skills his notes name (`skillsReferencedHeading`
# of `packages/core/skill-reference-block.ts`, which `withSkillsBlock` puts last).
FOLLOWERS = (
    "# Feedback on your running app",
    "# Feedback on the guided review",
    "**Skills referenced**",
)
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


def closes(after: list[str], index: int) -> bool:
    """Whether the line `---` at `index`, outside a fence, is the one that ends the notes on
    attached files: the reply's end, or a part Plannotator writes after them, is the first line
    under it that is not blank; a fault when an unknown level-1 heading is."""
    under = (line for line in after[index + 1 :] if line.strip())
    below = next(under, None)
    if below is None or below.startswith(FOLLOWERS):
        return True
    if NEXT.match(below):
        known = ", ".join(FOLLOWERS)
        raise Fault(
            f"the owner's reply has a line {CLOSE!r} with the heading {below!r} under it in "
            f"his notes on attached files, and Lem cannot tell whether his notes end there; "
            f"Plannotator 0.29.18 writes only {known} after them"
        )
    return False


def end_of(after: list[str]) -> int:
    """Where the notes on attached files end in the lines `after` their heading: at the
    section's own `---`, never at a line of the owner's words; a fault with none."""
    flags = outside(after)
    ends = (
        index
        for index, line in enumerate(after)
        if flags[index] and line.rstrip() == CLOSE and closes(after, index)
    )
    end = next(ends, None)
    if end is None:
        raise Fault(
            f"the owner's reply has no line {CLOSE!r} outside a fence that ends his notes on "
            f"attached files, so Lem cannot tell where they end"
        )
    return end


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
    found = split(section, part_starts(section))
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
