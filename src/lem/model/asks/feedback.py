"""The owner's feedback split in two: the part "Answers to your questions", which Lem reads by
its form, and everything else, which is his own words for the session's read (a note on the
text, a note on an attached file, a word to the agent).

A page's feedback is Plannotator's export (`exportAnnotations` of `packages/ui/utils/parser.ts`,
at the tag `v0.29.18`): a first heading `# ... Feedback`, the answers, his notes, and a closing
`---`; with nothing in it, the one line "No changes detected.". An Inbox reply is the body
Plannotator writes (`composeInboxReplyBody` of `packages/core/inbox-questions.ts`): a first line
"Answered 1 question.", his words, a line on the questions still open, then the answers, then
his notes on the messages and the files, each part under a heading of its own. The part of the
answers is its count line, then answers, each a `### ` heading and the lines under it up to a
blank line (`####` under a `### Your message` group of a reply); it ends at a heading of the first
or the second level, at the closing `---`, or at a line after a blank one that starts no answer.
The lines Plannotator writes for itself are taken out of the rest; any other line is his, so a
part Lem does not know reads as his words, never as nothing.
"""

import re

from lem.records.base import Frozen

SECTION = "## Answers to your questions"
# A line that ends the part of the answers: a heading of the first or the second level, or the
# closing line of a page's export.
UPPER = re.compile(r"#{1,2} \S.*|---")
# The line of the part of the answers that counts them.
COUNT = re.compile(r"\d+ of \d+ questions? answered\..*")
ANSWER = "###"
# The lines Plannotator writes outside the answers for itself, in a page's export and in a reply.
OWN = (
    re.compile(r"# .*Feedback"),
    re.compile(r"---"),
    re.compile(r"No changes detected\."),
    re.compile(
        r"(?:Answered \d+ questions?(?:, skipped \d+)?|Skipped \d+ questions?)\."
    ),
    re.compile(
        r"(?:No questions? answered yet|No new answers in this reply|You have \d+ other "
        r"questions? open in this thread)[;.] .*Don't re-ask .*"
    ),
)


class Parts(Frozen, frozen=True, kw_only=True):
    """The lines of the answers' part, None when the feedback has none, and the rest, his own
    words, empty when he wrote none."""

    answers: tuple[str, ...] | None
    rest: str


def plannotators(line: str) -> bool:
    """Whether `line` is one Plannotator writes outside the answers for itself."""
    return any(pattern.fullmatch(line.strip()) for pattern in OWN)


def rest_of(lines: list[str]) -> str:
    """The lines outside the answers with Plannotator's own taken out, as one text."""
    kept = [line for line in lines if not plannotators(line)]
    return "\n".join(kept).strip()


def ends(line: str, *, answering: bool) -> bool:
    """Whether `line` ends the part of the answers: past it, or, out of an answer, a line that
    starts none and is not the count."""
    if UPPER.fullmatch(line.strip()):
        return True
    words = line.strip()
    starts = line.startswith(ANSWER) or bool(COUNT.fullmatch(words))
    return not answering and bool(words) and not starts


def end_of(after: list[str]) -> int:
    """Where the part of the answers ends in `after`, the lines after its heading."""
    answering = False
    for index, line in enumerate(after):
        if ends(line, answering=answering):
            return index
        answering = line.startswith(ANSWER) or (answering and bool(line.strip()))
    return len(after)


def parts_of(text: str) -> Parts:
    """The answers' part of `text`, and the rest."""
    lines = text.split("\n")
    if SECTION not in lines:
        return Parts(answers=None, rest=rest_of(lines))
    start = lines.index(SECTION)
    after = lines[start + 1 :]
    end = end_of(after)
    outside = [*lines[:start], *after[end:]]
    return Parts(answers=tuple(after[:end]), rest=rest_of(outside))
