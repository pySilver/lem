"""The rule of the wait for the plan limit, with no I/O: from the record of the wait
(`store/plan_limit.py`), each pane as the board server's look found it now, and the newest reply
of a waiting model, the panes that get the wake line now and the record the server writes.

The waiting panes are the record's panes and the new ones, never only those whose newest turn
shows the 429 now: a try's own wake makes the pane's turn run before the model answers. A pane
enters when its newest turn is the plan limit; it leaves when a turn after its 429 ended with no
limit, on no API error and with no interrupt, whoever started it, or when its session is gone or
no longer its task's newest. A pane the look did not reach stays as it is.

A try is one line to one pane. The first comes EVERY after the oldest 429 of the wait, each next
one EVERY after the newest try, and a reply of a waiting model newer than the newest try (or
else the newest 429) brings one at once; it goes to the pane whose own newest try, or else its
429, is oldest, among those that run Claude Code and whose newest turn is the 429, another API
error or an interrupt. A try that a reply brings goes only to such a pane whose 429 names that
reply's model or names none, so that a reply of one model never brings a try of a pane that waits
for another; while the turn of a try runs, a reply in it, a tool call too, decides nothing, and no
reply brings a try. A try worked when its pane's turn ended with no limit, on no API error and
with no interrupt: the wait then ends for the panes whose 429 names the model of that reply or
names none, and each of them that is still at its 429 gets the line in the same look; the panes
of another model wait on. A turn of a try that ended on the 429 again, on another API error (a
`server_error`), or on an interrupt (the owner's Esc before the model answered, which says
nothing of the limit), changes nothing but the time of the next try.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

from lem.model.owner.limit_record import key_of, next_of, oldest, waited
from lem.records.base import Frozen, Moment
from lem.store.plan_limit import Wait, Waiting

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from lem.model.owner.limit_record import Key

# A pane's newest turn as the look reads it: the 429; another API error; an interrupt; a turn
# that runs; one that ended with no limit, no API error and no interrupt; signs that do not read;
# and a session that is gone, that no longer carries its task, or that is no longer its task's
# newest.
type State = Literal[
    "limit", "failed", "interrupted", "runs", "ended", "unknown", "gone"
]
type Fate = Literal["stays", "leaves", "worked"]
type Fates = tuple[tuple[Waiting, Fate], ...]
type Models = frozenset[str | None]
# The newest turns a try may wake: the 429, another API error, and an interrupt.
TRIABLE = frozenset(("limit", "failed", "interrupted"))


class Looked(Frozen, frozen=True, kw_only=True):
    """A pane as the server's look found it now: its checkout, task and session; its newest
    turn; for the 429, its moment (None when its time does not read) and the model it names;
    whether Claude Code runs in the pane its open names; and, for a turn that ended after its
    own try, the model of the newest reply after that try (None when none reads)."""

    checkout: str
    task: str
    session: str
    state: State
    limit: Moment | None = None
    model: str | None = None
    claude: bool = False
    replied: str | None = None


class Replied(Frozen, frozen=True, kw_only=True):
    """The newest reply of a waiting model in any transcript of the Mac: its moment and
    model."""

    at: Moment
    model: str


class Merged(Frozen, frozen=True, kw_only=True):
    """The waiting panes after the look, before any try: the record's panes that stay and the
    new ones; the newest try of the wait; the models of the tries that worked; and whether the
    turn of a try runs."""

    panes: tuple[Waiting, ...] = ()
    tried: Moment | None = None
    worked: Models = frozenset()
    pending: bool = False

    def since(self) -> Moment | None:
        """The moment after which a reply brings a try: the newest try, else the newest 429;
        None while no pane waits."""
        newest = max((pane.limit for pane in self.panes), default=None)
        return self.tried or newest if self.panes else None

    def models(self) -> Models:
        """The models the waiting panes' 429s name, None for one that names none."""
        return frozenset(pane.model for pane in self.panes)


class Planned(Frozen, frozen=True, kw_only=True):
    """What the server does at this look: the record to write before any line, the panes that
    get the line now in their order, and whether they end the wait of their model (a try that
    worked), so that each leaves the record once its line went out."""

    wait: Wait
    tries: tuple[Waiting, ...] = ()
    burst: bool = False


@dataclass(frozen=True, slots=True)
class Found:
    """The panes of the look by their key."""

    by_key: Mapping[Key, Looked]

    @classmethod
    def of_look(cls, looked: tuple[Looked, ...]) -> Found:
        """The panes of the look `looked`."""
        return cls({key_of(one): one for one in looked})

    def of(self, pane: Waiting) -> Looked | None:
        """The pane `pane` as the look found it; None when the look did not reach it."""
        return self.by_key.get(key_of(pane))

    def ready(self, panes: Iterable[Waiting]) -> tuple[Waiting, ...]:
        """The panes of `panes` that a try may send its line."""
        return tuple(pane for pane in panes if triable(self.of(pane)))

    def fates(self, wait: Wait) -> Fates:
        """What becomes of each pane of the record `wait` after the look."""
        ends = (fate(pane, self.of(pane)) for pane in wait.panes)
        return tuple(zip(wait.panes, ends, strict=True))

    def worked(self, fates: Fates) -> Models:
        """The models whose limit the tries that worked ended."""
        tried = (pane for pane, end in fates if end == "worked")
        return frozenset(worked_model(pane, self.of(pane)) for pane in tried)

    def entered(self, wait: Wait, now: Moment) -> tuple[Waiting, ...]:
        """The panes the record `wait` did not hold whose newest turn is the 429."""
        known = {key_of(pane) for pane in wait.panes}
        fresh = (one for key, one in self.by_key.items() if key not in known)
        return tuple(filter(None, (entering(one, now) for one in fresh)))


def merged(wait: Wait, looked: tuple[Looked, ...], now: Moment) -> Merged:
    """The waiting panes after the look `looked` of the record `wait`, at `now`."""
    found = Found.of_look(looked)
    fates = found.fates(wait)
    stays = tuple(pane for pane, end in fates if end == "stays")
    return Merged(
        panes=(*stays, *found.entered(wait, now)),
        tried=wait.tried,
        worked=found.worked(fates),
        pending=any(running(pane, found.of(pane)) for pane in stays),
    )


def fate(pane: Waiting, seen: Looked | None) -> Fate:
    """What becomes of a pane of the record: it stays when the look did not reach it; it leaves
    when its session is gone, or when a turn after its 429 ended well with no try of Lem's; a
    try of Lem's worked when its turn ended well after it. An interrupt is no good end: the
    pane stays."""
    if seen is None or seen.state not in {"gone", "ended"}:
        return "stays"
    if seen.state == "ended" and pane.tried is not None:
        return "worked"
    return "leaves"


def worked_model(pane: Waiting, seen: Looked | None) -> str | None:
    """The model whose limit a try that worked ended: its reply's, else its pane's 429's."""
    replied = seen.replied if seen else None
    return replied or pane.model


def running(pane: Waiting, seen: Looked | None) -> bool:
    """Whether the turn of the pane's own try runs."""
    return pane.tried is not None and seen is not None and seen.state == "runs"


def entering(seen: Looked, now: Moment) -> Waiting | None:
    """A pane the record did not hold, when its newest turn is the 429: its 429's moment, or
    `now` when that time does not read."""
    if seen.state != "limit":
        return None
    return Waiting(
        checkout=seen.checkout,
        task=seen.task,
        session=seen.session,
        limit=seen.limit or now,
        model=seen.model,
    )


def planned(
    done: Merged, looked: tuple[Looked, ...], replied: Replied | None, now: Moment
) -> Planned:
    """The panes that get the line now and the record before any of them, from the waiting
    panes `done`, the look `looked` and the newest reply of a waiting model `replied`."""
    found = Found.of_look(looked)
    if done.worked:
        return burst(done, found, now)
    chosen = chosen_pane(done, found, replied, now)
    tries = (chosen,) if chosen else ()
    return Planned(wait=waited(done.panes, done.tried, now), tries=tries)


def burst(done: Merged, found: Found, now: Moment) -> Planned:
    """The tries that end the wait of the models that worked: each pane whose 429 names one of
    them or none leaves, and each such pane that is still at its 429 gets the line first."""
    ended = done.worked | {None}
    staying = tuple(pane for pane in done.panes if pane.model not in ended)
    tries = found.ready(pane for pane in done.panes if pane.model in ended)
    wait = waited((*staying, *tries), done.tried, now)
    return Planned(wait=wait, tries=tries, burst=True)


def chosen_pane(
    done: Merged, found: Found, replied: Replied | None, now: Moment
) -> Waiting | None:
    """The pane of a try due now: a reply of its model newer than the newest try brings one at
    once while no try's turn runs, else EVERY since the newest try (or the oldest 429)."""
    ready = found.ready(done.panes)
    if replied is not None and brings(done, replied):
        models = {replied.model, None}
        named = oldest(pane for pane in ready if pane.model in models)
        if named is not None:
            return named
    due = next_of(done.panes, done.tried)
    return oldest(ready) if due is not None and now >= due else None


def brings(done: Merged, replied: Replied) -> bool:
    """Whether the reply `replied` brings a try: it is newer than the newest try (or else the
    newest 429), and no try's turn runs."""
    since = done.since()
    return not done.pending and since is not None and replied.at > since


def triable(seen: Looked | None) -> bool:
    """Whether a try may send the pane its line: Claude Code runs in it, and its newest turn
    is the 429, another API error or an interrupt."""
    return seen is not None and seen.claude and seen.state in TRIABLE
