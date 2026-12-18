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
session's Claude Code id, or the Codex thread's, on a line whose agterm session the open that
carries the task now names, `log.carrier`) or when `LEM_TASK` names one (the launch line of a
task's session sets it, `claude_launch.launch_words`, `codex_launch`), so that neither a cleared
`LEM_TASK` nor a missed line of the record makes a task's session read as one with no task
(decision 24). A line alone holds nothing: the line of a here session that the shape let go, or
of a here open that stopped before its act, leaves the session with no task by that line
(`docs/plans/2026-12-17-codex-here-interview.md`, task 2). Such a session proves only
an act on its own task, and only with a message after the moment Lem put the act to him. A session
that nothing names holds no task: there any message of his proves a merge, as his standing word
(criterion 5), when Lem marked the session as one with no task (below); it proves no act that
needs the session of its task (`Act.held`: his yes or No to the criteria, his answer to a question
of the talk, a decision of the interview), and every other act still takes its moment.

A session also holds the task that Lem named in its own transcript, which stays after the task's
folder is gone (`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, task 4;
criterion 4): Lem's launch line and the session-start hook's marks (`model/owner/placed.py`, read
by `adapters/claude_placed.py` and `adapters/codex_talk.py`). A brainstorm's companion, which
sets no `LEM_TASK`, holds the task whose `brainstorm-brief.md` its first prompt names
(`claude_transcript.BRAINSTORM`), for three acts only: the brainstorm's pick, the ways he refused,
and his answer to an ask that the companion itself sent (`word_companion.py`). His yes or No to the
criteria, his answer to a question the task's session put and a decision marked `--task-session`
are refused there, as in a session of no task
(`docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md`, task 1, the join). A line of the
record holds its task only from the moment of the open that carries it (`names`).
A name written before the task that holds its slug now opened holds the earlier, gone task of
that slug, which no act names. So the old session of a deleted task, opened again with no
`LEM_TASK`, proves no act of another task. And the standing word needs a session that Lem placed
as one with no task, by the mark of its first start before any prompt: in a session
with no task and no such mark, as each one started before the mark, a merge is proved only by
his reply in the task's Inbox thread (`unplaced`).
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
    """Whether the session `environ` names gives his standing word for `act`: a merge, in a
    session that holds no task and that Lem marked as one with no task at its first start.
    Refused for an act of a task the session does not hold, for an act that needs the task's
    session (`Act.held`) in a session of no task, for an act a brainstorm's companion does not
    prove (`word_companion.proves`), and for a merge in a session of no task that Lem did not mark
    so."""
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
    """Whether the task folder `task` has the session `session` on record: a line of its
    `sessions.jsonl` that names the session, whose agterm session (`SessionLine.pane`) the
    open that carries the task now names (`log.carrier`), and whose moment is not before that
    open's. A line with no pane, or with no such carrier, holds nothing: a here open stopped
    between its line and its act, or a here session that the shape let go. Nor does a line
    older than the carrier open: a thread whose here open stopped before its act, when another
    thread of the same agterm session opened the task after it. The Inbox picks the thread a
    reply reaches by the same moment (`addons/inbox/live.py`, `session_of`;
    `docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md`, task 1, plan talk question
    2)."""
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
