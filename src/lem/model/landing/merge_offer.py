"""What a call of the merge agent offers the owner (`MergeOffer`), read by its labels.

After the verdict line, the `Base:` line of a moved base and the `Gap:` line of a gap, a call
writes `Failure:`, `Risk:`, `Fix:` or `Check:`, and `Recommended: Repair.` with its reason, each
on a line of its own label. Every line of a label below the verdict counts, wherever it stands,
joined in its order, so that a call about several must-fix loses none of them and the lines
`merge_said` and `merge_gap` read by place keep theirs; `Recommended:` takes its first line. A
`Check:` names what only the owner can judge: the offer keeps it beside the fixes, and a Repair
is recommended only with no check. A call with neither a fix nor a check offers nothing, and its
question stays as it was.
"""

import re

from lem.model.landing import merge_said
from lem.records.landing.propose import MergeOffer

LABEL = re.compile(r"(Failure|Risk|Fix|Check|Recommended):\**\s*(.*)", re.IGNORECASE)
REPAIR = re.compile(r"Repair\b[.:;,\s*-]*(.*)", re.IGNORECASE)


def offer_of(reply: str) -> MergeOffer | None:
    """The offer of a reply whose verdict is a call, or None for a merge, or for a call that
    names neither a fix nor a check."""
    if merge_said.verdict_of(reply) != "call":
        return None
    said = labeled(merge_said.lines_of(reply)[1:])
    check = joined(said, "check")
    fix = joined(said, "fix")
    if fix is None and check is None:
        return None
    first = said.get("recommended", [""])[0]
    found = REPAIR.match(first) if fix and check is None else None
    return MergeOffer(
        failure=joined(said, "failure"),
        risk=joined(said, "risk"),
        fix=fix,
        check=check,
        recommended="Repair" if found else None,
        why=clean(found.group(1)) if found else None,
    )


def labeled(lines: list[str]) -> dict[str, list[str]]:
    """The sentences of each label among `lines`, in their order, by the label in small
    letters; a line of a label with no sentence is left out."""
    said: dict[str, list[str]] = {}
    for found in filter(None, map(LABEL.match, lines)):
        sentence = clean(found.group(2))
        if sentence:
            said.setdefault(found.group(1).lower(), []).append(sentence)
    return said


def joined(said: dict[str, list[str]], label: str) -> str | None:
    """The sentences of `label` in `said` on one line, in their order; None with none."""
    return "; ".join(said[label]) if label in said else None


def clean(text: str) -> str | None:
    """`text` past its bold marks and spaces, or None when nothing is left."""
    return text.strip().strip("*").strip() or None
