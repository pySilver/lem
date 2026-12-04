"""What a page of `plannotator annotate FILE --gate --json` gives: its ready line, and the one
decision line it prints at its end, a union told apart by `decision`.

The ready line is the JSON line Plannotator appends to `PLANNOTATOR_READY_FILE` when the page
answers (its `packages/server/shared-handlers.ts`, `handleServerReady`). The decision line is
`apps/hook/server/annotate-output.ts`: `approved` (with `feedback` when the owner approved with
notes), `annotated` with his notes, or `dismissed` when he closed the page. A
`setup-goal` page ends `dismissed` too, with the same record (`plannotator_interview`).
"""

from lem.records.base import Frozen


class Ready(Frozen, frozen=True, kw_only=True):
    """A page's ready line: the page's address, the one key of it Lem reads."""

    url: str


class Approved(Frozen, frozen=True, kw_only=True, tag_field="decision", tag="approved"):
    """The owner pressed Approve, with his notes when he wrote some."""

    feedback: str | None = None


class Annotated(
    Frozen, frozen=True, kw_only=True, tag_field="decision", tag="annotated"
):
    """The owner sent his notes, as Plannotator writes them in one Markdown text."""

    feedback: str


class Dismissed(
    Frozen, frozen=True, kw_only=True, tag_field="decision", tag="dismissed"
):
    """The owner closed the page: neither his yes nor his no."""


type AnnotateEnd = Approved | Annotated | Dismissed
