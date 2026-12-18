"""The end of the builder that makes the explainer page of a pull request:
`explainer/TIP/explainer.json` in the task's folder, beside the page, `explainer.html`, under
the tip the page explains (`model/landing/explainer.py`).

`round` names the landing's round and `since` the owner's look the page opens with.
`explainer/looks/AT/look.json` sits beside the copy he got (`model/landing/last_look.py`).

After a clean rebase, write a page that stands under the new tip so every reader finds it there
(`model/landing/page_stands.py`). Each copy keeps its source tip and round and carries
`first_tip` along. A fresh page names why the old one failed and which part differed first.

After a conflict, `model/landing/page_kept.py` names the tip the builder started from, the parts
and criteria made again and the conflict files. A whole page has none of them. Lem 0.4.31 reads
past those keys and sees a made page of its own tip.
"""

from lem.records.base import Frozen, Moment, Sha


class Page(Frozen, frozen=True, kw_only=True):
    """What page the tip got, or why it got none. `since` names the owner's look to compare
    against, None if there is no comparison to show. The source of a copy, the cause of a fresh
    page and the parts remade after conflict tell how much of the last proposal stood.
    """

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
    kept_from: Sha | None = None
    remade: tuple[str, ...] | None = None
    remade_criteria: tuple[int, ...] | None = None
    conflict: tuple[str, ...] | None = None

    def first(self) -> Sha:
        """The tip the page and its picture were first made for by a builder: its own tip for
        a page a builder made, and for a record of Lem 0.4.31."""
        return self.first_tip or self.tip


class Kept(Frozen, frozen=True, kw_only=True):
    """What the step `explainer` named to the builder of the page of `tip` in the landing's round
    `round`, when it starts from the page of the tip proposed before (`kept_from`): the keys of the
    parts to make again in the page's order, the numbers of the criteria to make again, and the
    conflict files. It is `explainer-draft/TIP-old-page.json` in the task's folder, which only this
    release reads, and `--made` copies it into the page record (`Page`)."""

    tip: Sha
    round: int
    kept_from: Sha
    remade: tuple[str, ...]
    criteria: tuple[int, ...]
    conflict: tuple[str, ...]


class Look(Frozen, frozen=True, kw_only=True):
    """His look at the page of a merge: the tip his merge question went for, the base its
    proposal's checks ran on (`Proposed.base`), and the moment the Inbox took the question. It is
    written once, when the question goes with the page, and never again."""

    tip: Sha
    base: Sha
    at: Moment
