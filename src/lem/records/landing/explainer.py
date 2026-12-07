"""The end of the builder that makes the explainer page of a merge that is the owner's:
`explainer/TIP/explainer.json` in the task's folder, beside the page, `explainer.html`, under the
tip the page explains (`model/landing/explainer.py`).

`round` is the landing's round the page was made in: a key beside the keys of Lem 0.4.26, which
reads a record that has it and writes one without it (None).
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
