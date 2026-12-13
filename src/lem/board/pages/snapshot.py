"""The records and the live facts shared by a page and its version, the lines of an open that wait
(`heard.py`), and the tips of every local branch with origin's copies of the branches the settings
read."""

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from lem.app.owner import line_looks, merge_bases, sessions
from lem.board.pages import heard, ref_files
from lem.kernel import clock
from lem.ports.faults import Unanswered
from lem.settings.base_copy import FETCHED

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.ports.git_refs import Tips
    from lem.settings.effective import Effective
    from lem.settings.load import Loaded
    from lem.store.survey import Survey


@dataclass(frozen=True, kw_only=True, slots=True)
class Tipped:
    """The tips a board reads by name (`tips_of`), git's read of every branch they come from
    (None when git did not say), and why none read."""

    tips: dict[str, str]
    found: Tips | None = None
    problem: str | None = None


@dataclass(frozen=True, kw_only=True, slots=True)
class Snapshot:
    """The records and the live facts shared by a page and its version, the settings they
    were read with (`loaded`), the lines of an open that wait, as their files read at this tick
    and the read of every window kept (`windows`) judge them, and that read."""

    here: Here
    loaded: Loaded
    at: datetime
    read: Survey
    listed: sessions.Listed | None
    unknown: str | None
    bases: merge_bases.Bases
    revised: str = ""
    lines: line_looks.Lines = field(default_factory=line_looks.Lines)
    windows: heard.Heard = field(default_factory=heard.Heard)

    @property
    def settings(self) -> Effective:
        """The settings in force."""
        return self.loaded.settings

    def revision(self) -> str:
        """The session facts the views use, the reason they are unknown, and the base tree, as
        the live read gave them (`revision_of`): a tick that reads no live facts keeps them, so
        it keeps their words too; with the lines of an open that show and the session's name
        each shows, as this tick judged them, so that a page draws again when one shows or
        goes."""
        lines = heard.said(self.lines)
        return repr((self.revised, lines)) if lines else self.revised


def revision_of(
    listed: sessions.Listed | None, unknown: str | None, bases: merge_bases.Bases
) -> str:
    """The words of the session facts the views use, the reason they are unknown, and the
    base tree; none with none of them."""
    showed = listed or {}
    visible = tuple(
        (slug, sessions.session_of(entry, entry.since, None, known=True))
        for slug, entry in sorted(showed.items())
    )
    refs = tuple(sorted(bases.refs.items()))
    if visible or unknown or refs:
        return repr((visible, unknown, refs))
    return ""


def capture(
    here: Here,
    loaded: Loaded,
    read: Survey,
    *,
    demo: bool,
    fetched: Mapping[str, str] | None = None,
) -> Snapshot:
    """Ask the terminal and git only for facts that a workspace page can display; `fetched`,
    origin's copies of branches by name as the tick's tips read them, saves their reads."""
    at = clock.now()
    listed, unknown = sessions.sessions_of(here, at, read.readable, demo=demo)
    shown = None if unknown else listed
    bases = merge_bases.gathered(
        here,
        loaded.settings.branch,
        read.readable,
        own_land=loaded.own_land,
        fetched=fetched,
    )
    return heard_now(
        Snapshot(
            here=here,
            loaded=loaded,
            at=at,
            read=read,
            listed=shown,
            unknown=unknown,
            bases=bases,
            revised=revision_of(shown, unknown, bases),
        )
    )


def heard_now(found: Snapshot) -> Snapshot:
    """The snapshot with the lines of an open read from their files now, and judged by a read
    of every window made now, only while one is on record."""
    panes = heard.files(found.here)
    windows = heard.heard_of(found.here, panes)
    return replace(found, lines=heard.judged(panes, windows), windows=windows)


def with_files(found: Snapshot, loaded: Loaded, read: Survey) -> Snapshot:
    """Read a page with fresh files and the shared terminal and base facts: the lines of an
    open are read from their files again and judged by the read of every window kept."""
    return replace(
        found,
        loaded=loaded,
        read=read,
        at=clock.now(),
        bases=replace(
            found.bases, settings=loaded.settings.branch, own_land=loaded.own_land
        ),
        lines=heard.judged(heard.files(found.here), found.windows),
    )


def tips_of(here: Here, base: str | None) -> Tipped:
    """Every local branch's tip by its name, and by its full ref origin's copy of each branch
    the settings read (`settings/base.py`): origin's default branch and the base `base` that
    its file names. All in one read, kept while the ref files stay (`ref_files.py`), which the
    settings' keeper takes too (`settings/views_kept.py`); none, and why, when git did not
    say. Origin's copies are there so that a commit of the team's file that a fetch brings to
    origin's copy alone moves the board's version, as it moves the settings the board reads
    (`base_copy.newest`)."""
    checkout = here.where.checkout
    try:
        found = ref_files.REFS.tips(here.ports.git, checkout)
    except Unanswered as error:
        return Tipped(
            tips={}, problem=f"The branches of {checkout} did not read: {error}"
        )
    fetched = found.fetched
    read = sorted({name for name in (found.default, base) if name in fetched})
    copies = {f"{FETCHED}{name}": fetched[name] for name in read}
    return Tipped(tips={**found.local, **copies}, found=found)


def fetched_in(tips: Mapping[str, str]) -> dict[str, str]:
    """Origin's copies among the tips of `tips_of`, by the branch's name."""
    return {
        name.removeprefix(FETCHED): sha
        for name, sha in tips.items()
        if name.startswith(FETCHED)
    }
