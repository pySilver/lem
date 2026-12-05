"""The end of the builder that makes the explainer page of a merge that is the owner's:
`explainer/TIP/explainer.json` in the task's folder, beside the page, `explainer.html`, under the
tip the page explains (`model/landing/explainer.py`).

A new file of this release: the release before reads no file of `explainer/`.
"""

from lem.records.base import Frozen, Moment, Sha


class Page(Frozen, frozen=True, kw_only=True):
    """The tip whose page it is, whether the builder made it, or why it did not (`why`), and the
    moment `lem land explainer` wrote it down."""

    tip: Sha
    made: bool
    why: str | None = None
    at: Moment
