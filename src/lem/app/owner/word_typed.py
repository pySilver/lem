"""The typed proof of the owner's word: one whole sentence of a message he typed in the Claude Code
session or the Codex CLI thread that runs the command
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 1; criteria 2, 3 and 5,
decisions 5, 24 and 28).

The session's turns are his typed prompts and the messages he sent while a turn ran, read as the
reader of his words reads them (`adapters/claude_typed.py`, `own_turns`): no scheduled, peer or
plugin turn, no task's notification, not Lem's launch line, and no prompt that holds only a
command's output. In a Codex lead's shell, which has `CODEX_THREAD_ID` and no Claude Code session
id, they are the turns he typed in the thread's rollout (`adapters/codex_talk.py`, `own_turns`):
never Lem's launch brief or a line the mailbox recipe queued. The quote must be one whole sentence
of one of them (`model/owner/sentences.py`).

A session holds a task when Lem's own record names it (the task whose `sessions.jsonl` names the
session's Claude Code id, or the Codex thread's) or when `LEM_TASK` names one (the launch line of a
task's session sets it, `claude_launch.launch_words`, `codex_launch`), so that neither a cleared
`LEM_TASK` nor a missed line of the record makes a task's session read as one with no task
(decision 24). Such a session proves only
an act on its own task, and only with a message after the moment Lem put the act to him. A session
that neither names holds no task: there any message of his proves a merge, as his standing word
(criterion 5), and every other act still takes its moment.
"""

from typing import TYPE_CHECKING

from lem.adapters import claude_typed, codex_talk
from lem.kernel.errors import Refusal
from lem.model.owner.sentences import sentence_of
from lem.records.owner_word import OwnerWord, shown
from lem.store import sessions

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.owner.word import Act
    from lem.ports.said import Said
    from lem.records.base import Moment

FIX = (
    "quote one whole sentence of a message the owner typed, as he typed it: a part of a "
    "sentence does not count; when he gave no such word, ask him and wait for his answer, or "
    "give the id of his reply in the Inbox with --reply"
)


def typed_word(
    act: Act, quote: str, *, state: Path, environ: Mapping[str, str]
) -> OwnerWord:
    """His word that the sentence `quote` proves for `act`, from the session `environ` names, in
    the workspace whose state folder is `state`."""
    tasks = held(state, environ)
    if tasks and act.task not in tasks:
        raise other_task(act, tasks)
    standing = not tasks and act.kind == "merge"
    since = None if standing else act.since
    turns = tuple(
        said for said in own_turns(environ) if since is None or said.at > since
    )
    word = newest(turns, quote, standing=standing)
    if word is None:
        raise unheard(act, quote, since, len(turns))
    return word


def newest(turns: tuple[Said, ...], quote: str, *, standing: bool) -> OwnerWord | None:
    """His word of the newest of `turns` that holds `quote` as a whole sentence; None when
    none does."""
    for said in reversed(turns):
        sentence = sentence_of(said.text, quote)
        if sentence is not None:
            return OwnerWord(
                source="typed",
                quote=sentence,
                message=said.text,
                at=said.at,
                standing=standing,
                session=said.session,
            )
    return None


def held(state: Path, environ: Mapping[str, str]) -> frozenset[str]:
    """The tasks the session `environ` names holds: the task `LEM_TASK` names, and each task
    whose `sessions.jsonl` names the session's id; none for a session of no task."""
    named = environ.get("LEM_TASK", "").strip()
    on_record = recorded(state, session_of(environ))
    return frozenset({named} - {""}) | on_record


def session_of(environ: Mapping[str, str]) -> str:
    """The id of the session the command runs in: Claude Code's, else the Codex thread's (a
    session line keeps either under its key `claude`); empty in neither."""
    claude = environ.get("CLAUDE_CODE_SESSION_ID", "").strip()
    return claude or environ.get("CODEX_THREAD_ID", "").strip()


def recorded(state: Path, session: str) -> frozenset[str]:
    """Each task of the workspace whose `sessions.jsonl` names the session `session`."""
    folder = state / "tasks"
    if not session or not folder.is_dir():
        return frozenset()
    return frozenset(task.name for task in folder.iterdir() if names(task, session))


def names(task: Path, session: str) -> bool:
    """Whether the task folder `task` has the session `session` on record."""
    if not task.is_dir():
        return False
    return any(line.claude == session for line in sessions.read(task))


def own_turns(environ: Mapping[str, str]) -> tuple[Said, ...]:
    """The messages he typed in the session, Claude Code's or, in a Codex thread's shell with
    no Claude Code session id, the Codex thread's; or a refusal that says where to run the
    command when Lem cannot read the session."""
    codex = environ.get("CODEX_THREAD_ID") and not environ.get("CLAUDE_CODE_SESSION_ID")
    reader = codex_talk.own_turns if codex else claude_typed.own_turns
    try:
        return reader(environ)
    except Refusal as refusal:
        raise Refusal(refusal.code, refusal.why, FIX) from refusal


def other_task(act: Act, tasks: frozenset[str]) -> Refusal:
    """The refusal of a typed word for a task that the session does not hold."""
    named = ", ".join(sorted(tasks))
    return Refusal(
        "owner-word-other-task",
        f"this session holds the task {named}, and the owner's words in it prove no act on "
        f"{act.task}: {act.what} is refused",
        f"run it from the session of {act.task} with his words there, or give the id of his "
        f"reply in the Inbox thread of {act.task} with --reply",
    )


def unheard(act: Act, quote: str, since: Moment | None, searched: int) -> Refusal:
    """The refusal of a quote that no message of his holds as a whole sentence: what was
    searched, and since when."""
    after = "" if since is None else f" after {shown(since)}"
    return Refusal(
        "owner-word-typed",
        f"no message the owner typed in this session{after} holds the sentence {quote!r} "
        f"whole ({searched} of his messages searched), so it proves no word of his for "
        f"{act.what}",
        FIX,
    )
