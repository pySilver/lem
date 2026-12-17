"""What makes the early report complete enough to copy (prompts/review.md, step 8).

The reviewer judges the words. Lem checks that each counted issue has its own words, that
the report names the defects the record gives the repair and the filing step, and that each
place of a repair's list in the range has its verdict (step 5).
"""

import re
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import carry, propose_lines, propose_notes, review_said
from lem.model.landing.early_evidence import (
    Added,
    decision,
    fields_of,
    fields_under,
    judged,
    plain,
)
from lem.model.landing.repair_list import Place, Repair
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.early_taken import Early
    from lem.model.landing.review_must import Must
    from lem.records.landing.review import Finding
    from lem.records.record import Record

MUST = "Must-fix"
SHOULD = "Should"
OTHER = "Outside"
# The labels of the change's own findings, where a place that breaks a repair's rule goes.
OWN = (MUST, SHOULD, "Nit")
FINDINGS = "## Findings"
OUTSIDE = "## Outside this change"
ISSUE = re.compile(r"### (Must-fix|Should|Nit|Outside) ([1-9][0-9]*): (\S.*)")
NONE = re.compile(r"None(?:[.:](?:\s|$)|$)")
REMOVAL = "a test out of reach:"


class Change(Frozen, frozen=True, kw_only=True):
    """What the brief and git give of the change: its range, each block of a repair's list
    in it (`Inputs.repairs`), and each test out of reach that the branch adds."""

    span: str
    repairs: tuple[Repair, ...] = ()
    added: Added = frozenset()


class Entry(Frozen, frozen=True, kw_only=True):
    """One numbered heading with the fields of its own list."""

    title: str
    where: str
    call: str
    check: str = ""

    def removes(self, test: review_said.Reach) -> bool:
        """One cheap should for the same test, criterion and optional check."""
        title = f"{REMOVAL} {test.test} for criterion {test.criterion}"
        return (
            self.call == "cheap"
            and self.title == title
            and self.where in {test.path, f"{test.path}:{test.test}"}
            and self.check == plain(test.check or "")
        )

    def names(
        self, defect: Must | Finding | review_said.Outside | review_said.Reach
    ) -> bool:
        """The same title and place, with or without inline code marks."""
        if isinstance(defect, review_said.Reach):
            return self.removes(defect)
        named = plain(defect.title), plain(defect.where)
        if (self.title, self.where) != named:
            return False
        return (
            not isinstance(defect, review_said.Outside) or self.call == defect.against
        )


def header(line: str, source: Early, span: str) -> bool:
    """The first line names the exact run, tip and range, plain or as inline code."""
    names = (source.run, source.tip, span)
    form = "Early read of run {0}, tip {1}, range {2}"
    marked = tuple(f"`{word}`" for word in names)
    expected = form.format(*names), form.format(*marked)
    return line.removesuffix(".") in expected


def call_of(words: str) -> str:
    """A call under the bar or cheap needs its own reason."""
    if words == "over":
        return words
    called = propose_lines.CALLED.match(words)
    return called.group(1).lower() if called else ""


def entry_of(part: propose_notes.Part, title: str, label: str) -> Entry | None:
    """The title, place and explanation, and the call where one is due."""
    fields = fields_of(part)
    where = fields.get("- Where")
    if not where or not fields.get("- Why") or not title:
        return None
    call = call_of(fields.get("- Bar call", ""))
    if label in {SHOULD, OTHER} and not call:
        return None
    check = fields.get("- Check", "")
    return Entry(title=title, where=where, call=call, check=check)


type Issues = dict[str, list[Entry]]
type Parts = tuple[propose_notes.Part, ...]


def added(issues: Issues, section: str, part: propose_notes.Part) -> bool:
    """An issue goes under its own section, numbered from one within its label."""
    match = ISSUE.fullmatch(part.heading)
    if match is None:
        return section not in {FINDINGS, OUTSIDE}
    label = match.group(1)
    expected = OUTSIDE if label == OTHER else FINDINGS
    entries = issues[label]
    if section != expected:
        return False
    if match.group(2) != str(len(entries) + 1):
        return False
    entry = entry_of(part, plain(match.group(3)), label)
    if entry is None:
        return False
    entries.append(entry)
    return True


def listed(parts: tuple[propose_notes.Part, ...]) -> Issues | None:
    """Keep the numbering of each label apart. Other sections can come between the two."""
    issues: Issues = {MUST: [], SHOULD: [], "Nit": [], OTHER: []}
    section = ""
    for part in parts:
        if not part.heading.startswith("###"):
            section = part.heading
        elif not added(issues, section, part):
            return None
    return issues


def section_of(parts: tuple[propose_notes.Part, ...], heading: str, count: int) -> bool:
    """One section, with a result even when the reviewer found nothing."""
    found = [part for part in parts if part.heading == heading]
    if len(found) != 1:
        return False
    summary = "\n".join(found[0].lines).strip()
    return count > 0 or NONE.match(summary) is not None


def agrees(issues: Issues, said: review_said.Said) -> bool:
    """Match the counts, the must-fix and the entries the filing step will take."""
    over = [one for one in issues[SHOULD] if one.call == "over"]
    removals = [one for one in issues[SHOULD] if one.title.startswith(REMOVAL)]
    counts = len(issues[SHOULD]), len(issues["Nit"])
    if counts != (said.should, said.nit):
        return False
    rejected = {
        (one.name, f"lowered bar in {one.name}")
        for one in said.lowered or ()
        if not one.holds
    }
    fixes = {(one.where, one.title) for one in said.must or ()}
    if not rejected.issubset(fixes):
        return False
    return (
        same(issues[MUST], said.must or ())
        and same(removals, said.out_of_reach)
        and same(over, said.should_items)
        and same(issues[OTHER], review_said.defects(said))
    )


def same(
    entries: list[Entry],
    defects: tuple[Must | review_said.Outside | review_said.Reach, ...],
) -> bool:
    """The same defects in the same order, with the same calls."""
    return len(entries) == len(defects) and all(
        entry.names(defect) for entry, defect in zip(entries, defects, strict=True)
    )


def accounted(
    parts: tuple[propose_notes.Part, ...], record: Record, issues: Issues
) -> bool:
    """Step 5 takes the last answered change review of this landing, by attempt."""
    previous = carry.newest(record.landing or Landing())
    if previous is None or not previous.counts.must_fix:
        return True
    fields = fields_under(parts, f"## Review {previous.attempt}")
    expected = previous.counts.must_fix
    if len(fields) != expected or len(previous.must) != expected:
        return False
    for number, defect in enumerate(previous.must, 1):
        if not settled(fields.get(f"- Must-fix {number}", ""), defect, issues):
            return False
    return True


def settled(words: str, defect: Finding, issues: Issues) -> bool:
    """An open defect counts again. A declined one counts as a should."""
    call = decision(words)
    if call == "resolved":
        return True
    label = {"open": MUST, "declined": SHOULD}.get(call)
    if label is None:
        return False
    return any(entry.names(defect) for entry in issues[label])


def repaired(parts: Parts, repairs: tuple[Repair, ...], issues: Issues) -> bool:
    """Step 5 gives each place of each repair's list its verdict, and the search's result.
    A block out of the form is read by its text, which only a reviewer can do."""
    for number, block in enumerate(repairs, 1):
        if not block.in_form:
            return False
        fields = fields_under(parts, f"## Repair list {number}")
        if len(fields) != len(block.places) + 1:
            return False
        if not fields.get("- Search"):
            return False
        for at, place in enumerate(block.places, 1):
            if not placed(fields.get(f"- Place {at}", ""), place, issues):
                return False
    return True


def placed(words: str, place: Place, issues: Issues) -> bool:
    """A place that keeps the rule holds. One that breaks it is a finding at that place."""
    call = decision(words)
    if call == "holds":
        return True
    if call != "breaks":
        return False
    where = plain(place.where)
    return any(entry.where == where for label in OWN for entry in issues[label])


def matches(
    text: str,
    source: Early,
    change: Change,
    said: review_said.Said,
    record: Record,
) -> bool:
    """Check the report against this run and answer. Each heading ends the list before it."""
    lines = text.splitlines()
    if not lines or not header(lines[0], source, change.span):
        return False
    heads = propose_notes.heads(text)
    if isinstance(heads, Refusal):
        return False
    parts = propose_notes.parts_of(lines, tuple(line for line, _ in heads))
    if not judged(parts, record.task.criteria.criteria, said, change.added):
        return False
    issues = listed(parts)
    if issues is None or not repaired(parts, change.repairs, issues):
        return False
    return (
        section_of(parts, FINDINGS, said.must_fix + said.should + said.nit)
        and section_of(parts, OUTSIDE, len(review_said.defects(said)))
        and agrees(issues, said)
        and accounted(parts, record, issues)
    )
