"""The reviewer's verdicts as `lem proposals verdict --file` gives them, each checked against the
records before any is written (`project.cmd_proposals_verdict` on `main`).

A verdict names one proposal as the list gives it, `retro of DATE #N`, and either refutes it
with a reason or passes it with its area, its harm from 1 to 5 and one line of why; a pass of a
change that came back after the work of a finding the owner kept landed names that earlier
proposal as `again` (`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, task 5). Only the
reviewer's prompt of the same release writes the verdict file, so no older reader meets the key.
Beside the
verdicts, `fixed` names each open finding the judge read again on the code and found fixed, with
its reason (`review_findings.py`). A proposal with a verdict already keeps it. `titles`, which an
earlier release took for the item of each area, is read past: a pass writes no item
(`docs/plans/2026-12-13-repository-review-one-message.md`, decision 1 of the part).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import days, names
from lem.addons.proposals.record import Area
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.record import DayRecord, Proposal

LIST = "lem proposals list gives the proposals with no verdict"
FORM = (
    '{"verdicts": [{"proposal": "retro of DATE #N", "refuted": REASON} or '
    '{"proposal": ..., "passed": AREA, "harm": 1 to 5, "why": LINE, '
    '"again": "night of DATE #N" only for a change that came back}, ...], '
    '"fixed": [{"proposal": "night of DATE #N", "reason": REASON}, ...]}'
)
HARMS = range(1, 6)

type Records = dict[tuple[str, str], tuple[Path, DayRecord]]


class VerdictGiven(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """One verdict: the proposal, and its reason, or its area with its harm and why, and the
    earlier proposal it came back after (`again`)."""

    proposal: str
    refuted: str | msgspec.UnsetType = msgspec.UNSET
    passed: Area | msgspec.UnsetType = msgspec.UNSET
    harm: int | msgspec.UnsetType = msgspec.UNSET
    why: str | msgspec.UnsetType = msgspec.UNSET
    again: str | msgspec.UnsetType = msgspec.UNSET


class FixedGiven(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """One open finding the judge found fixed on the code, with its reason."""

    proposal: str
    reason: str


class VerdictsGiven(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The verdicts, the open findings found fixed, and `titles`, read past."""

    verdicts: tuple[VerdictGiven, ...]
    fixed: tuple[FixedGiven, ...] = ()
    titles: dict[str, str] = msgspec.field(default_factory=dict)


def call_of(verdict: VerdictGiven) -> tuple[str, str]:
    """`refuted` and its reason, or `passed` and its area; refused for both, or neither, or
    an empty reason."""
    given = (("refuted", verdict.refuted), ("passed", verdict.passed))
    calls = [(word, said) for word, said in given if isinstance(said, str)]
    written = all(said.strip() for _, said in calls)
    if len(calls) != 1 or not written:
        raise Refusal(
            "verdict-form",
            f"the verdict on {verdict.proposal!r} does not refute it with a reason or pass "
            "it with an area, one of the two",
            f"give {FORM}",
        )
    return calls[0]


def weighed(verdict: VerdictGiven, word: str) -> tuple[int, str]:
    """The harm and the line of why of a pass, 0 and empty for a refute; refused for a
    pass with no harm from 1 to 5 or no why of one line, and for a refute with either."""
    given_harm, why = verdict.harm, verdict.why
    if word == "refuted":
        if isinstance(given_harm, int) or isinstance(why, str):
            raise Refusal(
                "verdict-harm",
                f"the verdict on {verdict.proposal!r} refutes it and gives a harm or a why, "
                "which only a pass takes",
                f"give {FORM}",
            )
        return 0, ""
    harm = given_harm if isinstance(given_harm, int) else 0
    line = why.strip() if isinstance(why, str) else ""
    if harm not in HARMS or not line or "\n" in line:
        raise Refusal(
            "verdict-harm",
            f"the verdict on {verdict.proposal!r} passes it with no harm from 1 to 5 or no "
            "why of one line",
            f"give {FORM}",
        )
    return harm, line


def again_of(verdict: VerdictGiven, word: str) -> str | None:
    """The name of the earlier proposal a pass came back after, None when it names none;
    refused on a refute, and for a name that is no proposal's. That it names a finding the
    owner kept is checked against the review's findings (`judging.came_back`)."""
    again = verdict.again
    if not isinstance(again, str):
        return None
    named = names.parsed(again)
    if word == "refuted" or named is None:
        raise Refusal(
            "verdict-came-back",
            f"the verdict on {verdict.proposal!r} gives `again` {again!r}, which only a pass "
            "takes, as the name of the earlier proposal the owner kept",
            f"give {FORM}",
        )
    return names.name_of(named.kind, named.day, named.number)


def named_of(verdict: VerdictGiven | FixedGiven, seen: set[names.Named]) -> names.Named:
    """The proposal the verdict names; refused for no such name, or a second verdict."""
    named = names.parsed(verdict.proposal)
    if named is None:
        raise Refusal(
            "verdict-name",
            f"a verdict names {verdict.proposal!r}, which is no proposal's name",
            f"name it as the list does, as retro of DATE #N, night of DATE #N or scan of "
            f"DATE #N; {LIST}",
        )
    if named in seen:
        raise Refusal(
            "verdict-twice",
            f"{verdict.proposal} has two verdicts here",
            "give it one",
        )
    seen.add(named)
    return named


def record_of(state: Path, named: names.Named, records: Records) -> DayRecord:
    """The record of the proposal, read once for every verdict on its day; refused when there
    is none."""
    key = (named.kind, named.day.isoformat())
    if key not in records:
        path = days.path_of(state, named.kind, named.day)
        found = days.read(path, named.kind)
        if found is None:
            raise Refusal(
                "verdict-record",
                f"there is no record of the {named.kind} of {named.day} ({path})",
                LIST,
            )
        records[key] = (path, found)
    return records[key][1]


def proposal_of(named: names.Named, record: DayRecord) -> Proposal:
    """The proposal the name gives in its record; refused for a number past its proposals, or
    a proposal with a verdict already."""
    name = names.name_of(named.kind, named.day, named.number)
    if named.number > len(record.proposals):
        raise Refusal(
            "verdict-number",
            f"{name}: the record of its day has {len(record.proposals)} proposals",
            LIST,
        )
    judged = (entry.number for entry in (*record.refuted, *record.passed))
    if named.number in set(judged):
        raise Refusal(
            "verdict-again", f"{name} has a verdict already, which stays", LIST
        )
    return record.proposals[named.number - 1]
