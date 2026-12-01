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
ONE = "one question with options, not several (no `questions` list)"
# Each part of the one question by its name, and what the card must hold for it, in the order
# the page shows them.
PARTS = MappingProxyType(
    {
        "agreed": "`agreed`, what was agreed",
        "case": "`case`, the steps of what was found, two or more",
        "options": "two options or more, of which the owner picks one",
        "labels": (
            "a label of its own for each option, with no dash between spaces, where the "
            "Inbox cuts a label from its gray line"
        ),
        "ends": "the end of each option's story in its `subtitle`",
        "recommended": "exactly one option whose `recommended` is its reason",
        "waits": "exactly one of `stopped` and `holds`, and `stakes`",
        "lines": "each part on one line (all but `chart`)",
    }
)
# The fewest steps of the case, and the fewest options to choose from.
FEWEST = 2
# A dash of any kind with white space of any kind on each side (a no-break space too), where the
# Inbox cuts a choice's label from its gray line (`plannotator inbox --help`, "Choices").
CUT = re.compile(r"\s[\-\u2010-\u2015\u2212]\s")
FIX = (
    "put the card up from a spec file with `lem ask ask SPEC` (`lem ask q` cannot carry its "
    'parts), its question with the parts {"agreed": "...", "case": ["...", "..."], "chart": '
    '"flowchart ...", "options": [{"label": "...", "subtitle": "how the story ends", '
    '"recommended": "why"}, ...], "holds": ["..."] or "stopped": "...", "stakes": "..."}, as '
    "`skills/lem-ask/SKILL.md` says under 'A question after the owner's yes'"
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
        "agreed": bool(prompt.agreed),
        "case": len(prompt.case) >= FEWEST,
        "options": prompt.mode == "single" and len(options) >= FEWEST,
        "labels": labeled(prompt),
        "ends": all(option.subtitle for option in options),
        "recommended": len(recommended) == 1 and bool(recommended[0].why),
        "waits": waits(prompt),
        "lines": all(map(words.one_line, words.parts(prompt))),
    }
    return rules[part]


def waits(prompt: Prompt) -> bool:
    """Whether the question says what waits: one of `stopped` and `holds`, with `stakes`."""
    either = bool(prompt.stopped) != bool(prompt.holds)
    return either and bool(prompt.stakes)


def labeled(prompt: Prompt) -> bool:
    """Whether each option has a label of its own, as the Inbox reads it: no two the same
    in any case, and none that the Inbox would cut."""
    labels = [option.label.strip().casefold() for option in prompt.options]
    unique = len(set(labels)) == len(labels)
    return unique and not any(CUT.search(label) for label in labels)
