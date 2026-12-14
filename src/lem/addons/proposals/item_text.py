"""The text of a reviewer's item, in the backlog's item format (`agents/lem-builder.md`, rule 6;
`project.item_text` and `refuted_item_text` on `main`).

Its head (python-frontmatter writes it) holds `worth`, `where`, `added` and `proposals`, the
names of the proposals in it, by which a drop finds their records. A verdict writes no item for a
pass: `passed_text` is the item of one area's passes, `worth: later`, as a release before this one
wrote it at the verdict, and only a test writes it now. `kept_text` is the item of one finding
the owner kept in a review, `worth: later`, which his Keep writes at the path its pass names
(`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, task 2). A refuted proposal is an item of
its own, `worth: no`, whose last line is `Decided against: REASON`, so that a later agent who
meets the same change finds it decided.
"""

from typing import TYPE_CHECKING

import frontmatter

from lem.addons.proposals import names

if TYPE_CHECKING:
    import datetime as dt

    from lem.addons.proposals.record import Proposal

type Entry = tuple[str, Proposal]
type Head = tuple[str, str, dt.date]
# The judge's harm and line of why of a finding.
type Judged = tuple[int, str]
# The day of the review the owner kept a finding in, and his note on the pick.
type KeptIn = tuple[dt.date, str | None]


def origin(name: str, proposal: Proposal) -> list[str]:
    """Where the proposal came from, its source and place, and its body."""
    named = names.parsed(name)
    run = f"the {named.kind} of {named.day}" if named else "its run"
    place = f"Its source: {proposal.source}. Where: `{proposal.where}`."
    said = f"From {run}, proposal {proposal.number}. {place}"
    return [said, "", proposal.body]


def section(name: str, proposal: Proposal) -> list[str]:
    """One proposal of a passed area's item: its move as a heading, where it came from, its
    body."""
    heading = f"## {proposal.move}"
    return ["", heading, "", *origin(name, proposal)]


def joined(listed: list[str]) -> str:
    """`a`, `a and b`, `a, b and c`."""
    *earlier, last = listed
    if not earlier:
        return last
    first = ", ".join(earlier)
    return f"{first} and {last}"


def passed_line(area: str, today: dt.date, named: list[str]) -> str:
    """The first line of a passed area's item: how many proposals, about what, which."""
    count = "1 proposal" if len(named) == 1 else f"{len(named)} proposals"
    return f"The reviewer passed {count} about {area} on {today}: {joined(named)}."


def passed_text(title: str, area: str, today: dt.date, entries: list[Entry]) -> str:
    """The item of the proposals of `area` that passed on `today`, under `title`."""
    named = [name for name, _ in entries]
    lines = [f"# {title}", "", passed_line(area, today, named)]
    for name, proposal in entries:
        lines.extend(section(name, proposal))
    _, first = entries[0]
    return dumped(lines, ("later", first.where, today), named)


def title_of(proposal: Proposal) -> str:
    """The title of the item of one proposal: its move on one line."""
    return " ".join(proposal.move.split())


def kept_text(entry: Entry, judged: Judged, kept_in: KeptIn, today: dt.date) -> str:
    """The item of the finding `entry` that the owner kept in the review of a day, with the
    judge's harm and why, and his note as a line of its own when he wrote one."""
    name, proposal = entry
    review, note = kept_in
    lines = [
        f"# {title_of(proposal)}",
        "",
        f"The owner kept {name} in the review of {review}.",
    ]
    lines.extend(("", judged_line(judged), ""))
    lines.extend(origin(name, proposal))
    if note:
        lines.extend(("", f"The owner's note: {note}"))
    return dumped(lines, ("later", proposal.where, today), [name])


def judged_line(judged: Judged) -> str:
    """The judge's harm of a finding and its line of why."""
    harm, why = judged
    return f"The reviewer's harm: {harm} of 5. Why: {why}"


def refuted_text(name: str, proposal: Proposal, reason: str, today: dt.date) -> str:
    """The item of the refuted proposal `name`, with the reviewer's reason as its last line."""
    title = title_of(proposal)
    told = " ".join(reason.split())
    lines = [f"# {title}", "", f"The reviewer refuted {name} on {today}.", ""]
    lines.extend((*origin(name, proposal), "", f"Decided against: {told}"))
    return dumped(lines, ("no", proposal.where, today), [name])


def dumped(lines: list[str], head: Head, named: list[str]) -> str:
    """The item: its head (worth, where, added) with the names of its proposals, then its
    lines."""
    worth, where, added = head
    body = "\n".join(lines)
    post = frontmatter.Post(
        body, worth=worth, where=where, added=added, proposals=named
    )
    return f"{frontmatter.dumps(post, sort_keys=False)}\n"
