"""`lem session wake`: a line `lem: SLUG WHY` to the pane of the task's live session that its open
names, the left one unless it is the owner's own session of a here shape, or a new session when
none carries it (`log.carrier`; `session.cmd_wake` on `main`). The session, in any open window of
this Mac, and its pane come from one look (`seen.look`), and the line goes to the open's stable
token when it names one (`Seen.to`); a session whose pane the look cannot place is refused, and
nothing opens beside it.

The agent reads the task's files, never the line. A wake keeps the pull request's head it was
for, so that a conflict is woken once for each head, and a wake of the merge line keeps the
commit of origin's base it was for too (`Aim`), so that it is woken once for each tip and base.
With no live session it opens one, as
`open --why WHY`; but the owner's act on a task that then gets no session (a park) has nothing to
wake, and is no refusal; and a thing of the task in the owner's Inbox opens no session, since it
waits there for the session that comes. The guard's status message is `guard_steps.status`.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import clean_taken
from lem.app.sessions import log, opening, seen
from lem.app.sessions.acts import Wake, WakeWhy
from lem.ports.terminal import Pane
from lem.records.base import Frozen, Moment
from lem.store import tasks

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here


class Woken(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The wake: the session it reached or opened, why, whether a line went to a live session,
    and whether a session was opened."""

    task: str
    session: str | None
    why: str
    woke: bool
    opened: bool
    say: str


class Aim(Frozen, frozen=True, kw_only=True):
    """What a wake is for: why, the pull request's head (or for `sync` the base commit to take
    in), the commit of origin's base a wake of the merge line names, and the moment since which
    a wake on record counts as one for this aim (`since`: the record it answers, a refusal, a
    proposal, a wait in the queue or the owner's approval), which no act keeps: a wake before
    that record was not for it."""

    why: WakeWhy
    head: str | None = None
    base: str | None = None
    since: Moment | None = None

    def at(self, now: datetime) -> datetime:
        """The moment of this wake's acts on record: `now`, or the aim's `since` when that is
        later (a record written by the real clock after the moment the server's tick began),
        so that the wake counts for the aim at the next look."""
        return now if self.since is None else max(now, self.since)

    def act(self, session: str, now: datetime) -> Wake:
        """The act on record of this wake of the session `session`, at `self.at(now)`."""
        return Wake(
            at=self.at(now),
            session=session,
            why=self.why,
            head=self.head,
            base=self.base,
        )

    def line(self, slug: str) -> str:
        """The line of this wake to the session of the task `slug`."""
        return f"lem: {slug} {self.why}"

    def counted_from(self, moment: Moment) -> Aim:
        """This aim, with only the wakes on record at `moment` or after counted for it."""
        return msgspec.structs.replace(self, since=moment)


def carried(here: Here, slug: str, now: datetime, shown: seen.Seen) -> bool:
    """Whether a live session carries the task now, by its acts read now and the terminal as
    the read `shown` gave it; not for a session whose pane the read cannot place."""
    acts = log.read(here.folder(slug))
    return isinstance(shown.carried(log.carrier(acts), acts, now), Pane)


def wake(here: Here, slug: str, why: WakeWhy, head: str | None, now: datetime) -> Woken:
    """Send the line to the task's live session, or open one."""
    return sent(here, slug, Aim(why=why, head=head), now)


def sent(here: Here, slug: str, aim: Aim, now: datetime) -> Woken:
    """Send the line for `aim` to the task's live session, or open one; the act on record
    names its head and its base. Refused for a session whose pane the look cannot place."""
    acts = log.read(here.folder(slug))
    newest = log.carrier(acts)
    shown = seen.look(here)
    pane = shown.carried(newest, acts, now)
    if isinstance(pane, seen.Unplaced):
        raise pane.refused(slug)
    to = shown.to(newest)
    if newest is None or pane is None or to is None:
        return opened(here, slug, aim, now)
    here.ports.terminal.tell_pane(to, aim.line(slug))
    log.reached(here.folder(slug), aim.act(newest.session, now))
    return Woken(
        task=slug,
        session=newest.session,
        why=aim.why,
        woke=True,
        opened=False,
        say=f"the session `{pane.name}` of {slug} got `{aim.line(slug)}`",
    )


def stays(here: Here, slug: str, why: WakeWhy) -> bool:
    """Whether a wake with no live session opens none: the Inbox's, the owner's act on a task
    that gets no session, and the `merged` wake of a task whose cleanup ran already or that
    the server cleans now (`clean_taken.due`), whose own part is a live session's alone."""
    record = tasks.read(here.where.state, slug)
    if why == "inbox":
        return True
    if why == "owner":
        return here.phase_or_none(record.task) is None
    landing = record.landing
    ended = landing is not None and landing.phase == "ended"
    return why == "merged" and (ended or clean_taken.due(here.where.state, record))


def opened(here: Here, slug: str, aim: Aim, now: datetime) -> Woken:
    """With no live session: nothing for the Inbox, a task that gets no session on the
    owner's act, or the `merged` wake of a task whose cleanup ran already (its own part is a
    live session's alone), else a new session, and for a wake with a head its act beside the
    open; both acts are at the aim's moment (`Aim.at`)."""
    why = aim.why
    if stays(here, slug, why):
        said = f"no session of {slug} runs, and nothing opens one for this wake"
        return Woken(
            task=slug, session=None, why=why, woke=False, opened=False, say=said
        )
    made = opening.open_session(here, slug, why, None, aim.at(now))
    if aim.head:
        log.reached(here.folder(slug), aim.act(made.session, now))
    return Woken(
        task=slug,
        session=made.session,
        why=why,
        woke=False,
        opened=not made.already,
        say=made.said(),
    )
