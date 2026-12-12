"""The end of the builder that makes the explainer page of a pull request:
`explainer/TIP/explainer.json` in the task's folder, beside the page, `explainer.html`, under the
tip the page explains (`model/landing/explainer.py`).

`round` is the landing's round the page was made in, and `since` the owner's look the page opens
with (`explainer/looks/SINCE/`, the folder of that look): each a key beside the keys of Lem 0.4.26,
which reads a record that has it and writes one without it (None).

A page that stands through a clean rebase (`model/landing/page_stands.py`) is a copy of the page
of the tip proposed before, written as a made page of the new tip in the landing's round, so that
each reader that finds a page by its tip reads it as it reads a builder's. Beside the keys of Lem
0.4.31 it names the tip and the round of the page it copies (`copied_from`, `copied_round`) and
the tip the page and its picture were first made for by a builder (`first_tip`, which each copy
carries over); and a page a builder made after a clean rebase names why the page proposed before
did not stand (`fresh`, a cause of `page_stands.Fresh`, with `fresh_part`, the heading of the
part of the lines that differs). Lem 0.4.31 reads past each of them, and reads a copy as a made
page of its tip; a record of Lem 0.4.31 has none of them (None), and its page was made by a builder
for its own tip.

His look at a page, `explainer/looks/AT/look.json` beside its copy of the page he got, is a new
file that Lem 0.4.26 never reads (`model/landing/last_look.py`).
"""

from lem.records.base import Frozen, Moment, Sha


class Page(Frozen, frozen=True, kw_only=True):
    """The tip whose page it is, whether the builder made it, or why it did not (`why`), the
    moment `lem land explainer` wrote it down, the landing's round then, and the owner's last
    look the page opens with, by the name of its folder under `explainer/looks/` (`since`): the
    one `lem land explainer` gave the builder, None on a first look, when what changed since it
    cannot be shown, and for a page not made. For a copy of a page that stands: the tip and the
    round of the page it copies, and the tip a builder first made the page for (each None for a
    page a builder made). For a page a builder made after a clean rebase: the cause why the page
    proposed before did not stand, and the heading of the first part of the lines that differs
    (None otherwise)."""

    tip: Sha
    made: bool
    why: str | None = None
    at: Moment
    round: int | None = None
    since: str | None = None
    copied_from: Sha | None = None
    copied_round: int | None = None
    first_tip: Sha | None = None
    fresh: str | None = None
    fresh_part: str | None = None

    def first(self) -> Sha:
        """The tip the page and its picture were first made for by a builder: its own tip for
        a page a builder made, and for a record of Lem 0.4.31."""
        return self.first_tip or self.tip


class Look(Frozen, frozen=True, kw_only=True):
    """His look at the page of a merge: the tip his merge question went for, the base its
    proposal's checks ran on (`Proposed.base`), and the moment the Inbox took the question. It is
    written once, when the question goes with the page, and never again."""

    tip: Sha
    base: Sha
    at: Moment
