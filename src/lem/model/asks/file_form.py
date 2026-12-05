"""Which lines of the owner's notes on attached files are Plannotator's own headings, told by
their form (Plannotator 0.29.18: `exportLinkedDocAnnotations` and `labelSummaryBlock` of
`packages/ui/utils/parser.ts`, at the tag `v0.29.18`).

Plannotator writes his words as he typed them, so a line of his may look like a file's heading or
the label summary's. A line is Plannotator's only in the form Plannotator writes it: a file's
heading `## PATH` has one blank line under it and then the part's first line (`OWN`, or its answers
or pictures); the label summary has only its list under it. Any other such line is his words.
`file_numbers.py` tells the entries' headings.
"""

import re

from lem.model.asks.fenced_lines import placed, starts_of

PART = "## "
# The first line of a file's part when it holds notes: how many, its replies taken in.
OWN = re.compile(r"I've reviewed this document and have (\d+) pieces? of feedback:")
# The first line of a file's part when it opens with his answers or with pictures.
FIRSTS = ("### Answers to your questions", "### Reference Images")
SUMMARY = "### Label Summary"
LABELED = re.compile(r"- \*\*.+\*\*: \d+")
# The lines under a file's heading that tell it: the blank line and the part's first line.
UNDER = 2


def opens_part(lines: list[str], index: int) -> bool:
    """Whether the line at `index` is a file's heading: `## `, one blank line under it, then
    the part's first line."""
    under = lines[index + 1 : index + 1 + UNDER]
    if not lines[index].startswith(PART) or len(under) < UNDER:
        return False
    blank, first = (line.strip() for line in under)
    if blank:
        return False
    return first in FIRSTS or OWN.fullmatch(first) is not None


def part_starts(lines: list[str]) -> list[int]:
    """Where each file's heading stands in the notes on attached files, outside a fence."""
    return [index for index, _ in placed(lines) if opens_part(lines, index)]


def summary_at(lines: list[str]) -> int:
    """Where the label summary starts in a file's part, which ends its notes: the last
    `### Label Summary` outside a fence with only its list under it; the part's end with none."""
    heads = [
        index for index in starts_of(lines, SUMMARY) if lines[index].rstrip() == SUMMARY
    ]
    if not heads:
        return len(lines)
    last = heads[-1]
    listed = [line.strip() for line in lines[last + 1 :]]
    if all(LABELED.fullmatch(line) for line in listed if line):
        return last
    return len(lines)
