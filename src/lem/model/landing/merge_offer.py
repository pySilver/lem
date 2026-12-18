"""What a call of the merge agent offers the owner (`MergeOffer`), read by its labels.

After the verdict line, the `Base:` line of a moved base and the `Gap:` line of a gap, a call
writes `Failure:`, `Risk:`, `Fix:` or `Check:`, and `Recommended: Repair.` with its reason, each
on a line of its own label. The first line of each label below the verdict counts, wherever it
stands, so that the lines `merge_said` and `merge_gap` read by place keep theirs. A `Check:`
names what only the owner can judge, so it takes the place of a fix the same reply gives, and a
Repair is recommended only beside a fix. A call with neither a fix nor a check offers nothing,
and its question stays as it was.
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
    check = said.get("check")
    fix = None if check else said.get("fix")
    if fix is None and check is None:
        return None
    found = REPAIR.match(said.get("recommended") or "") if fix else None
    return MergeOffer(
        failure=said.get("failure"),
        risk=said.get("risk"),
        fix=fix,
        check=check,
        recommended="Repair" if found else None,
        why=clean(found.group(1)) if found else None,
    )


def labeled(lines: list[str]) -> dict[str, str]:
    """The sentence of the first line of each label among `lines`, by the label in small
    letters; a label with no sentence is left out."""
    said: dict[str, str] = {}
    for found in filter(None, map(LABEL.match, lines)):
        label = found.group(1).lower()
        sentence = clean(found.group(2))
        if sentence:
            said.setdefault(label, sentence)
    return said


def clean(text: str) -> str | None:
    """`text` past its bold marks and spaces, or None when nothing is left."""
    return text.strip().strip("*").strip() or None
