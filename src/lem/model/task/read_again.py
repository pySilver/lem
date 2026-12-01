"""A read of a request again (`lem task read` on a task with a shape): it keeps who wrote the
request and whether the owner's words fit one open task, when it does not name them, since a
flag that is not given reads as no word, never as a "no". A full read of 2026-12-01 found that
a read again without `--someone-else` let Lem approve a teammate's ticket in the owner's name.
The careful topics stay each read's own: a later read of the cause may judge them again.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

if TYPE_CHECKING:
    from lem.records.task import Shape


def kept(before: Shape | None, given: Shape) -> Shape:
    """The shape `given`, with who wrote the request and whether the owner's words fit the one
    open task, from the read `before` when `given` does not name them; the type, its reason,
    the track, the careful topics and what comes next are its own."""
    if before is None:
        return given
    return replace(
        given,
        fits=given.fits or before.fits,
        someone_else=given.someone_else or before.someone_else,
    )
