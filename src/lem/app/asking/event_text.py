"""The document of a pick by time as Lem writes it at the pick (`model/decisions/event.py`):
the facts Lem holds, from the card's parts and the pick's decision, and a placeholder in each
of the two parts that the task's session writes. Lem writes it once, in the task's folder; the
session's later edits stand. One that Lem cannot write is left to the session, which
`lem land propose` asks for.
"""

from typing import TYPE_CHECKING

from lem.app.asking import saved, words
from lem.kernel import files
from lem.kernel.errors import Fault
from lem.model.decisions.event import BUILT, COST
from lem.model.owner import pick, picked
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asking.shape import Card, Option, Prompt
    from lem.records.decisions import Taken
    from lem.records.task import Task

RULING = """\
- **Approve**: merge the pull request.
- **Changes**: say what to change in the task's session, and the task goes on.
- **Start again another way**: `/lem drop {slug}`, then `/lem` with the request and the \
other option.
- **Drop**: `/lem drop {slug}`."""


def again(folder: Path, task: Task, decision: Taken) -> None:
    """Write the document of the pick `decision` again from the card it answered, when it is
    not there; nothing when the card's files do not read."""
    pages = [
        one.id.removeprefix("card:")
        for one in task.questions
        if one.answer is not None and one.answer.decision == decision.id
    ]
    if not pages:
        return
    try:
        card = saved.metadata(folder, pages[0])
    except Fault:
        return
    written(folder, card, decision.id)


def written(folder: Path, card: Card, number: int) -> None:
    """Write the document of the pick `number` in the task's folder `folder`, unless it is
    there."""
    task = tasks.read(folder.parents[1], folder.name).task
    decision = picked.of(task, number)
    if decision is None:
        return
    path = folder / picked.document(decision)
    if path.exists():
        return
    body = text(card.prompts[0], decision, folder.name).encode()
    try:
        files.publish(path, body)
    except OSError, Fault:
        return


def text(prompt: Prompt, decision: Taken, slug: str) -> str:
    """The document: what was asked, what Lem took, the two parts of the session, the ruling."""
    others = "\n".join(
        f"- **{inline(one.label)}**: {COST}"
        for one in prompt.options
        if one.label != decision.chose
    )
    parts = (
        f"# Lem took “{inline(decision.chose)}”: {inline(prompt.prompt)}",
        f"## What was asked\n\n{asked(prompt)}",
        f"## What Lem took\n\n{took(prompt, decision)}",
        f"## What was built on it\n\n{BUILT}",
        f"## The other options\n\n{others}",
        f"## The ruling\n\n{RULING.format(slug=slug)}\n",
    )
    return "\n\n".join(parts)


def asked(prompt: Prompt) -> str:
    """The card's question as its parts give it: what was agreed, the case, and each option
    with the end of its story, the recommended one with why."""
    case = words.numbered(tuple(map(inline, prompt.case)))
    options = "\n".join(map(line_of, prompt.options))
    agreed = inline(prompt.agreed or "")
    return f"**Question:** {inline(prompt.prompt)}\n\n**Agreed:** {agreed}\n\n{case}\n\n{options}"


def line_of(option: Option) -> str:
    """One option with the end of its story; the recommended one with why."""
    marked = f" (recommended: {inline(option.why or '')})" if option.recommended else ""
    subtitle = inline(option.subtitle or "")
    return f"- **{inline(option.label)}**{marked}: {subtitle}"


def took(prompt: Prompt, decision: Taken) -> str:
    """What Lem took, when, after how long, and how a later "no" of his undoes it."""
    stamp = decision.at.strftime(picked.STAMP)
    waited = pick.minutes(decision.waited or 0)
    chose = inline(decision.chose)
    said = f"“{chose}”, at {stamp}, after the card waited {waited} with no answer."
    return (
        f"{said} If the owner says no: {inline(prompt.undo)}" if prompt.undo else said
    )


def inline(part: str) -> str:
    """A one-line part of the card as text inside a line Lem writes, so that it cannot open an
    HTML comment or a tag that hides the rest of the document; it never starts a line, so it
    opens no heading, list or fence."""
    return part.replace("<", "&lt;")
