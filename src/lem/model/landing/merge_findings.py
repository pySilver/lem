"""Convert a fresh reader's observations to the result older releases understand.

Each criterion needs a result and a location. One defect within scope can go back to
the builder. An owner question, missing proof, or a second defect keeps the owner in
the loop. Only the merge rule can authorize a merge, even with complete evidence.
"""

import re
from typing import TYPE_CHECKING

from lem.model.landing import merge_said

if TYPE_CHECKING:
    from lem.records.record import Record

PREFIX = "merge-brief-evidence-"
ROW = re.compile(r"(Verified|Defect|Owner|Unknown): ([1-9]\d*)\. (\S+:[1-9]\d* .+)")
EXTRA = re.compile(
    r"(?:Owner|Unknown|Defect|Failure|Risk|Fix|Check|Recommended):", re.IGNORECASE
)


def report(record: Record, reply: str, *, moved: bool) -> str:
    """Check coverage before deriving a result. An invalid reply takes the missing-read path."""
    lines = merge_said.lines_of(reply)
    numbers = [str(case.number) for case in record.task.criteria.criteria]
    if not numbers or len(lines) < len(numbers):
        return ""
    rows = [ROW.fullmatch(line) for line in lines[: len(numbers)]]
    if [row[2] for row in rows if row] != numbers:
        return ""
    rest = lines[len(numbers) :]
    if moved and (not rest or not merge_said.BASE_CALL.match(rest[0])):
        return ""
    issues = [row for row in rows if row and row[1] != "Verified"]
    return decision(issues, rest, moved=moved)


def decision(issues: list[re.Match[str]], rest: list[str], *, moved: bool) -> str:
    """Only one isolated defect can earn a repair."""
    offset = int(moved)
    base, details = rest[:offset], rest[offset:]
    if any(EXTRA.match(line) for line in details):
        reason = "Verdict: call. The review has an open question."
        return "\n".join([reason, *rest])
    if details:
        return ""
    if not issues:
        return "\n".join(["Verdict: merge. Each criterion has evidence.", *base])
    if len(issues) == 1 and issues[0][1] == "Defect":
        gap = issues[0]
        return "\n".join(
            ["Verdict: call.", *base, f"Gap: criterion {gap[2]}. {gap[3]}"]
        )
    reason = " ".join(row[0] for row in issues)
    return "\n".join([f"Verdict: call. {reason}", *base])
