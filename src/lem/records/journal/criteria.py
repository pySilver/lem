"""The journal's entry of a run of the checks: the start of its check of the criteria."""

from lem.records.base import Moment, Sha, Tagged


class CriteriaRun(Tagged, tag="criteria-run", frozen=True, kw_only=True):
    """The check of the criteria begins on `tip`, in the preflight before the checks' first
    command, or after their commands when the preflight had none or an input of it moved:
    their tests run, or the run of them on record at `taken`, of the same inputs, is taken. The
    Timeline says that their tests run until their result is on record (`main` drew it from the
    gate events and the pass)."""

    at: Moment
    tip: Sha
    taken: Sha | None = None
