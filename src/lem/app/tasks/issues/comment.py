"""The one comment of a task's end on its issue. Its last line is Lem's own, `lem: SLUG landed`
(`dropped`, `answered`), and before it posts, the issue's comments are read for that line: a
session cut off after the post posts no second one, and only writes the step down.

The prune deletes an ended task whole after `state.keep_days`, and a new task may then take its
slug, while the old task's comment stays on the issue. So a landing's comment counts as the
task's own only when it holds the line of the task's own pull request too (`words.pull_head`);
an end with no pull request on record, a drop or an answer, is known by its last line alone.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from lem.app.tasks.issues.words import pull_head

if TYPE_CHECKING:
    from lem.app.tasks.issues.run import Run
    from lem.records.record import Record
    from lem.records.tickets import TicketAct

type EndStep = Literal["land", "drop", "answer"]

LAND: EndStep = "land"

# The step written down for each end's comment, and the last word of its last line.
COMMENTED: MappingProxyType[str, TicketAct] = MappingProxyType(
    {LAND: "commented", "drop": "dropped", "answer": "answered"}
)
LAST_WORD = MappingProxyType({LAND: "landed", "drop": "dropped", "answer": "answered"})


def marker_of(record: Record, step: EndStep) -> str:
    """The last line of the comment of `step` of the task of `record`: `lem: SLUG WORD`."""
    slug, word = record.task.slug, LAST_WORD[step]
    return f"lem: {slug} {word}"


def last_line(text: str) -> str:
    """The last line of `text` that is not empty, stripped."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[-1] if lines else ""


def own(text: str, record: Record, step: EndStep) -> bool:
    """Whether a comment on the issue is the comment of `step` of the task of `record`: its last
    line is `lem: SLUG WORD`, and a landing's with a pull request on record holds a line that
    starts with that pull request's (`words.pull_head`)."""
    if last_line(text) != marker_of(record, step):
        return False
    head = pull_head(record) if step == LAND else None
    if head is None:
        return True
    return any(line.strip().startswith(head) for line in text.splitlines())


def commented(run: Run, step: EndStep, words: str) -> None:
    """Post the comment of `step` with `words`, unless it is written down or on the issue
    already; then write it down."""
    act = COMMENTED[step]
    if act in run.acts:
        return
    marker = marker_of(run.record, step)
    found = run.issues.comments(run.repo, run.number)
    if not any(own(comment.text, run.record, step) for comment in found):
        run.issues.comment(run.repo, run.number, f"{words}\n\n{marker}\n")
        run.did.append("posted the comment")
    run.write(act)
