"""The board server's look at the panes that wait for the plan limit, in every workspace on its
list (`app/sessions/limit_step.py`), and the look at one pane once more just before its line.

A pane is the session that carries a task (`log.carrier`: never a here session of the owner's
that the shape let go) and lives in any open window of this Mac's own sessions, as
`Terminal.everywhere` reads them, in any status of the task; it lives by the program in the pane
its open names (`seen.side_of`), the left one unless it is the owner's own session of a here
shape, whose split pane on the right is read in the command's window. Its newest turn comes from
the task's transcripts whose Claude Code session started in that session, read from their ends
(`signs.combined`); the map from a transcript to its task is made once for each workspace with
such a pane (`Harness.transcripts_by_task`), never once for each task. The look gives each pane
of the record, and each other pane whose newest turn is the 429: a pane of the record whose
session no longer carries its task is gone, and so is one of a checkout that left the list; one
of a checkout on the list whose ports did not bind is not looked at, and stays as it is. For a
pane whose turn ended well after its own try, it reads the model of the newest reply after that
try in its own transcripts.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_launch, claude_projects
from lem.app.sessions import agents, log, seen, signs
from lem.model.owner.limit_record import Key, key_of
from lem.model.owner.limit_tries import TRIABLE, Looked, State
from lem.ports.terminal import Unreadable
from lem.store import sessions, task_file

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping
    from datetime import datetime

    from lem.app.sessions.acts import Open
    from lem.app.sessions.here import Here
    from lem.ports.harness import Transcript
    from lem.ports.terminal import Foreground, Terminal
    from lem.records.base import Moment
    from lem.store.plan_limit import Wait, Waiting

type Grounds = Mapping[str, Foreground]
type Held = Mapping[Key, Waiting]
# Any model, for the reply of a try that worked.
ANY = frozenset((None,))


@dataclass(frozen=True, kw_only=True, slots=True)
class Space:
    """A workspace at this look: its ports, each task's session that carries it and lives by
    the task's slug, the programs of the main panes of the sessions of every window, and its
    transcripts by task, read once and only when a session lives."""

    here: Here
    live: Mapping[str, Open]
    grounds: Grounds
    transcripts: Mapping[str, tuple[Transcript, ...]]

    @property
    def checkout(self) -> str:
        """The workspace's main checkout."""
        return str(self.here.where.checkout)

    def own(self, slug: str, session: str) -> tuple[Transcript, ...]:
        """The task's transcripts whose Claude Code session started in the agterm session
        `session`: the transcripts of another agent are not read here."""
        lines = sessions.read(self.here.folder(slug))
        claudes = {
            line.claude
            for line in lines
            if line.agent == claude_launch.AGENT and log.same(line.pane, session)
        }
        found = self.transcripts.get(slug, ())
        return tuple(
            one
            for one in found
            if one.agent == claude_launch.AGENT and one.claude in claudes
        )

    def read(self, slug: str, session: str) -> signs.Read:
        """The signs of the task's agterm session `session`, read now."""
        harness = self.here.ports.harness
        own = self.own(slug, session)
        pairs = tuple(zip(own, map(harness.signs, own), strict=True))
        return signs.combined(pairs, harness)

    def replied(self, slug: str, session: str, since: Moment) -> str | None:
        """The model of the newest reply after `since` in the session's own transcripts;
        None when none reads."""
        paths = (Path(one.path) for one in self.own(slug, session))
        found = (claude_projects.file_reply(path, ANY, since) for path in paths)
        newest = max(filter(None, found), default=None)
        return newest.model if newest else None

    def key(self, slug: str, opened: Open) -> Key:
        """The key of the task's session `opened` in this workspace."""
        return self.checkout, slug, opened.session.upper()

    def pane(self, slug: str, opened: Open, held: Held) -> Looked:
        """The live session `opened` of the task `slug` as the look finds it now, with its own
        newest try in the record's panes `held`."""
        read = self.read(slug, opened.session)
        state = state_of(read)
        ground = seen.program_of(self.here.ports.terminal, self.grounds, opened)
        tried = tried_of(held.get(self.key(slug, opened)))
        return Looked(
            checkout=self.checkout,
            task=slug,
            session=opened.session,
            state=state,
            limit=read.limit.at if read.limit else None,
            model=read.limit.model if read.limit else None,
            claude=agents.agent_runs(ground) is True,
            replied=worked(self, slug, opened, state, tried),
        )

    def still(self, pane: Waiting) -> bool:
        """Whether the pane's session still carries its task, and is still at its 429, another
        API error or an interrupt, by the record of the task's sessions and its signs read
        now."""
        carrier = log.carrier(log.read(self.here.folder(pane.task)))
        if carrier is None or not log.same(carrier.session, pane.session):
            return False
        return state_of(self.read(pane.task, pane.session)) in TRIABLE


@dataclass(frozen=True, kw_only=True, slots=True)
class Sight:
    """What the look found: each pane, and each workspace it looked at by its checkout."""

    looked: tuple[Looked, ...]
    spaces: Mapping[str, Space]


def look(
    heres: tuple[Here, ...], wait: Wait, kept: frozenset[str], now: datetime
) -> Sight:
    """The look at the panes of every workspace of `heres` and of the record `wait`, now; the
    checkouts of `kept` are on the list but were not bound, and their panes stay as they are.
    Refused when agterm gives no list of its sessions."""
    grounds = everywhere(heres)
    made = tuple(spaced(here, grounds, now) for here in heres)
    spaces = {space.checkout: space for space in made}
    found = (pane for space in made for pane in looked_in(space, wait))
    away = (
        gone(pane)
        for pane in wait.panes
        if pane.checkout not in spaces and pane.checkout not in kept
    )
    return Sight(looked=(*found, *away), spaces=spaces)


def everywhere(heres: tuple[Here, ...]) -> Grounds:
    """The program in each session's main pane in every open window of this Mac's own
    sessions, by the session's id in capitals; none with no workspace."""
    if not heres:
        return {}
    found = heres[0].ports.terminal.everywhere()
    if isinstance(found, Unreadable):
        raise seen.Unlisted(found.why)
    return {key.upper(): words for key, words in found.items()}


def spaced(here: Here, grounds: Grounds, now: datetime) -> Space:
    """The workspace with each task's session that carries it and lives, and its transcripts
    by task when one does."""
    opens = carriers(here)
    live = {
        slug: one
        for slug, one in opens
        if carries(here.ports.terminal, grounds, one, now)
    }
    found = here.ports.harness.transcripts_by_task() if live else {}
    return Space(here=here, live=live, grounds=grounds, transcripts=found)


def carriers(here: Here) -> Iterator[tuple[str, Open]]:
    """Each task's session that carries it now (`log.carrier`), with the task's slug, from its
    acts as kept while their file stays (`log.kept_all`); the look once more before a line
    reads them anew (`Space.still`)."""
    state = here.where.state
    slugs = [path.parent.name for path in task_file.paths(state)]
    for slug, acts in zip(slugs, log.kept_all(state, slugs), strict=True):
        carrier = log.carrier(acts)
        if carrier is not None:
            yield slug, carrier


def carries(terminal: Terminal, grounds: Grounds, opened: Open, now: datetime) -> bool:
    """Whether the session `opened` lives in any window and still carries its task, by the
    program in the pane its open names (`seen.program_of`)."""
    if opened.session.upper() not in grounds:
        return False
    ground = seen.program_of(terminal, grounds, opened)
    return agents.live(ground, listed=True, opened=opened.at, now=now)


def looked_in(space: Space, wait: Wait) -> tuple[Looked, ...]:
    """The panes of one workspace: each pane of the record, gone when its session no longer
    lives, and each other live session whose newest turn is the 429."""
    mine = (pane for pane in wait.panes if pane.checkout == space.checkout)
    held = {key_of(pane): pane for pane in mine}
    found = found_in(space, held)
    shown = (pane for pane in found if shows(pane, held))
    return (*shown, *gone_of(held, found))


def found_in(space: Space, held: Held) -> tuple[Looked, ...]:
    """Each live task session of the workspace as the look finds it now."""
    pairs = space.live.items()
    return tuple(space.pane(slug, opened, held) for slug, opened in pairs)


def shows(pane: Looked, held: Held) -> bool:
    """Whether the look gives a live pane: the record holds it, or its newest turn is the
    429."""
    return pane.state == "limit" or key_of(pane) in held


def gone_of(held: Held, found: tuple[Looked, ...]) -> Iterator[Looked]:
    """The panes of the record `held` whose session the look did not find live."""
    keys = {key_of(pane) for pane in found}
    return (gone(pane) for key, pane in held.items() if key not in keys)


def worked(
    space: Space, slug: str, opened: Open, state: State, tried: Moment | None
) -> str | None:
    """The model of the reply of a try that worked: the pane's turn ended well after it."""
    if state != "ended" or tried is None:
        return None
    return space.replied(slug, opened.session, tried)


def tried_of(pane: Waiting | None) -> Moment | None:
    """The own newest try of a pane of the record."""
    return pane.tried if pane else None


def gone(pane: Waiting) -> Looked:
    """A pane of the record whose session is gone."""
    return Looked(
        checkout=pane.checkout, task=pane.task, session=pane.session, state="gone"
    )


def state_of(read: signs.Read) -> State:
    """A pane's newest turn by its signs: unknown when they do not read."""
    if not read.signs or read.turn is None:
        return "unknown"
    if read.turn == "runs":
        return "runs"
    if read.limit is not None:
        return "limit"
    if read.interrupted:
        return "interrupted"
    return "failed" if read.api_error else "ended"
