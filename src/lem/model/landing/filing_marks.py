"""The words of `lem land file` that record a finding whose item left the tip, so that `propose`
takes the removal (`item-gone`, `propose_filed.gone`): `--fixed rN.M=COMMIT`, the commit of the
branch that fixed its defect, and `--seen rN.M --why REASON`, the owner's reason that it is under
the bar.

Each is taken only for a finding that has a place `item` or `same` of this landing whose item is
not held now, by the rule `propose_filed.kept` and `Shelf.holds` share (`Holders.holds`): a `same`
place whose item another open task's branch still adds is held, and a file the own branch adds at
a landed item's path holds nothing. The place becomes `seen`, with its line for the pull request's
"Seen, not filed" (`pr_outside.worded`): "fixed in this change by COMMIT", or the reason after
`under:`. A later round that carries a defect the owner set aside, word for word, gives it his
line too (`carried`), so that `file` writes no item for it. Neither word writes a file or asks
Jev. Whether COMMIT is a commit of the branch after the tip of the review that found the finding,
and changes a path outside the backlog folder, is git's to tell (`app/landing/filing_fixed.py`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing.elsewhere import filed_key
from lem.model.landing.filing_flags import NUMBER
from lem.model.landing.filing_place import defect_of
from lem.model.landing.propose_runs import SHORT
from lem.records.base import Frozen
from lem.records.landing.review import Filed

if TYPE_CHECKING:
    from lem.model.landing.filing_flags import Flags
    from lem.model.landing.holders import Holders
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Finding, Reviewed

HELD = frozenset(("item", "same"))
SEEN = "seen"
FIX_FIXED = (
    "name the finding and the commit that fixed it: --fixed rN.M=COMMIT, a finding whose item "
    "lem land file filed and the branch removed"
)
FIX_SEEN = (
    "name the finding and the owner's reason: --seen rN.M --why REASON, one --why for each "
    "--seen, in their order"
)


type Found = tuple[Mark, Reviewed, Finding]


class Mark(Frozen, frozen=True, kw_only=True):
    """One finding the words record: its number, and the commit that fixed it (`--fixed`) or
    the owner's reason (`--seen`)."""

    finding: str
    commit: str | None = None
    why: str | None = None

    @property
    def word(self) -> str:
        """The word that names it."""
        return "--seen" if self.commit is None else "--fixed"


def fixed_of(flag: str) -> Refusal | Mark:
    """The finding and the commit of one `--fixed`, or why its form is wrong."""
    number, _, commit = (part.strip() for part in flag.partition("="))
    if NUMBER.fullmatch(number) and commit:
        return Mark(finding=number, commit=commit)
    return Refusal(
        "fixed",
        f"--fixed {flag!r} is no finding and commit: it is `--fixed rN.M=COMMIT`, the number "
        "of a finding (`r2.1`) and the commit of the branch that fixed its defect",
        FIX_FIXED,
    )


def seen_of(number: str, why: str) -> Refusal | Mark:
    """The finding and the reason of one `--seen`, or why it is wrong."""
    said = why.strip()
    if NUMBER.fullmatch(number.strip()) and said:
        return Mark(finding=number.strip(), why=said)
    return Refusal(
        SEEN,
        f"--seen {number!r} --why {why!r} is no finding with a reason: it is `--seen rN.M --why "
        "REASON`, the number of a finding (`r1.4`) and the owner's reason, which is not empty",
        FIX_SEEN,
    )


def marks_of(flags: Flags) -> Refusal | tuple[Mark, ...]:
    """Each finding `--fixed` and `--seen` name, or why their words are wrong: a word of
    another form, a `--seen` with no `--why` of its own, or a finding named twice."""
    if len(flags.seen) != len(flags.why):
        return Refusal(
            SEEN,
            f"{len(flags.seen)} --seen and {len(flags.why)} --why: each --seen takes one --why",
            FIX_SEEN,
        )
    read = (
        *map(fixed_of, flags.fixed),
        *(
            seen_of(number, why)
            for number, why in zip(flags.seen, flags.why, strict=True)
        ),
    )
    wrong = next((one for one in read if isinstance(one, Refusal)), None)
    if wrong is not None:
        return wrong
    marks = tuple(one for one in read if isinstance(one, Mark))
    return twice_refused(marks) or marks


def twice_refused(marks: tuple[Mark, ...]) -> Refusal | None:
    """Why one finding is named twice by `--fixed` and `--seen`."""
    numbers = [mark.finding for mark in marks]
    twice = sorted({number for number in numbers if numbers.count(number) > 1})
    if not twice:
        return None
    listed = ", ".join(twice)
    return Refusal(
        "fixed",
        f"{listed} is named twice by --fixed and --seen",
        "a finding's defect is fixed in this change (--fixed) or set aside by the owner "
        "(--seen), once",
    )


def gone_place(landing: Landing, number: str, holders: Holders) -> Filed | None:
    """The place `item` or `same` of the finding whose item is not held now, or None."""
    place = next((one for one in landing.filed if one.finding == number), None)
    if place is None or place.disposition not in HELD or not place.path:
        return None
    return None if holders.holds(filed_key(place)) else place


def found_by(landing: Landing, number: str) -> tuple[Reviewed, Finding] | None:
    """The newest answered review that holds the finding, with the finding."""
    found = (
        (review, finding)
        for review in reversed(landing.reviews)
        if review.answered
        for finding in review.findings
        if finding.id == number
    )
    return next(found, None)


def found_of(landing: Landing, mark: Mark, holders: Holders) -> Refusal | Found:
    """The finding with the newest review that found it, or why it has no place whose item
    left: none `item` or `same` of this landing, one whose item is held now, or none a review
    of this landing found."""
    found = found_by(landing, mark.finding)
    if gone_place(landing, mark.finding, holders) and found is not None:
        return (mark, *found)
    return Refusal(
        mark.word.removeprefix("--"),
        f"{mark.finding} has no item of this landing that left the tip: {mark.word} records a "
        "finding filed as an item, or held by an open item, whose item no branch holds now",
        "name a finding that lem land file filed and whose item the branch removed; an item "
        "that is still there stays the finding's place",
    )


def every_found(
    landing: Landing, marks: tuple[Mark, ...], holders: Holders
) -> Refusal | tuple[Found, ...]:
    """Each finding the words name with the review that found it, or the refusal of the
    first that has no place whose item left."""
    found = tuple(found_of(landing, mark, holders) for mark in marks)
    wrong = next((one for one in found if isinstance(one, Refusal)), None)
    return wrong or tuple(one for one in found if not isinstance(one, Refusal))


def set_aside(landing: Landing, place: Filed) -> Finding | None:
    """The finding of a place that `--seen` recorded, the owner's reason that its defect is
    under the bar: seen, with a line, no commit and no word of Jev's, of a finding that is not
    cheap, since those words alone make such a place; else None."""
    if place.disposition != SEEN or not place.line:
        return None
    if place.commit is not None or place.jev is not None:
        return None
    found = found_by(landing, place.finding)
    if found is None:
        return None
    _, finding = found
    return None if finding.against == "cheap" else finding


def carried(landing: Landing, finding: Finding) -> Filed | None:
    """The place of a finding of a later round whose defect, word for word (its place, its
    title and its run), the owner set aside with `--seen` under another number: seen, with
    his line, so that no item is written for it. A defect recorded with `--fixed` that a later
    round still sees is not fixed, and gets its place as any other."""
    for place in landing.filed:
        old = set_aside(landing, place)
        if old is not None and old.id != finding.id and alike(old, finding):
            return Filed(finding=finding.id, disposition=SEEN, line=place.line)
    return None


def alike(one: Finding, other: Finding) -> bool:
    """Whether two findings name one defect word for word: its place, its title and its
    run."""
    return defect_of(one) == defect_of(other)


def fixed_line(finding: Finding, commit: str) -> str:
    """The line of a finding whose defect the commit fixed, for "Seen, not filed"."""
    short = commit[:SHORT]
    return f"`{finding.where}`: {finding.title}; fixed in this change by {short}"


def under_line(finding: Finding, why: str) -> str:
    """The line of a finding the owner set aside under the bar, with his reason."""
    return f"`{finding.where}`: {finding.title}; under: {why}"


def marked(finding: Finding, mark: Mark, commit: str | None = None) -> Filed:
    """The finding's place once recorded: seen, with its line, and the full sha of the commit
    that fixed it for `--fixed`."""
    if commit is None:
        line = under_line(finding, mark.why or "")
        return Filed(finding=finding.id, disposition=SEEN, line=line)
    line = fixed_line(finding, commit)
    return Filed(finding=finding.id, disposition=SEEN, commit=commit, line=line)
