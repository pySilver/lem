"""`lem session open SLUG --why here`: the owner's own session becomes the task's session for its
shape, where he typed `/lem new` and answered `here`.

It is refused when the caller runs in no session of agterm, when it is a task's own session
(`LEM_TASK`, or the session that carries a task that has not ended, as the owner's session does
during a here shape), when the task already has an open on record, and when the task is past its
shape. It reads all that the records need before it writes any: the caller's agterm id, its name
and workspace as agterm lists them, its pane (`AGTERM_PANE`) and that pane's stable token
(`AGTERM_PANE_ID`, none when agterm gives none), its agent's session and that session's
transcript, and Lem's home; one that does not read refuses the open before any write, and the
stage opens the task in a session of its own.

The caller is Claude Code or Codex, by the rule `lem session talk` reads it (`identity.codex`).
Claude Code's session is `CLAUDE_CODE_SESSION_ID` and its transcript
(`claude_talk.own_transcript`). Codex's is the thread `CODEX_THREAD_ID` and its one root CLI
rollout (`codex_talk.own_transcript`, which refuses a child thread, a thread of `codex exec` and a
rollout it cannot find). A Codex thread is refused too when its nearest `codex` process is the
shared daemon, `codex app-server`, or when no `codex` process runs the command: the daemon runs
each client's commands with the agterm ids of the pane that started it, so those ids show no
pane of the owner's (`codex_start.nearest_codex`).

Then, under the task's lock and at one moment, it writes the brief (`session.md`, `opened because:
here`), the empty file `here/AGTERM_SESSION_ID` in Lem's home that lets the hooks look for the
task (the close that lets the session go removes it, `closing.py`), a line of `sessions.jsonl` for
the caller's session with source `startup`, its agent, and its id under the key `claude`, which
`word_typed.session_of` reads for either agent (the Inbox takes it for a reply, as a line at the
open's moment), and last the open act (`acts.HERE`, phase `shape`, the caller's pane and its
token, by which each read finds the pane after agterm promotes or swaps it). A stop
between them leaves a file and a line with no open: no open is on record, so the same command
again writes all three. It launches nothing and renames nothing.
"""

import re
from typing import TYPE_CHECKING

from lem.adapters import claude_talk, codex_start, codex_talk
from lem.app import task_reads
from lem.app.sessions import brief, identity, log, seen
from lem.app.sessions.acts import HERE, Open
from lem.app.sessions.closing import HERE_FILES
from lem.app.sessions.opening import LOCK
from lem.app.sessions.phase import ENDED, SHAPE, Phase
from lem.kernel import files, folders, locks
from lem.kernel.errors import Refusal
from lem.ports.terminal import Side
from lem.records.base import Frozen
from lem.records.sessions import SessionLine
from lem.store import places, sessions, tasks

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.task import Task

# An agterm id, as the name of a file in Lem's home.
SESSION = re.compile(r"[A-Za-z0-9-]+")
# Lem's home folder `here`, for the owner alone.
OWNER_FOLDER = 0o700
# The panes a task's agent runs in; agterm's third, the scratch pane, is none of them.
SIDES: tuple[Side, ...] = ("left", "right")
NEW = "the task opens in a session of its own: lem session open {slug} --why new"
# The subcommand of Codex's shared daemon, which runs the commands of every client.
DAEMON = "app-server"


class Caller(Frozen, frozen=True, kw_only=True):
    """The owner's session that takes the task's shape: its agterm id, its name and workspace as
    agterm lists them, its pane and that pane's stable token, its agent (`claude` or `codex`),
    and its agent's id (a Claude Code session or a Codex thread) and transcript."""

    session: str
    name: str
    workspace: str | None = None
    pane: Side
    pane_id: str | None = None
    agent: str
    claude: str
    transcript: str


class OpenedHere(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The task, the owner's session that is now its session for the shape (its agterm id, name,
    workspace and pane, its agent, and its agent's id under the key `claude`, which a caller of
    the release before reads, and transcript), the phase, and the brief it reads."""

    task: str
    session: str
    name: str
    phase: Phase
    workspace: str | None
    pane: Side
    agent: str
    claude: str
    transcript: str
    brief: str

    def said(self) -> str:
        """The line for the session: read the brief and follow it."""
        return (
            f"the owner's session `{self.name}` is now the session of {self.task} for its "
            f"shape: read {self.brief} and follow it"
        )


def opened_here(
    here: Here, slug: str, environ: Mapping[str, str], now: datetime
) -> OpenedHere:
    """Put the caller's session on record as the task's session for its shape."""
    folder = here.folder(slug)
    tasks.read(here.where.state, slug)
    with locks.held(folder / LOCK):
        caller = caller_of(here, slug, environ)
        home = home_of(here, slug)
        task = unopened(here, slug)
        path = brief.write(folder, brief.facts(here, task, SHAPE, HERE))
        put_on_record(here, home, slug, caller, now)
    return OpenedHere(
        task=slug,
        session=caller.session,
        name=caller.name,
        phase=SHAPE,
        workspace=caller.workspace,
        pane=caller.pane,
        agent=caller.agent,
        claude=caller.claude,
        transcript=caller.transcript,
        brief=str(path),
    )


def caller_of(here: Here, slug: str, environ: Mapping[str, str]) -> Caller:
    """The caller's session as agterm lists it, with its pane and its agent's session; refused
    when it is no session of agterm, a task's own session, or one of them does not read."""
    session = agterm_id(here, slug)
    if own_task(environ) or carried(here, session):
        raise Refusal(
            "task-session",
            "this session is a task's own session, and no session holds two tasks",
            NEW.format(slug=slug),
        )
    pane = seen.listed(here).get(session.upper())
    if pane is None:
        raise Refusal(
            "unlisted",
            f"agterm does not list the session {session} that this command runs in",
            NEW.format(slug=slug),
        )
    agent, claude, transcript = talk_of(slug, environ)
    return Caller(
        session=session,
        name=pane.name,
        workspace=pane.workspace,
        pane=side_of(slug, environ),
        pane_id=environ.get("AGTERM_PANE_ID", "").strip() or None,
        agent=agent,
        claude=claude,
        transcript=str(transcript),
    )


def agterm_id(here: Here, slug: str) -> str:
    """The agterm id of the session this command runs in; refused outside agterm."""
    session = (here.caller or "").strip()
    if not SESSION.fullmatch(session):
        raise Refusal(
            "no-agterm-session",
            "this command runs in no session of agterm, so its session cannot carry the task",
            NEW.format(slug=slug),
        )
    return session


def own_task(environ: Mapping[str, str]) -> bool:
    """Whether the environment is a task's own session: `LEM_TASK` names a task."""
    return bool(places.SLUG.fullmatch(environ.get("LEM_TASK", "").strip()))


def carried(here: Here, session: str) -> bool:
    """Whether the session `session` carries a task that has not ended (`log.carrier`)."""
    for record in task_reads.visible(here.where.state):
        if record.task.status in ENDED:
            continue
        found = log.carrier(log.read(here.folder(record.task.slug)))
        if found is not None and log.same(found.session, session):
            return True
    return False


def side_of(slug: str, environ: Mapping[str, str]) -> Side:
    """The pane of the session this command runs in, `AGTERM_PANE`; refused for none, and for
    the scratch pane, which is no pane of a task's agent."""
    named = environ.get("AGTERM_PANE", "").strip()
    for side in SIDES:
        if side == named:
            return side
    raise Refusal(
        "no-pane",
        f"AGTERM_PANE is `{named}`, and a task's shape runs in the left or the right pane "
        "of a session of agterm",
        NEW.format(slug=slug),
    )


def talk_of(slug: str, environ: Mapping[str, str]) -> tuple[str, str, Path]:
    """The agent of the session this command runs in (`identity.codex`), its id (Claude Code's
    session, or the Codex thread, stripped as `word_typed.session_of` reads it) and its
    transcript; refused when either does not read, and for a Codex thread whose commands Lem
    cannot tie to the caller's pane."""
    codex = identity.codex(environ)
    own = codex_talk.own_transcript if codex else claude_talk.own_transcript
    try:
        transcript = own(environ)
    except Refusal as refusal:
        raise Refusal(refusal.code, refusal.why, NEW.format(slug=slug)) from refusal
    if not codex:
        return "claude", environ["CLAUDE_CODE_SESSION_ID"].strip(), transcript
    unshared(slug)
    return "codex", environ["CODEX_THREAD_ID"].strip(), transcript


def unshared(slug: str) -> None:
    """Refuse a Codex thread whose nearest `codex` process is the shared daemon, or which no
    `codex` process runs: the agterm ids of its commands then show no pane of the owner's."""
    command = codex_start.nearest_codex()
    fix = NEW.format(slug=slug)
    if command is None:
        raise Refusal(
            "no-codex-process",
            "no codex process runs this command, so nothing shows whose agterm pane its ids "
            "name",
            fix,
        )
    if codex_start.subcommand(command) == DAEMON:
        raise Refusal(
            "codex-daemon",
            "Codex's shared daemon runs this thread, with the agterm ids of the pane that "
            "started it; a here shape needs a thread of `codex --no-daemon`",
            fix,
        )


def home_of(here: Here, slug: str) -> Path:
    """Lem's home folder, for the file of the session; refused when none is known."""
    if here.home is None:
        raise Refusal(
            "no-home",
            "Lem's home folder is not known here, and the hooks find a here session by a "
            "file in it",
            NEW.format(slug=slug),
        )
    return here.home


def unopened(here: Here, slug: str) -> Task:
    """The task, which has no open on record and is in its shape; else refused."""
    newest = log.newest_open(log.read(here.folder(slug)))
    if newest is not None:
        raise Refusal(
            "has-session",
            f"{slug} has a session on record already (`{newest.name}`), and the shape runs "
            "here only before any session of it",
            f"lem session open {slug} gives its session",
        )
    task = tasks.read(here.where.state, slug).task
    phase = here.phase(task)
    if phase != SHAPE:
        raise Refusal(
            "past-shape",
            f"{slug} is in its {phase} phase, and a session takes a task here only for its "
            "shape",
            f"lem session open {slug} opens its session for that phase",
        )
    return task


def put_on_record(
    here: Here, home: Path, slug: str, caller: Caller, now: datetime
) -> None:
    """Write the file of the session in Lem's home, then its line of `sessions.jsonl`, then
    the open act, all at the moment `now`."""
    marked(home, caller.session)
    folder = here.folder(slug)
    line = SessionLine(
        at=now,
        source="startup",
        claude=caller.claude,
        transcript=caller.transcript,
        pane=caller.session,
        task=slug,
        agent=caller.agent,
    )
    sessions.append(folder, line)
    act = Open(
        at=now,
        session=caller.session,
        name=caller.name,
        phase=SHAPE,
        why=HERE,
        workspace=caller.workspace,
        pane=caller.pane,
        pane_id=caller.pane_id,
    )
    log.reached(folder, act)


def marked(home: Path, session: str) -> None:
    """Write the empty file `here/SESSION` in Lem's home, the path the close removes."""
    folder = folders.home_marked(home) / HERE_FILES
    folder.mkdir(mode=OWNER_FOLDER, exist_ok=True)
    files.write_whole(folder / session, b"")
