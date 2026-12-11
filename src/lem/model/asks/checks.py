"""What an ask's Markdown lacks, each fault one line for the refusal
(`docs/plans/2026-12-04-questions-on-plannotator.md`, task 3).

Every ask has a first heading of its own and one question block or more, each closed, each with
its question, and the owner's Inbox reads each block from the same first line to the same last
line as Lem does (`inbox_blocks.py`); a choice question
(`:::question`, `:::question-multi`) has two options or more, each label its own, and one
`Recommended:` line that names the session's guess among them, which stands first among its
options (criterion 1: "the session's guess first"; the lead's decision 17 of the task:
Plannotator draws the choices in the file's order). A choice question whose options are not a bare
Yes and No holds what the owner needs to pick, inside its block (`form_faults`; criteria 4 and 7
of `docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`, its decision 5): a line of
context after its question, a story of one run in two numbered steps or more, each option a
`- [ ]` choice whose own line holds `pro: ...` and `cost: ...` after its label and a dash, and a
`Why:` line for its guess. A line, one bare yes or no or one question for his words, holds none
of them, and neither does a bare Yes and No on a page. Past
the owner's yes a page comes back to him far from the task, so it holds all he needs to decide:
the agreed outcome (`Agreed: ...`), a numbered case of two steps or more, what he would see with
each option, and for each question `Holds up:` or `Stopped:`. A chart where the logic branches
is the session's to judge: code cannot tell where the logic branches, so no check asks for one.
Code checks that each part is there, not how it reads.
"""

import re
from typing import TYPE_CHECKING

from lem.model.asks import blocks, choices, inbox_blocks, kind

if TYPE_CHECKING:
    from lem.model.asks.reading import Parsed

HEADING = "a first heading of its own: `# TITLE` as its first line"
NO_BLOCK = (
    "a question block: `:::question`, `:::question-multi` or `:::question-text`, "
    "ended by a `:::` line"
)
AGREED = "the agreed outcome, on a line `Agreed: ...`"
CASE = "a numbered case of two steps or more (`1. ...`, `2. ...`)"
WAITS = frozenset(("holds up", "stopped"))
FEWEST = 2
# The labels a `:::question-multi` recommends: `A, B and C`.
LISTED = re.compile(r"\s*,\s*|\s+and\s+")
# The pro and the cost on a choice's own line, after its label and a dash.
PRO = re.compile(r"\bpro:", re.IGNORECASE)
COST = re.compile(r"\bcost:", re.IGNORECASE)
WHY = "why"


def faults(parsed: Parsed) -> tuple[str, ...]:
    """What every ask needs and this one lacks, in the file's order."""
    found = [] if parsed.heading else [HEADING]
    if not parsed.blocks:
        found.append(NO_BLOCK)
    differ = inbox_blocks.fault(parsed.inbox, parsed.blocks)
    if differ:
        found.append(differ)
    for block in parsed.blocks:
        found.extend(block_faults(block))
    return tuple(found)


def block_faults(block: blocks.Read) -> list[str]:
    """What one block lacks."""
    name = blocks.named(block)
    found = [] if block.closed else [f"{name} has no `:::` line that ends it"]
    if block.prompt is None:
        found.append(f"block {block.number} has no question: its first line of words")
    if block.block != "question-text":
        found.extend(choice_faults(name, block))
        if not kind.bare_yes_no(block):
            found.extend(form_faults(block))
    return found


def choice_faults(name: str, block: blocks.Read) -> list[str]:
    """What a choice question lacks: its options, and the one guess among them."""
    labels = [choice.label for choice in block.choices]
    found = []
    if len(labels) < FEWEST:
        found.append(
            f"{name} has {len(labels)} options: a choice gives two or more "
            "(`- [ ] LABEL`), and a question in words is `:::question-text`"
        )
    if len({label.casefold() for label in labels}) != len(labels):
        found.append(f"{name} names one option twice")
    if len(block.recommended) != 1:
        found.append(
            f"{name} has {len(block.recommended)} `Recommended:` lines: one names the "
            "session's guess"
        )
    elif not recommends(block, labels):
        found.append(
            f"{name}: `Recommended: {block.recommended[0]}` names no option of it"
        )
    elif not guess_first(block, labels):
        found.append(
            f"{name}: its guess, `Recommended: {block.recommended[0]}`, stands first "
            "among its options"
        )
    return found


def form_faults(block: blocks.Read) -> list[str]:
    """What a choice question of a page lacks of what the owner needs to pick: its context,
    its numbered story, each option's pro and cost on a `- [ ]` choice's own line, and the
    `Why:` of its guess; each fault named by the question's number."""
    name = f"question {block.number}"
    found = [] if block.context else [f"{name}: no context: a line after its question"]
    if block.steps < FEWEST:
        found.append(
            f"{name}: no numbered story: one run in two steps or more, with real names "
            "and values (`1. ...`, `2. ...`)"
        )
    unweighed = [choice.label for choice in block.choices if not weighed(choice)]
    bare = ", ".join(unweighed)
    if bare:
        found.append(
            f"{name}: no pros and cons for {bare}: each option is "
            "`- [ ] LABEL — pro: ...; cost: ...`"
        )
    if WHY not in block.own:
        found.append(f"{name}: no `Why:` line for its `Recommended:` pick")
    return found


def weighed(choice: choices.Choice) -> bool:
    """Whether `choice` is a `- [ ]` choice whose own line holds its pro and its cost."""
    said = choice.said
    weights = (PRO.search(said), COST.search(said))
    return choice.boxed and all(weights)


def recommends(block: blocks.Read, labels: list[str]) -> bool:
    """Whether the block's `Recommended:` line names its options: one of them, or for a
    `:::question-multi` each of a list."""
    said = block.recommended[0]
    if said in labels:
        return True
    named = [one for one in LISTED.split(said) if one]
    return block.block == "question-multi" and all(one in labels for one in named)


def guess_first(block: blocks.Read, labels: list[str]) -> bool:
    """Whether the options the block's `Recommended:` line names come first, before the
    others."""
    said = block.recommended[0]
    listed = list(filter(None, LISTED.split(said)))
    named = [said] if said in labels else listed
    first = labels[: len(named)]
    return set(first) == set(named)


def picture_faults(parsed: Parsed) -> tuple[str, ...]:
    """What a page past the owner's yes lacks of the whole picture."""
    found = [] if parsed.agreed else [AGREED]
    if parsed.numbered < FEWEST:
        found.append(CASE)
    for block in parsed.blocks:
        name = blocks.named(block)
        if not all(choice.described for choice in block.choices):
            found.append(
                f"{name}: what the owner would see with each option "
                "(`- [ ] LABEL — WHAT HE SEES`)"
            )
        if not WAITS.intersection(block.own):
            found.append(f"{name}: `Holds up: WORK` or `Stopped: WHY`")
    return tuple(found)
