"""The acts a brainstorm's companion proves with the owner's typed word
(`docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md`, task 1, the join; plan talk
question 3, the personas' pick).

A companion sets no `LEM_TASK`, and its first prompt names the task's `brainstorm-brief.md`
(`claude_transcript.BRAINSTORM`). That brief holds its task for two kinds of act only: a decision
on no breaker logged without `--task-session` (the brainstorm's pick and the ways he refused are
such decisions, and any other one is too, as in any session of no task), and his answer to an ask
that the companion itself sent, its ways page, which `lem ask took --typed` takes. His yes or No
to the criteria, his answer to a question the task's own session put (the interview's), a
decision logged with `--task-session` and every other act are refused there, with the fix of a
session of no task: a companion he resumes after it closed answers no question of the interview.
A session that holds the task by `LEM_TASK`, a launch line, a mark or a line of the record is no
companion, also when a brief names the task too.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import identity
from lem.kernel.errors import Refusal
from lem.model.owner import placed

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.app.owner.word import Act
    from lem.records.base import Moment


def check(
    act: Act,
    placing: placed.Placing,
    moments: Mapping[str, Moment],
    own: frozenset[str],
    environ: Mapping[str, str],
) -> None:
    """Refuse `act` in a session that holds its task by a brainstorm's brief only (the names
    of `placing`, read with the moment each task opened, `moments`; `own`, the tasks it holds
    by `LEM_TASK` or the record) when the companion does not prove it (`proves`)."""
    briefed = placed.briefed(placing, moments) - own
    if act.task in briefed and not proves(act, environ):
        raise refused(act)


def proves(act: Act, environ: Mapping[str, str]) -> bool:
    """Whether a brainstorm's companion, which holds the task of `act` by its brief only,
    proves `act`: a decision on no breaker that needs no task's session (the brainstorm's pick,
    a way he refused; `decisions.owner_word.act_of` marks only such a decision `note_proves`),
    or his answer to an ask that this same session sent (`Act.sender`, the ways page)."""
    if act.held:
        return act.sender is not None and act.sender == identity.current(environ)
    return act.kind == "question" and act.note_proves


def refused(act: Act) -> Refusal:
    """The refusal of a typed word in a brainstorm's companion for an act it does not prove,
    with the fix of a session of no task."""
    return Refusal(
        "owner-word-no-task",
        f"this session is the brainstorm's companion of {act.task}, and the owner's words in "
        "it prove only the brainstorm's pick, the ways he refused and his answers to its own "
        f"asks: {act.what} is refused, since only the session of {act.task} proves it",
        task_session_fix(act),
    )


def task_session_fix(act: Act) -> str:
    """The fix of a typed word refused for an act that only the session of its task proves:
    that session, his reply in the task's Inbox thread, or for the criteria his answer on
    Lem's page."""
    page = ""
    if act.kind == "criteria":
        page = " or his answer on Lem's page with --source page"
    return (
        f"run it from the session of {act.task} with his words there, or give the id of his "
        f"reply in the Inbox thread of {act.task} with --reply ID{page}"
    )
