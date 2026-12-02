"""The whole picture that a card of a task past the owner's yes must hold, checked before the
page opens, as `lem decisions breaker` checks a breaker's document.

Past his yes a question comes back to him far from the task, so its one page brings the context
back. It gives the picture as parts of the question, each one line, from which Lem builds the
page and the Inbox's text itself: what was agreed, the case in steps, a chart, two options or
more each with the end of its story in its gray line, exactly one recommended with its reason,
and what waits for the answer with what it affects. Code checks that each part is there, not how
it reads.
"""

import re
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.asking import form, words
from lem.kernel.errors import Refusal
from lem.model.owner import after_yes
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asking.shape import Prompt

# What a card of several questions lacks: the one question it must be.
ONE = "one question, not several (a `questions` list of one is fine)"
# Each part of the one question by its name, and what the card must hold for it, in the order
# the page shows them.
PARTS = MappingProxyType(
    {
        "prompt": (
            "`prompt`, a plain question on one line, which opens with no list or task marker, "
            "no `:::` and no line of the block's own (`Recommended:`, `Why:`, `Stakes:`, "
            "`Holds up:`, `Stopped:`)"
        ),
        "agreed": "`agreed`, what was agreed",
        "case": "`case`, the steps of what was found, two or more",
        "options": "two options or more, of which the owner picks one",
        "labels": (
            "a label of its own for each option, not blank, which holds no separator the "
            "Inbox cuts a label at (' — ', ' – ', ' - ') and does not end with the dash of one"
        ),
        "ends": "the end of each option's story in its `subtitle`",
        "recommended": "exactly one option whose `recommended` is its reason",
        "waits": "exactly one of `stopped` and `holds`, and `stakes`",
        "next": (
            "exactly one of `undo`, how a later no of the owner undoes what the task does "
            "next on the recommended option, and `irreversible`, what that step destroys "
            "while the build runs (what a merge would cause later is no such step)"
        ),
        "lines": "each part on one line (all but `chart`)",
    }
)
# The fewest steps of the case, and the fewest options to choose from.
FEWEST = 2
# The separators at which the Inbox cuts a choice's label from its gray line: Lem writes
# `LABEL — SUBTITLE` (`addons/inbox/card_lines.py`), and the Inbox reads the label up to the
# first of these. `plannotator inbox --help` ("Asking the reviewer questions", read 2026-12-02)
# shows " — " and " - "; the third review of step 2a counted three in the installed parser, and
# " – " is the third by inference: its compiled source was not readable here.
SEPARATORS = (" — ", " – ", " - ")
# The first line of a block's own that a prompt may not open with: a list or task marker, the
# end of a block, or a line that Lem writes in the block.
CONTROL = re.compile(
    r"^\s*([-*+]\s|\d+[.)]\s|:::|(recommended|why|stakes|holds up|stopped)\s*:)",
    re.IGNORECASE,
)
FIX = (
    "put the card up from a spec file with `lem ask ask SPEC` (`lem ask q` cannot carry its "
    "parts); its question holds the parts as in this sample, where `chart` is optional and "
    "`stopped` (a string) takes the place of `holds` when nothing can go on, and "
    "`irreversible` (a string) the place of `undo` when the next step destroys something "
    "while the build runs: "
    '{"prompt": "Which one?", "agreed": "...", "case": ["...", "..."], "chart": '
    r'"flowchart LR\n  A --> B", "options": [{"label": "A", "subtitle": "how the story ends", '
    '"recommended": "why"}, {"label": "B", "subtitle": "how the story ends"}], "holds": '
    '["..."], "stakes": "...", "undo": "..."} (`skills/lem-ask/SKILL.md`, "A question after '
    "the owner's yes\")"
)


def check(spec: form.Spec, folder: Path) -> None:
    """Refuse a card of the task in `folder`, past the owner's yes, that lacks a part of the
    picture; a card of a task in its shape passes as it is."""
    record = tasks.read(folder.parents[1], folder.name)
    if not after_yes.after_yes(record.task):
        return
    lacked = missing(form.prompts_of(spec))
    if lacked:
        slug, listed = record.task.slug, "; ".join(lacked)
        raise Refusal(
            "ask-picture",
            f"the task {slug} is past the owner's yes, and its card lacks {listed}",
            FIX,
        )


def missing(prompts: tuple[Prompt, ...]) -> list[str]:
    """What each part needs that the card's questions do not hold, in the order of `PARTS`."""
    if len(prompts) != 1:
        return [ONE]
    prompt = prompts[0]
    return [needs for part, needs in PARTS.items() if not holds(part, prompt)]


def holds(part: str, prompt: Prompt) -> bool:
    """Whether the card's one question holds the part `part`."""
    options = prompt.options
    recommended = [option for option in options if option.recommended]
    rules = {
        "prompt": asked(prompt.prompt),
        "agreed": bool(prompt.agreed),
        "case": len(prompt.case) >= FEWEST,
        "options": prompt.mode == "single" and len(options) >= FEWEST,
        "labels": labeled(prompt),
        "ends": all(option.subtitle for option in options),
        "recommended": len(recommended) == 1 and bool(recommended[0].why),
        "waits": waits(prompt),
        "next": bool(prompt.undo) != bool(prompt.irreversible),
        "lines": all(map(words.one_line, words.parts(prompt))),
    }
    return rules[part]


def waits(prompt: Prompt) -> bool:
    """Whether the question says what waits: one of `stopped` and `holds`, with `stakes`."""
    either = bool(prompt.stopped) != bool(prompt.holds)
    return either and bool(prompt.stakes)


def asked(question: str) -> bool:
    """Whether the prompt is a plain question on one line that opens no line of the block's
    own."""
    plain = question.strip() and words.one_line(question)
    return bool(plain) and CONTROL.match(question) is None


def labeled(prompt: Prompt) -> bool:
    """Whether each option has a label of its own, as the Inbox reads it: none blank, no two
    the same in any case, and each read back whole from the line Lem writes."""
    labels = [option.label.strip() for option in prompt.options]
    folded = {label.casefold() for label in labels}
    unique = len(folded) == len(labels)
    return unique and all(map(whole, labels))


def whole(label: str) -> bool:
    """Whether the Inbox reads `label` back whole from `LABEL — SUBTITLE`: not blank, no
    separator in it, and no dash at its end that would make one with the space Lem adds."""
    written = f"{label} — "
    cut = min(
        written.find(separator) for separator in SEPARATORS if separator in written
    )
    return bool(label) and cut == len(label)
