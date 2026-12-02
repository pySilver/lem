"""A card past the owner's yes in his Inbox: Lem builds the whole text from the parts of the
card's picture, each one line but the chart, and exports none of the page's free words.

Above the question block: "Agreed: ...", the steps of the case as a numbered list, and the chart
in a fence that its source cannot close. In the block: the question, the line of what waits for
the answer and the Inbox's own lines of it (`Stakes:`, `Stopped:`, `Holds up:`) while the
task's record keeps that line, each option with the end of its story, and the recommended one
with why (`Recommended:`, `Why:`), as `plannotator inbox --help` gives them ("Only in the
Inbox", "Decision lines and picture choices", read 2026-12-01). A page with free words of its
own ends with one line that says the card in the task's session shows more.
"""

import re
from typing import TYPE_CHECKING

from lem.addons.inbox import card_lines
from lem.app.asking import words

if TYPE_CHECKING:
    from lem.app.asking.shape import Prompt

# The fewest backticks of a fence.
FENCE = 3


def sayable(prompt: Prompt) -> bool:
    """Whether the card is a choice of one, every part that the text puts on a line is one
    line, and each label holds words."""
    lines = all(map(words.one_line, words.parts(prompt)))
    labels = all(option.label.strip() for option in prompt.options)
    return prompt.mode == card_lines.SINGLE and lines and labels


def question(prompt: Prompt, meanwhile: str | None) -> str:
    """The text of the card: the picture above the block, the block, and the line that sends
    him to the page for its free words."""
    parts = [prompt.prompt, *waits(prompt, meanwhile)]
    parts.append(card_lines.choices(prompt.options))
    marked = card_lines.recommended(prompt)
    if marked is not None:
        parts.append(f"Recommended: {marked.label}")
        parts.extend([f"Why: {marked.why}"] if marked.why else [])
    body = "\n\n".join(parts)
    said = [*above(prompt), f":::question\n{body}\n:::"]
    if prompt.context:
        said.append(words.MORE)
    return "\n\n".join(said)


def above(prompt: Prompt) -> list[str]:
    """What was agreed, the steps of the case, and the chart in its fence."""
    said = [f"Agreed: {prompt.agreed}", words.numbered(prompt.case)]
    if prompt.chart:
        fence = fence_of(prompt.chart)
        said.append(f"{fence}mermaid\n{prompt.chart}\n{fence}")
    return said


def waits(prompt: Prompt, meanwhile: str | None) -> list[str]:
    """The line of what waits, then the Inbox's own lines of it, while the task's record keeps
    the line (past the owner's yes): none before it."""
    if meanwhile is None:
        return []
    said = [meanwhile]
    if prompt.stakes:
        said.append(f"Stakes: {prompt.stakes}")
    if prompt.stopped:
        said.append(f"Stopped: {prompt.stopped}")
    if prompt.holds:
        named = "; ".join(prompt.holds)
        said.append(f"Holds up: {named}")
    return said


def fence_of(source: str) -> str:
    """A fence of backticks that no line of `source` can close: one longer than its longest
    run of backticks, and three at least."""
    runs = re.findall("`+", source)
    longest = max((len(run) for run in runs), default=0)
    return "`" * max(FENCE, longest + 1)
