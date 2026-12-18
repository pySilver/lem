"""The owner's feedback split in two: "Answers to your questions", which Lem reads by its form,
and every line outside it that Plannotator did not write, so that even an unknown part reaches
the session as the owner's words.

A page uses `exportAnnotations` and a reply `composeInboxReplyBody` (Plannotator `v0.29.18`).
The answers follow a count line under `### ` headings, one level deeper under `### Your message`.
The part ends at a higher heading, at the closing `---` or at a blank line followed by no answer.

`plannotator annotate EXPLAINER.html page.md` puts each file under `## PATH` (Plannotator
0.29.29, measured 2026-12-11). The page's answers there read one level up, and an empty file
heading drops. Only an export with both its heading and its notice of several files reads so,
since an Inbox reply can look the same (`file_notes.py`).
"""

import re

from lem.records.base import Frozen

SECTION = "## Answers to your questions"
# The same part in the part of one file of a review of several files: one level deeper.
FILED = f"#{SECTION}"
# The first heading of a page's export.
TITLE = re.compile(r"# .*Feedback")
# The line a review of several files writes under its first heading.
SEVERAL = (
    "The following feedback is on the files under review, one section per file, in the "
    "order they were given for review."
)
# The heading of one file's part in a review of several files.
PATH_HEADING = re.compile(r"## \S.*")
# A heading, and its marks.
HEADING = re.compile(r"(?P<marks>#+) \S.*")
# The closing line of a page's export.
CLOSE = "---"
# The line of the part of the answers that counts them.
COUNT = re.compile(r"\d+ of \d+ questions? answered\..*")
# The lines Plannotator writes outside the answers for itself, in a page's export and in a reply.
OWN = (
    TITLE,
    re.compile(CLOSE),
    re.compile(r"No changes detected\."),
    re.compile(re.escape(SEVERAL)),
    re.compile(
        r"(?:Answered \d+ questions?(?:, skipped \d+)?|Skipped \d+ questions?)\."
    ),
    re.compile(
        r"(?:No questions? answered yet|No new answers in this reply|You have \d+ other "
        r"questions? open in this thread)[;.] .*Don't re-ask .*"
    ),
)


# The lines of the part of the answers, and the lines outside it.
type Cut = tuple[list[str], list[str]]


class Parts(Frozen, frozen=True, kw_only=True):
    """The lines of the answers' part, None when the feedback has none, and the rest, his own
    words, empty when he wrote none."""

    answers: tuple[str, ...] | None
    rest: str


def plannotators(line: str) -> bool:
    """Whether `line` is one Plannotator writes outside the answers for itself."""
    return any(pattern.fullmatch(line.strip()) for pattern in OWN)


def unfiled(lines: list[str]) -> list[str]:
    """The lines of a review of several files with each file's heading left out whose part,
    up to the next file's heading, holds only blank lines: read from the last line up."""
    kept: list[str] = []
    said_below = False
    for line in reversed(lines):
        heading = bool(PATH_HEADING.fullmatch(line))
        if said_below or not heading:
            kept.append(line)
        said_below = not heading and (said_below or bool(line.strip()))
    kept.reverse()
    return kept


def rest_of(lines: list[str]) -> str:
    """The lines outside the answers with Plannotator's own taken out, as one text."""
    kept = [line for line in lines if not plannotators(line)]
    if several(lines):
        kept = unfiled(kept)
    return "\n".join(kept).strip()


def level_of(line: str) -> int:
    """The level of the heading `line`; 0 for a line that is no heading."""
    found = HEADING.fullmatch(line.strip())
    return len(found["marks"]) if found else 0


def opens(line: str, depth: int) -> bool:
    """Whether `line` starts an answer of the part whose heading is of the level `depth`."""
    return line.startswith("#" * (depth + 1))


def ends(line: str, *, answering: bool, depth: int) -> bool:
    """Whether `line` ends the part of the answers, whose heading is of the level `depth`:
    past it, or, out of an answer, a line that starts none and is not the count."""
    words = line.strip()
    if 0 < level_of(line) <= depth or words == CLOSE:
        return True
    starts = opens(line, depth) or bool(COUNT.fullmatch(words))
    return not answering and bool(words) and not starts


def end_of(after: list[str], depth: int) -> int:
    """Where the part of the answers ends in `after`, the lines after its heading of the level
    `depth`."""
    answering = False
    for index, line in enumerate(after):
        if ends(line, answering=answering, depth=depth):
            return index
        answering = opens(line, depth) or (answering and bool(line.strip()))
    return len(after)


def lifted(line: str, depth: int) -> str:
    """`line` of the part of the answers whose heading is of the level `depth`, with a heading
    of its answers as one of a page of one file writes it."""
    return line[depth - 2 :] if opens(line, depth) else line


def lifted_all(lines: list[str], depth: int) -> tuple[str, ...]:
    """The lines of the part of the answers whose heading is of the level `depth`, each
    `lifted`."""
    return tuple(lifted(line, depth) for line in lines)


def several(lines: list[str]) -> bool:
    """Whether `lines` are the export of a page's review of several files: its first heading,
    and the line that says so; never an Inbox reply."""
    if not lines or TITLE.fullmatch(lines[0]) is None:
        return False
    return SEVERAL in lines


def heading_of(lines: list[str]) -> str | None:
    """The heading of the part of the answers in `lines`: of a page of one file or of a reply,
    or of the page's part in a review of several files; None when there is none."""
    if SECTION in lines:
        return SECTION
    return FILED if several(lines) and FILED in lines else None


def split_at(lines: list[str], start: int, depth: int) -> Cut:
    """The lines of the part of the answers whose heading, of the level `depth`, is at `start`
    in `lines`, and the lines outside it, its heading left out."""
    after = lines[start + 1 :]
    end = end_of(after, depth)
    outside = [*lines[:start], *after[end:]]
    return after[:end], outside


def parts_of(text: str) -> Parts:
    """The answers' part of `text`, and the rest."""
    lines = text.split("\n")
    heading = heading_of(lines)
    if heading is None:
        return Parts(answers=None, rest=rest_of(lines))
    depth = level_of(heading)
    inside, outside = split_at(lines, lines.index(heading), depth)
    return Parts(answers=lifted_all(inside, depth), rest=rest_of(outside))


def said(text: str | None) -> str:
    """The feedback `text` as it is, or empty when it holds nothing of his: no part of answers and
    only the lines Plannotator writes for itself, as an export of an Approve with no pick and no
    note may.
    """
    whole = text or ""
    parts = parts_of(whole)
    return whole if parts.answers is not None or parts.rest else ""
