"""The end of the builder that makes the explainer page of a pull request:
`explainer/TIP/explainer.json` in the task's folder, beside the page, `explainer.html`, under the
tip the page explains (`model/landing/explainer.py`).

`round` is the landing's round the page was made in: a key beside the keys of Lem 0.4.26, which
reads a record that has it and writes one without it (None).

His look at a page, `explainer/looks/AT/look.json` beside its copy of the page he got, is a new
file that Lem 0.4.26 never reads (`model/landing/last_look.py`).
"""

from lem.records.base import Frozen, Moment, Sha


class Page(Frozen, frozen=True, kw_only=True):
    """The tip whose page it is, whether the builder made it, or why it did not (`why`), the
    moment `lem land explainer` wrote it down, and the landing's round then."""

    tip: Sha
    made: bool
    why: str | None = None
    at: Moment
    round: int | None = None


class Look(Frozen, frozen=True, kw_only=True):
    """His look at the page of a merge: the tip his merge question went for, the base its
    proposal's checks ran on (`Proposed.base`), and the moment the Inbox took the question. It is
    written once, when the question goes with the page, and never again."""

    tip: Sha
    base: Sha
    at: Moment
