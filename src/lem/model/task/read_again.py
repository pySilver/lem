"""A read of a request again (`lem task read` on a task with a shape): it keeps each fact of
the read before that it does not name, since a flag that is not given reads as no word, never
as a "no". A full read of 2026-12-01 found that a read again without `--someone-else` let Lem
approve a teammate's ticket in the owner's name.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

if TYPE_CHECKING:
    from lem.records.task import Shape


def kept(before: Shape | None, given: Shape) -> Shape:
    """The shape `given`, with each fact of the read `before` it does not name: who wrote the
    request, whether the owner's words fit the one open task, and the careful topics. Topics
    it names replace the old ones; the type, its reason, the track and what comes next are its
    own."""
    if before is None:
        return given
    return replace(
        given,
        careful=given.careful or before.careful,
        fits=given.fits or before.fits,
        someone_else=given.someone_else or before.someone_else,
    )
