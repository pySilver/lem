"""One workspace's board as the board server keeps it in memory: the records, the settings, the
terminal's sessions, the merge bases, the tip of every local branch, the facts of each task's
branch at its tip, and the version a page and its stream compare. `observations.py` keeps one for
each workspace, and its watch reads it again each tick.

A tick reads what is cheap every time: the stamps of the watched files (`watched.py`), the
server's results of the owner's acts (`live.py`), every local branch's tip and origin's copy of
each branch the settings read in one `git for-each-ref`, `forge.json` at the wall clock,
for the pull requests a missed look starves (`missed.py`), and the files of the lines of an open
that wait (`heard.py`). The rest is read again only when its
inputs moved: the records whose `task.json` moved when a stamp moved; the settings when an
input of their load moved, by the keeper the Inbox look and the merge duty share
(`settings/views_kept.py`), with this tick's read of the tips; a task's branch facts when its
tip or its merge base with the base moved, which one `git merge-base` reads when the base's tip
moved; the terminal's sessions, the read of every window that judges the lines of an open
(only while one is on record) and the merge bases once in `REFRESH_SECONDS`.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.board import watched
from lem.board.pages import missed, snapshot
from lem.board.views import branch, gather, world
from lem.settings import views_kept
from lem.store import places, survey, tasks

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.settings.load import Loaded

# How often the terminal's sessions and the merge bases are read again, in seconds: the plan's
# guess inside the 5 s of its criteria (docs/plans/2026-11-29-board-card-opens-at-once.md).
REFRESH_SECONDS = 2.0

# The tips a task's branch facts were read at: its own, the base's, and the base's name.
type At = tuple[str | None, str | None, str]


@dataclass(frozen=True, kw_only=True, slots=True)
class Facts:
    """A task's branch facts (`found`), the tips they were read at (`at`), and the merge base
    of its tip with the base (`since`, None when it has none or the tip is not there): the
    facts are a function of the tip and the merge base alone (`branch.at_base`)."""

    at: At
    since: str | None
    found: branch.Branched

    def holds(self, tip: str, since: str | None) -> bool:
        """Whether these facts were read at the tip `tip` and the merge base `since`."""
        return self.at[0] == tip and self.since == since


@dataclass(frozen=True, kw_only=True, slots=True)
class Kept:
    """One workspace's board: its snapshot, every local branch's tip with origin's copies of the
    branches the settings read (`snapshot.tips_of`), each task's branch facts
    with the tips and the merge base they were read at, the digest of the watched files with
    the acts' results, the version, when the live facts were read, and why the branches did
    not read."""

    found: snapshot.Snapshot
    tips: Mapping[str, str]
    branches: Mapping[str, Facts]
    files: str
    version: str
    live_at: float
    problem: str | None = None

    def has(self, slug: str) -> bool:
        """Whether the board holds the task `slug`, its record readable or not."""
        read = self.found.read
        named = {record.task.slug for record in read.readable}
        return slug in named or slug in read.unread

    def others(self, slug: str | None) -> dict[str, branch.Branched]:
        """The branch facts of every task but `slug`, whose request reads its own tip."""
        return {
            name: facts.found for name, facts in self.branches.items() if name != slug
        }

    def at_tip(self, slug: str, tip: str) -> branch.Branched | None:
        """The branch facts of the task `slug` as kept, when they were read at the commit
        `tip`; none otherwise. The kept merge base is the one of the base this board read."""
        facts = self.branches.get(slug)
        if facts is None or facts.at[0] != tip:
            return None
        return facts.found


@dataclass(frozen=True, kw_only=True, slots=True)
class Tick:
    """One read of one workspace: the board kept before (None at the first), the workspace with
    its ports, Lem's home folder, the server's environment, the moment on its clock, and the
    records as they were last parsed, which the watch keeps from one tick to the next."""

    before: Kept | None
    here: Here
    home: Path
    environ: Mapping[str, str]
    now: float
    parsed: survey.Parsed = field(default_factory=survey.Parsed)

    def kept(self, acts: str) -> Kept:
        """The board now, with the results of the owner's acts `acts` in its version. The
        stamps and the tips are read before what they stand for, so a write between the two
        leaves the board's version older than its contents, and its pages owe a refresh."""
        stamps = watched.look(self.here.where.state, self.home, revision=acts).version
        tipped = snapshot.tips_of(self.here, base_of(self.before))
        tips = tipped.tips
        found = self.found(self.settings(tipped), stamps, tips)
        return Kept(
            found=found,
            tips=tips,
            branches=self.branches(found, tips),
            files=stamps,
            version=version_of(
                found, tips, stamps, missed.starved(self.here.where.state, found)
            ),
            live_at=self.now if self.live_due() else self.live_at(),
            problem=tipped.problem,
        )

    def live_due(self) -> bool:
        """Whether the terminal's sessions and the merge bases are read at this tick."""
        before = self.before
        return before is None or self.now - before.live_at >= REFRESH_SECONDS

    def live_at(self) -> float:
        """When the live facts kept were read."""
        return self.before.live_at if self.before else self.now

    def settings(self, tipped: snapshot.Tipped) -> Loaded:
        """The settings kept, or read again when one of their inputs moved
        (`settings/views_kept.py`), with the tick's one read of every branch's tip."""
        checkout, git = self.here.where.checkout, self.here.ports.git
        return views_kept.loaded(checkout, self.home, self.environ, git, tipped.found)

    def found(
        self, settings: Loaded, files: str, tips: Mapping[str, str]
    ) -> snapshot.Snapshot:
        """The records, read again when a stamp moved, with the live facts of their interval:
        only the records whose `task.json` moved are parsed again (`survey.Parsed`), so a
        write to another watched file, as a session's line in its `sessions.jsonl`, parses
        none."""
        before = self.before
        state = self.here.where.state
        unmoved = before is not None and before.files == files
        records = (
            before.found.read if before and unmoved else self.parsed.records(state)
        )
        if before is None or self.live_due():
            return snapshot.capture(
                self.here,
                settings,
                records,
                demo=(state / gather.DEMO).is_file(),
                fetched=snapshot.fetched_in(tips),
            )
        return snapshot.with_files(before.found, settings, records)

    def branches(
        self, found: snapshot.Snapshot, tips: Mapping[str, str]
    ) -> dict[str, Facts]:
        """Each task's branch facts, read again only for a task whose tip or merge base moved."""
        place = place_of(found)
        known = self.before.branches if self.before else {}
        named = (record for record in found.read.readable if record.task.branch)
        return {
            record.task.slug: self.branch(record, tips, place, known)
            for record in named
        }

    def branch(
        self,
        record: Record,
        tips: Mapping[str, str],
        place: world.Place,
        known: Mapping[str, Facts],
    ) -> Facts:
        """One task's branch facts at its tip, as kept while its tip and the base's stay."""
        tip = tips.get(record.task.branch or "")
        at = (tip, tips.get(place.base), place.base)
        kept = known.get(record.task.slug)
        if kept is not None and kept.at == at:
            return kept
        return moved(self.here, at, place, kept)


def moved(here: Here, at: At, place: world.Place, kept: Facts | None) -> Facts:
    """A task's branch facts after its tip or the base's moved, read at `at`: none for a tip
    git did not find; as kept while its tip and its merge base stay, so that a commit on the
    base reads one `git merge-base` for each task; else read again."""
    tip = at[0]
    if tip is None:
        return Facts(at=at, since=None, found=branch.Branched())
    git, checkout = here.ports.git, here.where.checkout
    since = git.merge_base(checkout, place.base, tip)
    if kept is not None and kept.holds(tip, since):
        return Facts(at=at, since=since, found=kept.found)
    found = branch.at_base(git, checkout, tip, since, place)
    return Facts(at=at, since=since, found=found)


def base_of(before: Kept | None) -> str | None:
    """The base that the kept settings name, whose copy at origin the tips take beside
    origin's default branch; none at the first tick, whose settings are read anyway."""
    if before is None:
        return None
    named = before.found.settings.branch
    return named.base


def recorded(state: Path, slug: str) -> bool:
    """Whether `state` holds a record of the task `slug`; a name that is no task's has none."""
    named = places.SLUG.fullmatch(slug) is not None
    return named and (places.task_folder(state, slug) / tasks.RECORD).is_file()


def version_of(
    found: snapshot.Snapshot,
    tips: Mapping[str, str],
    files: str,
    starved: tuple[int, ...],
) -> str:
    """The board's version: the watched files and the acts' results (`files`), with the live
    facts, every branch's tip and the pull requests a missed look starves beside them."""
    live = (found.revision(), tuple(sorted(tips.items())), starved)
    stamp = watched.ViewStamp(version=files, watched="")
    return stamp.with_live(repr(live) if any(live) else "").version


def place_of(found: snapshot.Snapshot) -> world.Place:
    """The workspace's place as a page names it, with the kept settings' base."""
    checkout = found.here.where.checkout
    named = found.settings.branch
    return world.Place(
        repo=checkout.name,
        base=named.base or "the base branch",
        path=str(checkout),
    )
