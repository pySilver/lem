"""What a refusal of the merge keeps, and the owner's merge that a moved base refused
(`landing.md` D, "Standing merge"; E, "Owner merge refused for the base"; `main:land.cmd_merge`,
`kept_refusal`).

The merge agent's merge refused by Lem's rules is kept for its tip (`Refused`), so the server
tries that tip no more and the owner reads why. The owner's own word, for the tip he saw, refused
because the base moved, is kept with his merge standing: whether it stands is the one rule
(`merge_approval.stands`), and the board's server carries it out after checks on the rebased
change. GitHub's refusal of his own word for a head behind its
base keeps his merge standing the same way, with no refusal kept (`behind_kept.py`). Only his word
makes a standing merge, and `merge_approval.py` writes it. The server can record that the base
moved again for an approval that already stands.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from lem.kernel.errors import Refusal
from lem.model.landing import merge_approval
from lem.records.landing.merge import Refused

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.model.landing.merge_asked import Asked
    from lem.model.landing.world import Due
    from lem.records.base import Moment
    from lem.records.landing.propose import Standing
    from lem.records.record import Record

# The kind each refusal of Lem's rules is kept under (`main:land.REFUSALS`).
type Kind = Literal["base", "rule", "tip", "target"]
BASE: Kind = "base"
TIP: Kind = "tip"
KINDS: tuple[tuple[str, Kind], ...] = (
    (BASE, BASE),
    ("merger-rule", "rule"),
    (TIP, TIP),
    ("checks-changed", TIP),
    ("target", "target"),
)
# The kind a refusal of the server's merge as not due is kept under, by the step due.
NOT_DUE: Mapping[str, Kind] = MappingProxyType({"start": TIP, "merge-review": BASE})


def word(asked: Asked) -> bool:
    """Whether `asked` is the owner's own word for the tip he saw: never the merge agent's,
    the server's, or his standing merge carried out."""
    return asked.by == "owner" and not asked.standing and asked.via != "server"


def kind_of(code: str) -> Kind | None:
    """The kind of a refusal the merge keeps."""
    return next((kind for name, kind in KINDS if name == code), None)


def not_due(refusal: Refusal, due: Due, *, served: bool = False) -> Refusal | None:
    """The refusal of the server's merge as not due, as a kind the merge keeps: a new round
    is due (the checks changed, the tip moved, GitHub shows it behind), so its tip waits
    (`tip`); the merge agent's read of the base as it is now is due, so it is Lem's refusal
    for a moved base (`base`); None for a wait or a rest, which the board's own rule waits
    for too, and for a new round whose start the board's server takes (`served`, the rule of
    the front's run, `front_round.starts`), which its front duty takes at its next tick."""
    if served and due.step == "start":
        return None
    code = NOT_DUE.get(due.step)
    return None if code is None else Refusal(code, refusal.why, refusal.fix)


def refused_of(
    record: Record, refusal: Refusal, asked: Asked, now: Moment
) -> Refused | None:
    """The refusal kept for the proposed tip: the merge agent's by Lem's rules, the server's
    carrying out of the owner's standing merge, or the owner's own word for the base; None
    for any other, which keeps nothing."""
    proposed = record.landing.proposed if record.landing else None
    kind = kind_of(refusal.code)
    server = asked.by == "merger" or asked.standing
    keeps = server or (kind == BASE and word(asked))
    if proposed is None or kind is None or not keeps:
        return None
    line = f"{refusal.why}; {refusal.fix}"
    return Refused(
        tip=proposed.tip, source="lem", kind=kind, line=line, by=asked.by, at=now
    )


def kept(
    record: Record, refusal: Refusal, asked: Asked, now: Moment
) -> tuple[Refused, Standing | None] | None:
    """What a refusal keeps, to write together: its `Refused`, and for the owner's own word
    refused for the base, with the proof Lem checked, his merge standing, with the reasons and
    criteria he saw and that proof."""
    refused = refused_of(record, refusal, asked, now)
    if refused is None:
        return None
    if refused.kind != BASE or not word(asked) or asked.proof is None:
        return refused, None
    # refused_of already found the proposal in this record.
    proposed = record.landing.proposed if record.landing else None  # pragma: no mutate
    if proposed is None:
        return refused, None
    given = merge_approval.granted(
        proposed,
        (asked.via, asked.proof),
        now,
        review_seen=record.task.owner_review,
    )
    return refused, merge_approval.with_criteria(given, record.task)
