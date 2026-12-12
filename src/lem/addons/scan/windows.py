"""The part of a here session's transcript that the scan reads: the owner's own Claude Code session,
which shaped a task where he typed `/lem new` (`lem session open SLUG --why here`), holds his own
work before and after the shape in the same file.

A session line whose agterm id a here open of its task names (`acts.HERE`) is read from that
open's moment to the first close of the session after it on record, or on while there is none;
the scan reads it as a transcript of that task, once for each task it shaped, each within its own
window. Any other line, an orphan line of a here open that stopped before its act too, reads
whole, as before.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.app.sessions.acts import HERE, Act, Close, Open
from lem.records.base import Frozen, Moment
from lem.records.scan_reads import Transcript
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.sessions import SessionLine


class Window(Frozen, frozen=True, kw_only=True):
    """The shape of a here session: from its open to its close, None while it runs."""

    since: Moment
    until: Moment | None = None


def window_of(state: Path, line: SessionLine) -> Window | None:
    """The window of the session `line` when a here open of its task names its agterm session;
    None for any other line, which the scan reads whole."""
    if line.pane is None:
        return None
    folder = places.task_folder(state, line.task)
    acts = log.of_session(log.read(folder), line.pane)
    opens = [act.at for act in acts if here_open(act)]
    if not opens:
        return None
    since = opens[-1]
    return Window(since=since, until=closed_after(acts, since))


def closed_after(acts: tuple[Act, ...], since: Moment) -> Moment | None:
    """The moment of the first close among `acts` at or after `since`, None for none."""
    closes = (act.at for act in acts if isinstance(act, Close))
    return min((moment for moment in closes if moment >= since), default=None)


def here_open(act: Act) -> bool:
    """Whether the act is a here open."""
    return isinstance(act, Open) and act.why == HERE


def within(
    line: SessionLine, since: Moment | None, window: Window
) -> Transcript | None:
    """The transcript of the here session `line`, read within its `window` and since the
    checkout's `since`; None when the shape ended before `since`."""
    if since is not None and window.until is not None and window.until < since:
        return None
    start = window.since if since is None else max(since, window.since)
    return Transcript(
        path=line.transcript,
        task=line.task,
        claude=line.claude,
        since=start,
        until=window.until,
    )
