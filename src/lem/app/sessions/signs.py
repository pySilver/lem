"""The signs of work of a task's session, over its transcripts: the newest sign, whether a
shell command of it runs, whether they could be read, whether its newest turn runs, the moment
that turn ended, the plan limit that ended it, and whether an API error or an interrupt ended it
(`signs.read_signs` on `main`).

A session's transcripts are the ones of the task (the rule of the `Harness` port) whose agent
the `session-start` hook put on record in that agterm session, its pane matched in
no regard to case: an old pane's `/clear`, or a line with no pane, counts for none.
A live process gives the shell and the newest sign across transcripts. Without one, only
the main thread's own rows can keep its turn active. The end, limit, API error and interrupt
come from the same transcript as the turn.
A list of every task's session reads the transcripts of every task once for its pass and gives
each task its own (`listing`); each transcript's process is read at each session's read, and its
end again whenever its stamp moved (`claude_tail`).
With no process that reads, a native turn can still answer a wake.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.sessions import beside, log
from lem.model.owner.stalled import QUIET
from lem.ports.harness import Limit
from lem.records.base import Frozen, Moment
from lem.store import sessions

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.ports.harness import Harness, Signs, Transcript


type Pairs = tuple[tuple[Transcript, Signs], ...]
type Counted = tuple[Transcript, ...]


class Read(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A session's signs of work: its newest sign, a shell command that runs, whether they
    read, whether its newest turn runs or ended, the moment it ended, the plan limit that
    ended it, whether an API error ended it, the limit's or another, and whether an interrupt
    ended it."""

    sign: Moment | None = None
    shell: bool = False
    signs: bool = False
    turn: str | None = None
    ended: Moment | None = None
    limit: Limit | None = None
    api_error: bool = False
    interrupted: bool = False

    def progress(self) -> Moment | None:
        """Without a process read, only a completed turn proves work to the guard."""
        if self.signs:
            return self.sign
        return None if self.interrupted else self.ended


def own_transcripts(
    here: Here, slug: str, session: str, counted: Counted | None = None
) -> tuple[Transcript, ...]:
    """The task's transcripts whose agent's session started in the terminal session
    `session`, matched by agent and session id, so that two agents in one folder never share
    a transcript, among `counted`, the task's transcripts as one read of every task's gave them
    (`Harness.transcripts_by_task`); the harness reads them now with none."""
    lines = sessions.read(here.folder(slug))
    identities = {
        (line.agent, line.session_id) for line in lines if log.same(line.pane, session)
    }
    found = here.ports.harness.transcripts(slug) if counted is None else counted
    return tuple(one for one in found if (one.agent, one.session_id) in identities)


def read_signs(
    here: Here, slug: str, session: str, now: datetime, counted: Counted | None = None
) -> Read:
    """The task's signs in `session`. A turn start can outlive a dead agent. Without
    a process read, trust it only until the guard's quiet interval has passed."""
    harness = here.ports.harness
    found = own_transcripts(here, slug, session, counted)
    pairs = tuple((one, harness.signs(one)) for one in found)
    read = combined(pairs, harness)
    if read.turn != "runs" or read.signs:
        return read
    if read.sign is None or now - read.sign >= QUIET:
        return replace(read, turn=None)
    return read


def combined(pairs: Pairs, harness: Harness) -> Read:
    """Prefer a live process. A transcript alone can give the turn but no shell evidence."""
    stamps = (one.sign for _, one in pairs if one.sign is not None)
    newest = max(stamps, default=None)
    main = main_of(pairs, harness)
    if main is None:
        return Read(sign=newest)
    return Read(
        sign=newest if main.read else main.sign,
        shell=any(one.shell for _, one in pairs if one.read),
        signs=main.read,
        turn=main.turn,
        ended=main.ended,
        limit=main.limit,
        api_error=main.api_error,
        interrupted=main.interrupted,
    )


def main_of(pairs: Pairs, harness: Harness) -> Signs | None:
    """The newest main thread of the live processes, else the newest native turn."""
    live = tuple(pair for pair in pairs if pair[1].read)
    turns = live or tuple(pair for pair in pairs if pair[1].turn)
    if not turns:
        return None
    mains = beside.main_signs(harness)
    return max(turns, key=partial(main_stamp, mains))[1]


def main_stamp(mains: beside.MainSigns, pair: tuple[Transcript, Signs]) -> float:
    """The newest sign of a transcript's main thread, as a number to compare."""
    return stamp(mains.main_sign(pair[0]))


def stamp(moment: datetime | None) -> float:
    """A moment as a number to compare; 0 with none."""
    return moment.timestamp() if moment else 0
