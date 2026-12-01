"""The whole picture that a card of a task past the owner's yes must hold, checked before the
page opens, as `lem decisions breaker` checks a breaker's document.

Past his yes a question comes back to him far from the task, so its one page brings the context
back: the case in numbered steps, two options or more, each with the end of its story in its gray
line, exactly one recommended with its reason, and what waits for the answer with what it
affects. Code checks that each part is there, not how it reads.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.asking import form
from lem.kernel.errors import Refusal
from lem.model.decisions import parts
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
        "case": "the case in two numbered steps or more, in `context` or `body`",
        "options": "two options or more, of which the owner picks one",
        "labels": (
            "a label of its own for each option, with no dash between spaces, so that the "
            "Inbox's `Recommended:` line names one choice"
        ),
        "ends": "the end of each option's story in its `subtitle`",
        "recommended": "exactly one option whose `recommended` is its reason",
        "waits": (
            "what waits for the answer: `stopped` or `holds`, one of the two and not both, "
            "with `stakes`"
        ),
    }
)
# The fewest numbered steps of the case, and the fewest options to choose from.
FEWEST = 2
# A dash between spaces, where the Inbox may cut a choice's label from its gray line.
DASHES = (" — ", " – ", " - ")
FIX = (
    "put the card up from a spec file, `lem ask ask SPEC`, written as `skills/lem-ask/SKILL.md` "
    "says under 'A question after the owner's yes' (`lem ask q` cannot carry its parts): the "
    "owner reads it far from the task, so it brings the context back"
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
        "case": parts.steps(prompt.context or "") >= FEWEST,
        "options": prompt.mode == "single" and len(options) >= FEWEST,
        "labels": labeled(prompt),
        "ends": all(option.subtitle for option in options),
        "recommended": len(recommended) == 1 and bool(recommended[0].why),
        "waits": waits(prompt),
    }
    return rules[part]


def waits(prompt: Prompt) -> bool:
    """Whether the question says what waits: one of `stopped` and `holds`, with `stakes`."""
    either = bool(prompt.stopped) != bool(prompt.holds)
    return either and bool(prompt.stakes)


def labeled(prompt: Prompt) -> bool:
    """Whether each option has a label of its own, as the Inbox reads it: no two the same
    in any case, and none with a dash between spaces."""
    labels = [option.label.strip().casefold() for option in prompt.options]
    unique = len(set(labels)) == len(labels)
    return unique and not any(map(cut, labels))


def cut(label: str) -> bool:
    """Whether the Inbox may cut the label at a dash between spaces."""
    return any(dash in label for dash in DASHES)
