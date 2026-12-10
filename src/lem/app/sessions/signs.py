"""The signs of work of a task's session, over its Claude Code sessions: the newest sign, whether a
shell command of it runs, whether they could be read, whether its newest turn runs, the moment
that turn ended, the plan limit that ended it, and whether an API error or an interrupt ended it
(`signs.read_signs` on `main`).

A session's transcripts are the ones of the task (the harness's rule of the design's part 3)
whose Claude Code session the `session-start` hook put on record in that agterm session, its pane
matched in no regard to case: an old pane's `/clear`, or a line with no pane, counts for none.
The newest sign is the newest of all transcripts. The turn and shell come from transcripts
whose process the harness could read, and the turn's end, its limit, its API error and its
interrupt from the same transcript as the turn.
A list of every task's session reads the transcripts of every task once for its pass and gives
each task its own (`listing`); each transcript's process is read at each session's read, and its
end again whenever its stamp moved (`claude_tail`).
With no process that reads, the guard reads the task's record alone.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.sessions import beside, log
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
    here: Here, slug: str, session: str, counted: Counted | None = None
) -> Read:
    """The signs of the agterm session `session` of the task, among `counted` when it is given
    (`own_transcripts`); not read when none of its transcripts reads. Each transcript's
    process is read now, and its end again when its stamp moved."""
    harness = here.ports.harness
    found = own_transcripts(here, slug, session, counted)
    pairs = tuple((one, harness.signs(one)) for one in found)
    return combined(pairs, harness)


def combined(pairs: Pairs, harness: Harness) -> Read:
    """The newest transcript sign, the shell of processes that read, and the turn, its end, its
    limit, its API error and its interrupt of the main one among them."""
    stamps = (one.sign for _, one in pairs if one.sign is not None)
    newest = max(stamps, default=None)
    live = tuple(pair for pair in pairs if pair[1].read)
    if not live:
        return Read(sign=newest)
    main = main_of(live, harness)
    return Read(
        sign=newest,
        shell=any(one.shell for _, one in live),
        signs=True,
        turn=main.turn,
        ended=main.ended,
        limit=main.limit,
        api_error=main.api_error,
        interrupted=main.interrupted,
    )


def main_of(live: Pairs, harness: Harness) -> Signs:
    """The signs of the main transcript of `live`: the one whose main thread signed last."""
    mains = beside.main_signs(harness)
    _, main = max(live, key=partial(main_stamp, mains))
    return main


def main_stamp(mains: beside.MainSigns, pair: tuple[Transcript, Signs]) -> float:
    """The newest sign of a transcript's main thread, as a number to compare."""
    return stamp(mains.main_sign(pair[0]))


def stamp(moment: datetime | None) -> float:
    """A moment as a number to compare; 0 with none."""
    return moment.timestamp() if moment else 0
