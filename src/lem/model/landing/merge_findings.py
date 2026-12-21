"""Convert a fresh reader's observations to the result older releases understand.

Each criterion needs a result and a location. One defect within scope can go back to
the builder. An owner question, missing proof, or a second defect keeps the owner in
the loop. Only the merge rule can authorize a merge, even with complete evidence.
When lines follow the criteria, each issue that is not verified, a row or a labeled
line below them, stays on the verdict line as written. A fix with no check while an
issue waits for the owner or for a proof gets a check of those issues, so that a bare
Repair asks the owner what to repair and sends no fix.
"""

import re
from typing import TYPE_CHECKING

from lem.model.landing import merge_offer, merge_said

if TYPE_CHECKING:
    from lem.records.record import Record

PREFIX = "merge-brief-evidence-"
ROW = re.compile(r"(Verified|Defect|Owner|Unknown): ([1-9]\d*)\. (\S+:[1-9]\d* .+)")
EXTRA = re.compile(
    r"(?:Owner|Unknown|Defect|Failure|Risk|Fix|Check|Recommended):", re.IGNORECASE
)
# An issue line of the details: its label, then its words past any bold marks.
ISSUE = re.compile(r"(Owner|Unknown|Defect):\**\s*(.*)", re.IGNORECASE)
# The labels of an issue that waits for the owner's decision or for a proof.
WAITS = frozenset(("owner", "unknown"))
OPEN = "Verdict: call. The review has an open question."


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
        return asked(issues, rest, moved=moved)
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


def asked(issues: list[re.Match[str]], rest: list[str], *, moved: bool) -> str:
    """A call with lines under the criteria: each issue stays on the verdict line, and a fix
    with no check while an issue waits for the owner or for a proof gets a check of those."""
    details = rest[int(moved) :]
    found = [row[0] for row in issues]
    found.extend(filter(named, details))
    waiting = [line for line in found if waits(line)]
    said = " ".join([OPEN, *found])
    return "\n".join([said, *rest, *check_of(waiting, details)])


def named(line: str) -> bool:
    """Whether `line` names an issue: an issue label with words after it."""
    found = ISSUE.match(line)
    return bool(found and merge_offer.clean(found[2]))


def waits(line: str) -> bool:
    """Whether the issue of `line` waits for the owner's decision or for a proof."""
    found = ISSUE.match(line)
    return bool(found and found[1].lower() in WAITS)


def check_of(waiting: list[str], details: list[str]) -> list[str]:
    """The added check of the `waiting` issues, when `details` hold a fix and no check, as
    `merge_offer.labeled` reads them; none otherwise."""
    said = merge_offer.labeled(details)
    if "fix" not in said or "check" in said or not waiting:
        return []
    listed = " ".join(waiting)
    return [f"Check: {listed}"]
