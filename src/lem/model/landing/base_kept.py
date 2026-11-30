"""The record `base` writes: where the branch is on the base, a conflict a builder resolves,
the built files Lem rebuilt, and the polish pass carried through the rebase (`land.cmd_base`
and `land.through_rebase` on `main`).

A rebuild is noted on the mark of the rebase at each stop, before the rebase goes on, so that a
stop between the rebase and its record still names it; the record of the rebase moves it to the
landing's rebuilds, and an undone rebase or a new mark drops it with the mark."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import rebuild, review_cover
from lem.records.landing.record import Landing
from lem.records.landing.start import Based, Resolution

if TYPE_CHECKING:
    from lem.model.landing.rebased import Paths
    from lem.model.landing.world import World
    from lem.records.base import Sha
    from lem.records.landing.start import Polished, Rebuilt
    from lem.records.record import Record


def resolved(
    landing: Landing, based: Based, files: tuple[str, ...]
) -> Resolution | None:
    """The resolution of a conflict this landing met, once a builder rebased the branch past
    it: the tip he made, on the base he made it on, with every file git's merge meets a
    conflict in (`files`). One that waits keeps its tip before."""
    found = landing.resolution
    if found is None or found.after != found.before:
        return found
    if based.tip == found.before:
        return found
    joined = tuple(sorted({*found.files, *files}))
    return replace(found, after=based.tip, base=based.base, files=joined)


def resolution_after(landing: Landing, based: Based, files: Paths) -> Resolution | None:
    """The resolution after the move: for a rebase in which Lem rebuilt built files, the one
    a builder's resolution leaves, with the files it rebuilt, those of a resolution that waits
    and `files`, from the tip before to the tip it made, on its base; else the resolution
    `resolved` gives. The tip before is the one a resolution that waits keeps, the tip the
    conflict met, as `resolved` keeps it, else the tip before the rebase."""
    if not based.rebuilt:
        return resolved(landing, based, files)
    found = landing.resolution
    paths = {one.path for one in based.rebuilt} | set(files)
    before = based.before
    if found is not None and found.after == found.before:
        paths.update(found.files)
        before = found.before
    return Resolution(
        files=tuple(sorted(paths)),
        before=before,
        after=based.tip,
        base=based.base,
    )


def kept(
    record: Record, based: Based, polished: Polished | None, files: Paths = ()
) -> Record:
    """The record with the branch on the base, a waiting resolution resolved with `files`,
    a rebuild of the move recorded as its resolution and added to the landing's rebuilds,
    and the polish pass carried through the rebase."""
    landing = record.landing or Landing()
    changed = replace(
        landing,
        based=based,
        resolution=resolution_after(landing, based, files),
        polished=polished,
        rebuilt=rebuild.summed(landing.rebuilt, based.rebuilt),
    )
    return replace(record, landing=changed)


def conflicted(record: Record, world: World, files: tuple[str, ...]) -> Record:
    """The record of a conflict with the base: the files a builder resolves and the tip before
    it, which a conflict met before in this landing keeps."""
    landing = record.landing or Landing()
    found = landing.resolution
    tip = world.tip or world.base
    if found is not None and found.after == found.before:
        joined = tuple(sorted({*found.files, *files}))
        waiting = replace(found, files=joined, base=world.base)
    else:
        waiting = Resolution(files=files, before=tip, after=tip, base=world.base)
    return replace(record, landing=replace(landing, resolution=waiting))


def marked(record: Record, world: World, fork: Sha) -> Record:
    """The record before a rebase: the tip as it is, on the commit it forked from origin's
    base (`fork`), so that a stop between the rebase and its record still names the tip
    before it, which git's `ORIG_HEAD` confirms (`base_after.recovered`), and the tip of the
    review that covers it, read from the record before the mark replaces it
    (`review_cover.covering`), by which the rebase's record judges the carry. The mark carries
    nothing (`carried` false), so no reader of the carry takes its review for one."""
    landing = record.landing or Landing()
    tip, now = world.tip or fork, world.now
    mark = Based(
        tip=tip,
        base=fork,
        before=tip,
        carried=False,
        reviewed=review_cover.covering(landing, world),
        at=now,
    )
    changed = replace(landing, based=mark)
    return replace(record, landing=changed)


def noted(record: Record, made: tuple[Rebuilt, ...]) -> Record:
    """The record with the rebuilds `made` on the mark of the rebase in progress, before it
    goes on; one with no mark is left as it is."""
    landing = record.landing or Landing()
    mark = landing.based
    if mark is None:
        return record
    noting = replace(mark, rebuilt=rebuild.summed(mark.rebuilt, made))
    return replace(record, landing=replace(landing, based=noting))


def unmarked(record: Record, based: Based | None) -> Record:
    """The record with `based` as it was before the mark of a rebase that was undone, which
    drops the rebuilds on the mark."""
    landing = record.landing or Landing()
    return replace(record, landing=replace(landing, based=based))
