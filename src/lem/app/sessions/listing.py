"""`lem session list`: each task's session that carries it (`log.carrier`), with the phase its
task is in now and the one it opened in, whether the terminal still has it, whether an agent
runs in the pane its open names, whether the owner looks at it, whether its newest wake went
unanswered, and its signs of work (`session.cmd_list` on `main`). With a task's name it gives
that task's entry alone, read for that task only (`task_session`): the session's check of
whether it still carries the task reads one row, not every task's. A departed agent gives no
signs. Read the transcript map once and processes per entry.

Use the first 429 of the recorded wait even while a retry runs. Before the server lists it, use
the newest turn (`waits_of`). `wake_unread`, read in any window and only for a session that
waits, says that a try's wake line still waits in the pane's mailbox (`limit_unread`): the
server sends no second line then. `harness` (`claude` or `codex`) and `agent_session` (the
Claude Code session's id or the Codex thread's) name the agent's session that the owner's Inbox
reply reaches (`reply_line.reached`), both null when no line of the task is that one. `agent`
says only whether an agent runs in the pane, as the board and the session's own check read it.
"""

import functools
from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec

from lem.app import task_reads
from lem.app.sessions import agents, limit_unread, log, reply_line, seen, signs
from lem.app.sessions.acts import Act, Close, Open
from lem.app.sessions.phase import Phase
from lem.app.sessions.unheard import Unheard, unheard_of
from lem.kernel.errors import Refusal
from lem.model.owner import limit_record
from lem.ports.harness import Limit
from lem.records.base import Frozen, Moment
from lem.store import plan_limit, tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.ports.harness import Transcript
    from lem.ports.terminal import Pane
    from lem.records.record import Record

type Counted = Callable[[], dict[str, tuple[Transcript, ...]]]


class Listed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One task's newest session."""

    task: str
    session: str
    name: str
    phase: Phase | None
    opened_in: str
    why: str
    since: Moment
    workspace: str | None
    # Whether a window of this Mac lists the session, and Lem did not close it after its open.
    live: bool
    agent: bool | None
    # The board's count of the session as live: listed, with an agent in the pane of the task's
    # agent (`owner/sessions.session_of`).
    counted_live: bool
    # Whether the read lists the session but cannot place the pane of its task's agent
    # (`seen.Unplaced`): neither live nor gone.
    unplaced: bool
    selected: bool
    closed: str | None
    unanswered: bool
    unheard: Unheard | None
    sign: Moment | None
    shell: bool
    signs: bool
    turn: str | None
    ended: Moment | None
    limit: Limit | None
    api_error: bool = False
    interrupted: bool = False
    waits: Moment | None = None
    next_try: Moment | None = None
    wake_unread: bool = False
    harness: str | None = None
    agent_session: str | None = None


@dataclass(frozen=True, slots=True)
class Look:
    """What a list reads once for all its entries: the terminal's sessions, and the
    transcripts of every task, read at the first call and kept for the rest of the list."""

    shown: seen.Seen
    counted: Counted

    def agent(self, opened: Open, pane: Pane | None) -> bool | None:
        """Whether an agent runs in the pane of the task's agent of the session `opened`, as
        the read listed it (`pane`): False for one it does not list, None while it cannot
        tell."""
        if pane is None:
            return False
        shown = self.shown
        return agents.agent_runs(shown.ground(opened.session, shown.side(opened)))


@dataclass(frozen=True, slots=True)
class Opened:
    """A task a session carries: its record, that session, and its acts as one read gave them,
    which its entry reads again no more."""

    record: Record
    opened: Open
    acts: tuple[Act, ...]

    @property
    def slug(self) -> str:
        """The task's name."""
        return self.record.task.slug

    def carried(self, shown: seen.Seen, now: datetime) -> seen.Carried:
        """What the read `shown` says of the session at `now` (`Seen.carried`)."""
        return shown.carried(self.opened, self.acts, now)

    def listed_in(self, shown: seen.Seen) -> Pane | None:
        """The session as the read `shown` lists it; None when it does not, and for one that
        Lem closed after its open, whatever window shows it (`log.let_go`)."""
        session = self.opened.session
        return None if log.let_go(self.acts, session) else shown.pane(session)


def look_of(here: Here) -> Look:
    """The terminal's sessions now, and the transcripts of every task, read when an entry
    first asks for them."""
    return look_from(here, seen.look(here))


def look_from(here: Here, shown: seen.Seen) -> Look:
    """The terminal's sessions as the read `shown` gave them, and the transcripts of every
    task, read when an entry first asks for them."""
    counted = functools.cache(here.ports.harness.transcripts_by_task)
    return Look(shown=shown, counted=counted)


def list_sessions(
    here: Here, now: datetime, *, records: tuple[Record, ...] | None = None
) -> tuple[Listed, ...]:
    """Each task's session that carries it, task by task; the terminal is asked once, and only
    when there is one."""
    snapshot = task_reads.visible(here.where.state) if records is None else records
    opened = opened_tasks(here, snapshot)
    if not opened:
        return ()
    look = look_of(here)
    wait = wait_of(here)
    return tuple(waited(here, look, one, now, wait) for one in opened)


def waited(
    here: Here, look: Look, found: Opened, now: datetime, wait: plan_limit.Wait
) -> Listed:
    """The entry of the task `found` (`entry`), with since when its session waits for the
    plan limit and the next try by the record of the wait `wait` (`waits_of`), and whether the
    wake line of that wait waits unread in its mailbox (`limit_unread.unread`)."""
    listed = entry(here, look, found, now)
    waiting = waits_of(listed, str(here.where.checkout), wait)
    shown = look.shown
    unread = limit_unread.unread(here, shown, found.opened, found.acts, waiting)
    return msgspec.structs.replace(waiting, wake_unread=unread)


def wait_of(here: Here) -> plan_limit.Wait:
    """The record of the wait for the plan limit in Lem's home folder; no wait for a command
    that knows no home. Refused when it does not read, as every reader of it is."""
    return plan_limit.Wait() if here.home is None else plan_limit.read(here.home)


def waits_of(listed: Listed, checkout: str, wait: plan_limit.Wait) -> Listed:
    """`listed`, of the workspace whose main checkout is `checkout`, with since when its
    session waits for the plan limit and the next try: by the record of the wait `wait` when it
    lists the session, else by its newest turn when that is the plan limit."""
    panes = {limit_record.key_of(one): one for one in wait.panes}
    kept = panes.get((checkout, listed.task, listed.session.upper()))
    if kept is not None:
        return msgspec.structs.replace(listed, waits=kept.limit, next_try=wait.next)
    limit = listed.limit
    if limit is None or limit.at is None:
        return listed
    pane = plan_limit.Waiting(
        checkout=checkout,
        task=listed.task,
        session=listed.session,
        limit=limit.at,
        model=limit.model,
    )
    tries = limit_record.next_of((*wait.panes, pane), wait.tried)
    return msgspec.structs.replace(listed, waits=limit.at, next_try=tries)


def task_session(here: Here, slug: str, now: datetime) -> tuple[Listed]:
    """The entry of the task `slug` alone, the same row `list_sessions` gives it, read for that
    task only; refused when no task has that name, or when no session carries it."""
    record = tasks.read(here.where.state, slug)
    opened = opened_of(record, log.kept(here.folder(slug)))
    if opened is None:
        raise Refusal(
            "no-session",
            f"the task {slug} has no session that Lem opened",
            f"lem session open {slug} opens the task's session",
        )
    return (waited(here, look_of(here), opened, now, wait_of(here)),)


def opened_tasks(here: Here, records: tuple[Record, ...]) -> list[Opened]:
    """Each task a session carries, with that session, from its acts as kept while their file
    stays (`log.kept_all`, which reads the state folder's guard once for the list)."""
    each = log.kept_all(here.where.state, (one.task.slug for one in records))
    pairs = zip(records, each, strict=True)
    found = (opened_of(record, acts) for record, acts in pairs)
    return [one for one in found if one is not None]


def opened_of(record: Record, acts: tuple[Act, ...]) -> Opened | None:
    """The task of `record` with the session that carries it, by its acts `acts`: its newest
    open, but not the owner's own session once its here shape let it go; None when no session
    carries it."""
    opened = log.carrier(acts)
    return None if opened is None else Opened(record=record, opened=opened, acts=acts)


def entry(here: Here, look: Look, found: Opened, now: datetime) -> Listed:
    """The entry of the task `found`, from its acts as `found` read them; a session that Lem
    closed after its open is not listed, whatever window shows it (`log.let_go`)."""
    opened = found.opened
    pane = found.listed_in(look.shown)
    read = read_now(here, look, found, now)
    heard = unheard_of(here, found.slug, pane, read, now) if pane else None
    reached = reply_line.reached(
        here.folder(found.slug),
        found.slug,
        opened.at,
        opened.session,
        launch=opened.launch,
    )
    return Listed(
        task=found.slug,
        session=opened.session,
        name=pane.name if pane else opened.name,
        phase=here.phase_or_none(found.record.task),
        opened_in=opened.phase,
        why=opened.why,
        since=opened.at,
        workspace=opened.workspace,
        live=pane is not None,
        agent=look.agent(opened, pane),
        counted_live=look.agent(opened, pane) is True,
        unplaced=isinstance(found.carried(look.shown, now), seen.Unplaced),
        selected=bool(pane and pane.selected),
        closed=closed_in(found.acts, opened.session),
        unanswered=heard is not None,
        unheard=heard,
        harness=reached.agent if reached else None,
        agent_session=reached.session_id if reached else None,
        **msgspec.structs.asdict(read),
    )


def read_now(here: Here, look: Look, found: Opened, now: datetime) -> signs.Read:
    """The signs of the session of `found` while it carries its task, else none."""
    if found.carried(look.shown, now) is None:
        return signs.Read()
    slug = found.slug
    counted = look.counted().get(slug, ())
    return signs.read_signs(here, slug, found.opened.session, now, counted)


def closed_in(acts: tuple[Act, ...], session: str) -> str | None:
    """Why Lem closed the session `session`, by the task's acts `acts`, or None while it did
    not."""
    named = log.of_session(acts, session)
    closes = [act.why for act in named if isinstance(act, Close)]
    return closes[0] if closes else None
