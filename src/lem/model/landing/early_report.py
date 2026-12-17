"""What makes the early report complete enough to copy (prompts/review.md, step 8).

The reviewer judges the words. Lem checks that each counted issue has its own words and
that the report names the defects the record gives the repair and the filing step.
"""

import re
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import propose_lines, propose_notes, review_said
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.model.landing.early_taken import Early
    from lem.model.landing.review_must import Must
    from lem.records.criterion import Criterion

SHOULD = "Should"
OTHER = "Outside"
FINDINGS = "## Findings"
OUTSIDE = "## Outside this change"
ISSUE = re.compile(r"### (Must-fix|Should|Nit|Outside) ([1-9][0-9]*): (\S.*)")
NONE = re.compile(r"None(?:[.:](?:\s|$)|$)")
REMOVAL = "a test out of reach:"
CAUGHT = re.compile(r"caught by (.+) in `[^`]+`, run with `([^`]+)`\.?")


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

    def names(self, defect: Must | review_said.Outside | review_said.Reach) -> bool:
        """The same title and place, with or without inline code marks."""
        if isinstance(defect, review_said.Reach):
            return self.removes(defect)
        named = plain(defect.title), plain(defect.where)
        if (self.title, self.where) != named:
            return False
        return (
            not isinstance(defect, review_said.Outside) or self.call == defect.against
        )


def plain(text: str) -> str:
    """Compare the words without their inline code marks."""
    return text.replace("`", "").strip()


def header(line: str, source: Early, span: str) -> bool:
    """The first line names the exact run, tip and range, plain or as inline code."""
    names = (source.run, source.tip, span)
    form = "Early read of run {0}, tip {1}, range {2}"
    marked = tuple(f"`{word}`" for word in names)
    expected = form.format(*names), form.format(*marked)
    return line.removesuffix(".") in expected


def bullets(part: propose_notes.Part) -> Iterator[str]:
    """The top-level bullets with their continuations. A sample in a code block supplies
    no field."""
    from markdown_it import MarkdownIt

    for token in MarkdownIt("commonmark").parse("\n".join(part.lines)):
        if token.type == "list_item_open" and token.level == 1 and token.map:
            start, end = token.map
            lines = part.lines[start:end]
            yield " ".join(line.strip() for line in lines)


def fields_of(part: propose_notes.Part) -> dict[str, str]:
    """Each field once, with its own words."""
    fields: dict[str, str] = {}
    for text in bullets(part):
        key, colon, words = text.partition(":")
        if not colon or key in fields:
            return {}
        fields[key] = plain(words)
    return fields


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
    issues: Issues = {"Must-fix": [], SHOULD: [], "Nit": [], OTHER: []}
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
        same(issues["Must-fix"], said.must or ())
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


def disputed(said: review_said.Said, number: int, name: str) -> bool:
    """Step 7 names the criterion and the test in the same must-fix."""
    criterion = re.compile(rf"\bcriterion {number}\b", re.IGNORECASE)
    test = re.compile(rf"(?<!\w){re.escape(plain(name))}(?!\w)")
    for defect in said.must or ():
        words = plain(f"{defect.title} {defect.where} {defect.what}")
        if criterion.search(words) and test.search(words):
            return True
    return False


def replayed(
    parts: tuple[propose_notes.Part, ...], criterion: Criterion, said: review_said.Said
) -> bool:
    """A caught-by line has no proof entry. Its replay belongs to this criterion alone."""
    reason = criterion.no_test or ""
    if not reason.startswith("caught by "):
        return True
    caught = CAUGHT.fullmatch(reason)
    found = [
        part
        for part in parts
        if part.heading == f"## Replay of criterion {criterion.number}"
    ]
    if caught is None or len(found) != 1:
        return False
    fields = fields_of(found[0])
    output = fields.get("- Tip") and fields.get("- Break")
    if not output or fields.get("- Command") != caught.group(2):
        return False
    if fields.get("- Verdict") == "no":
        return disputed(said, criterion.number, caught.group(1))
    return fields.get("- Verdict") == "yes"


def matches(
    text: str,
    source: Early,
    span: str,
    said: review_said.Said,
    criteria: tuple[Criterion, ...],
) -> bool:
    """Check the report against this run and answer. Each heading ends the list before it."""
    lines = text.splitlines()
    if not lines or not header(lines[0], source, span):
        return False
    heads = propose_notes.heads(text)
    if isinstance(heads, Refusal):
        return False
    parts = propose_notes.parts_of(lines, tuple(line for line, _ in heads))
    if not all(replayed(parts, criterion, said) for criterion in criteria):
        return False
    issues = listed(parts)
    return (
        issues is not None
        and section_of(parts, FINDINGS, said.must_fix + said.should + said.nit)
        and section_of(parts, OUTSIDE, len(review_said.defects(said)))
        and agrees(issues, said)
    )
