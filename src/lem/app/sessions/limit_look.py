"""The board server's look at the panes that wait for the plan limit, in every workspace on its
list (`app/sessions/limit_step.py`), and the look at one pane once more just before its line. A
pane is the session that carries a task (`log.carrier`: never a here session of the owner's
that the shape let go) and lives in any open window of this Mac's own sessions, as one look
reads them (`seen.look`), in any status of the task; it lives by the program in the pane its
agent runs in now (`Seen.carries`), the left one unless it is the owner's own session of a here
shape. A session whose pane the look cannot place is not live here. The look gives each
pane of the record, and each other pane whose newest turn is the 429: a pane of the record
whose session no longer carries its task is gone, and so is one of a checkout that left the
list; one of a checkout on the list whose ports did not bind is not looked at, and stays as it
is. For a pane whose turn ended well after its own try, it reads the model of the newest reply
after that try in its own transcripts.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_launch, claude_projects
from lem.app.sessions import agents, log, seen, signs
from lem.model.owner.limit_record import Key, key_of
from lem.model.owner.limit_tries import TRIABLE, Looked, State
from lem.ports.terminal import Pane
from lem.store import sessions, task_file

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping
    from datetime import datetime

    from lem.app.sessions.acts import Open
    from lem.app.sessions.here import Here
    from lem.ports.harness import Transcript
    from lem.records.base import Moment
    from lem.store.plan_limit import Wait, Waiting

type Held = Mapping[Key, Waiting]
# Each task's session that carries it, with the task's slug.
type Opens = tuple[tuple[str, Open], ...]
# Any model, for the reply of a try that worked.
ANY = frozenset((None,))


@dataclass(frozen=True, kw_only=True, slots=True)
class Space:
    """A workspace at this look: its ports, each task's session that carries it and lives by
    the task's slug, the look at the sessions of every window, its transcripts by task, read
    once and only when a session lives, and the keys of the sessions the look cannot place."""

    here: Here
    live: Mapping[str, Open]
    shown: seen.Seen
    transcripts: Mapping[str, tuple[Transcript, ...]]
    unplaced: frozenset[Key] = frozenset()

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
        ground = self.shown.ground(opened.session, self.shown.side(opened))
        kept = held.get(self.key(slug, opened))
        tried = kept.tried if kept else None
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
        now; not one that Lem closed after its open (`log.let_go`)."""
        acts = log.read(self.here.folder(pane.task))
        carrier = log.carrier(acts)
        if carrier is None or not log.same(carrier.session, pane.session):
            return False
        if log.let_go(acts, carrier.session):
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
    shown = everywhere(heres)
    made = tuple(spaced(here, shown, now) for here in heres)
    spaces = {space.checkout: space for space in made}
    found = (pane for space in made for pane in looked_in(space, wait))
    away = (
        gone(pane)
        for pane in wait.panes
        if pane.checkout not in spaces and pane.checkout not in kept
    )
    return Sight(looked=(*found, *away), spaces=spaces)


def everywhere(heres: tuple[Here, ...]) -> seen.Seen:
    """One look at the sessions of every open window of this Mac's own sessions; an empty one
    with no workspace. Refused when agterm gives no list."""
    if not heres:
        return seen.Seen(panes={}, grounds={})
    return seen.look(heres[0])


def spaced(here: Here, shown: seen.Seen, now: datetime) -> Space:
    """The workspace with each task's session that carries it and lives, its transcripts by
    task when one does, and the sessions the look lists but cannot place, whose panes of the
    record stay as they are."""
    opens = tuple(carriers(here))
    live = live_of(shown, opens, now)
    found = here.ports.harness.transcripts_by_task() if live else {}
    unplaced = unplaced_of(here, shown, opens, now)
    return Space(
        here=here, live=live, shown=shown, transcripts=found, unplaced=unplaced
    )


def live_of(shown: seen.Seen, opens: Opens, now: datetime) -> dict[str, Open]:
    """Each task's session of `opens` that lives in any window and still carries its task, by
    the program in the pane its agent runs in now, as the look `shown` placed it."""
    return {
        slug: one for slug, one in opens if isinstance(shown.carries(one, now), Pane)
    }


def unplaced_of(
    here: Here, shown: seen.Seen, opens: Opens, now: datetime
) -> frozenset[Key]:
    """The keys of the sessions of `opens` that the look `shown` lists but cannot place."""
    checkout = str(here.where.checkout)
    return frozenset(
        (checkout, slug, one.session.upper())
        for slug, one in opens
        if isinstance(shown.carries(one, now), seen.Unplaced)
    )


def carriers(here: Here) -> Iterator[tuple[str, Open]]:
    """Each task's session that carries it now (`log.carrier`), with the task's slug, from its
    acts as kept while their file stays (`log.kept_all`), but none that Lem closed after its
    open (`log.let_go`), as `Seen.carried` reads it; the look once more before a line reads
    them anew (`Space.still`)."""
    state = here.where.state
    slugs = [path.parent.name for path in task_file.paths(state)]
    for slug, acts in zip(slugs, log.kept_all(state, slugs), strict=True):
        carrier = log.carrier(acts)
        if carrier is not None and not log.let_go(acts, carrier.session):
            yield slug, carrier


def looked_in(space: Space, wait: Wait) -> tuple[Looked, ...]:
    """The panes of one workspace: each pane of the record, gone when its session no longer
    lives (but one the look cannot place, which it does not reach), and each other live
    session whose newest turn is the 429."""
    mine = (pane for pane in wait.panes if pane.checkout == space.checkout)
    reached = (pane for pane in mine if key_of(pane) not in space.unplaced)
    held = {key_of(pane): pane for pane in reached}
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
