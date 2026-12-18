"""The typed proof of the owner's word: one whole sentence he typed in the Claude Code session or
the Codex CLI thread that runs the command (`model/owner/sentences.py`), never launch text,
queued mail or a command's output (`adapters/claude_typed.py`, `adapters/codex_talk.py`).

A session holds the task `LEM_TASK` names, each task its carrier's session lines name (`names`)
and each its transcript's launch and marks name (`model/owner/placed.py`), so that no cleared
variable or deleted task folder frees it to prove another task's act. A name older than this use
of the slug holds the old task. A brainstorm's companion proves its own acts alone.

Each act takes its moment. A session with no task proves no act that needs the task's session
(`Act.held`), and a merge as his standing word only when Lem marked it at its first start, before
any prompt, as one with no task; else only his Inbox reply proves the merge.
"""

from typing import TYPE_CHECKING

from lem.adapters import claude_placed, claude_typed, codex_talk
from lem.app.owner import word_companion
from lem.app.sessions import log
from lem.kernel.errors import Refusal
from lem.model.owner import placed
from lem.model.owner.sentences import sentence_of
from lem.records.owner_word import OwnerWord, shown
from lem.store import sessions, task_file

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Mapping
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
    """His newest word that the sentence `quote` proves for `act`."""
    found, _ = searched(act, quote, state=state, environ=environ)
    return next(found)


def searched(
    act: Act, quote: str, *, state: Path, environ: Mapping[str, str]
) -> tuple[Iterator[OwnerWord], int]:
    """The proofs and how many messages they came from. A message without
    the quote can still change his correction to the criteria."""
    standing = standing_word(act, state, environ)
    turns = tuple(
        said for said in own_turns(environ) if standing or said.at > act.since
    )
    return proofs(act, quote, turns, standing=standing), len(turns)


def proofs(
    act: Act, quote: str, turns: tuple[Said, ...], *, standing: bool
) -> Iterator[OwnerWord]:
    """Each message that proves `act`, newest first. Refuse when none does."""
    found = False
    for said in reversed(turns):
        sentence = sentence_of(said.text, quote)
        if sentence is not None:
            found = True
            yield OwnerWord(
                source="typed",
                quote=sentence,
                message=said.text,
                at=said.at,
                standing=standing,
                session=said.session,
            )
    if not found:
        after = "" if standing else f" after {shown(act.since)}"
        raise Refusal(
            "owner-word-typed",
            f"no message the owner typed in this session{after} holds the sentence {quote!r} "
            f"whole ({len(turns)} of his messages searched), so it proves no word of his for "
            f"{act.what}",
            FIX,
        )


def standing_word(act: Act, state: Path, environ: Mapping[str, str]) -> bool:
    """Only a merge in a session marked at its first start as holding no task takes standing word.
    Refuse a different task, a missing session for `Act.held`, an unmarked merge outside a task
    or an act outside `word_companion.proves`.
    """
    placing = placing_of(environ)
    moments = opened(state, placing)
    own = held(state, environ)
    tasks = own | placed.held(placing, moments)
    if act.task not in tasks and (tasks or act.held):
        raise elsewhere(act, tasks)
    word_companion.check(act, placing, moments, own, environ)
    standing = not tasks and act.kind == "merge"
    if standing and not placing.free:
        raise unplaced(act)
    return standing


def held(state: Path, environ: Mapping[str, str]) -> frozenset[str]:
    """The tasks the session `environ` names holds: the task `LEM_TASK` names, and each task
    whose `sessions.jsonl` names the session's id on a line its carrier open holds (`names`);
    none for a session of no task."""
    named = environ.get("LEM_TASK", "").strip()
    on_record = recorded(state, session_of(environ))
    return frozenset({named} - {""}) | on_record


def opened(state: Path, placing: placed.Placing) -> dict[str, Moment]:
    """The moment each task that the names of `placing` name opened, for each such task whose
    record reads now. A folder whose record does not read gives no moment, so that its name
    holds the task of its slug: the proof is refused for any other task all the same."""
    found: dict[str, Moment] = {}
    for slug in sorted({name.task for name in placing.names}):
        try:
            records = task_file.named(state, (slug,))
        except Refusal:
            continue
        found.update((record.task.slug, record.task.opened) for record in records)
    return found


def session_of(environ: Mapping[str, str]) -> str:
    """The id of the session the command runs in: Claude Code's, else the Codex thread's (a
    session line keeps either under its key `claude`); empty in neither."""
    claude = environ.get("CLAUDE_CODE_SESSION_ID", "").strip()
    return claude or environ.get("CODEX_THREAD_ID", "").strip()


def recorded(state: Path, session: str) -> frozenset[str]:
    """Each task of the workspace whose `sessions.jsonl` names the session `session` on a line
    that the task's carrier open names now (`names`)."""
    folder = state / "tasks"
    if not session or not folder.is_dir():
        return frozenset()
    return frozenset(task.name for task in folder.iterdir() if names(task, session))


def names(task: Path, session: str) -> bool:
    """Match `sessions.jsonl` by agent session and the pane of the current open (`log.carrier`).
    Require a line at or after that open, as `addons/inbox/live.py` does. A stopped here open
    can leave an older line for another thread of the same agterm session.
    """
    if not task.is_dir():
        return False
    lines = [line for line in sessions.read(task) if line.claude == session]
    if not lines:
        return False
    carrier = log.carrier(log.read(task))
    if carrier is None:
        return False
    carried = (line for line in lines if line.at >= carrier.at)
    return any(log.same(carrier.session, line.pane) for line in carried)


def own_turns(environ: Mapping[str, str]) -> tuple[Said, ...]:
    """The messages he typed in the session, Claude Code's or, in a Codex thread's shell with
    no Claude Code session id, the Codex thread's; or a refusal that says where to run the
    command when Lem cannot read the session."""
    reader = codex_talk.own_turns if codex(environ) else claude_typed.own_turns
    return session_read(reader, environ)


def placing_of(environ: Mapping[str, str]) -> placed.Placing:
    """What Lem wrote about its task into the session, Claude Code's or the Codex thread's; or
    a refusal that says where to run the command when Lem cannot read the session."""
    reader = codex_talk.placing if codex(environ) else claude_placed.placing
    return session_read(reader, environ)


def session_read[Read](
    reader: Callable[[Mapping[str, str]], Read],
    environ: Mapping[str, str],
) -> Read:
    """What `reader` reads of the session `environ` names; its refusal with the fix that says
    where to run the command."""
    try:
        return reader(environ)
    except Refusal as refusal:
        raise Refusal(refusal.code, refusal.why, FIX) from refusal


def codex(environ: Mapping[str, str]) -> bool:
    """Whether the command runs in a Codex thread's shell: a thread id and no Claude Code
    session id."""
    return bool(environ.get("CODEX_THREAD_ID")) and not environ.get(
        "CLAUDE_CODE_SESSION_ID"
    )


def elsewhere(act: Act, tasks: frozenset[str]) -> Refusal:
    """The refusal of a typed word for a task that the session does not hold: a session of
    another task, or a session of no task for an act that only the session of its task proves
    (`Act.held`)."""
    if tasks:
        named = ", ".join(sorted(tasks))
        return Refusal(
            "owner-word-other-task",
            f"this session holds the task {named}, and the owner's words in it prove no act "
            f"on {act.task}: {act.what} is refused",
            f"run it from the session of {act.task} with his words there, or give the id of "
            f"his reply in the Inbox thread of {act.task} with --reply",
        )
    return Refusal(
        "owner-word-no-task",
        f"this session holds no task, and the owner's words in it do not prove {act.what}: "
        f"only the session of {act.task} proves it",
        word_companion.task_session_fix(act),
    )


def unplaced(act: Act) -> Refusal:
    """The refusal of a typed word for a merge in a session that Lem did not place as one with
    no task when it started: his standing word holds only in such a session."""
    return Refusal(
        "owner-word-unplaced",
        "this session holds no task, and Lem did not mark it as a session with no task when "
        "it started (a session started before that mark, or the session of a task whose "
        f"folder is gone): the owner's words in it prove no merge, so {act.what} is refused",
        f"give the id of the owner's reply in the Inbox thread of {act.task} with --reply, "
        "or run it with his words from the session of the task or from a session he started "
        "after Lem's mark",
    )
