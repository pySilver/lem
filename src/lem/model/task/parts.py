"""The parts of a feature, from the headings of its criteria (`lem task split`;
`docs/plans/2026-11-27-a-feature-in-parts.md`, "The order of the parts";
`docs/plans/2026-12-12-split-names-what-each-part-needs.md`).

Each heading but `### The whole feature` is one part, `SLUG: WORDS`, then a mark or none: the
part's slug, then its ask, the words of the owner's page without the mark. The mark says what the
part waits for. `(after SLUG)`, with one slug or more separated by commas, waits for those parts
only, each of which must have its heading above (so no two parts wait for each other, and the
order of the headings stays the order in which waiting parts get their turn); a name that is
the part itself, a part below it or no part of the split is refused before any branch or record.
`(independent)` waits for nothing. A heading with no mark waits for the heading directly above
it, marked or not, and the first waits for none: the meaning of the criteria the owner approved
before the marks. A split has one part at the least. The group of the whole feature is there
only when a criterion needs the parts joined: its criteria are the feature's own, which its end
proves; a feature whose every criterion belongs to a part has none
(`docs/plans/2026-12-09-lem-proposes-the-split.md`).
"""

import re

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.records.base import Frozen
from lem.records.criterion import Criterion
from lem.store.places import SLUG

CODE = "split"
HEADING = re.compile(
    rf"^(?P<slug>{SLUG.pattern}):\s+(?P<ask>\S.*?)"
    r"(?:\s+(?P<independent>(?i:\(independent\)))|\s+\((?i:after)\s+(?P<after>[^()]*)\))?$"
)
FORM = (
    "each part's heading is ### SLUG: WHAT IT DOES, then (after SLUG) for a part that waits "
    "for the parts it names, each with its heading above, separated by commas, or "
    "(independent) for a part that waits for none; a heading with neither waits for the "
    "heading above it. ### The whole feature, when there is one, holds what only the whole "
    "feature meets"
)


class Part(Frozen, frozen=True, kw_only=True):
    """One part: its slug and ask from its heading, the heading as the criteria keep it,
    whether it is marked independent, whether its mark names the parts it waits for
    (`marked`), the parts it waits for (none for the first and for one marked independent),
    and its criteria as the feature's criteria hold them."""

    slug: str
    ask: str
    heading: str
    independent: bool = False
    marked: bool = False
    after: tuple[str, ...] = ()
    criteria: tuple[Criterion, ...] = ()


def headed(heading: str, feature: str) -> Part:
    """The part a heading names, with no criteria yet, and the names of its `(after ...)`
    mark as its `after`, not checked yet; a heading of another form, and a part that takes
    the feature's own slug, are refused."""
    found = HEADING.match(heading)
    if found is None:
        raise Refusal(CODE, f"the heading {heading!r} names no part", FORM)
    slug = found["slug"]
    if slug == feature:
        raise Refusal(
            CODE,
            f"the heading {heading!r} names the feature {feature} itself",
            "a part takes a slug of its own",
        )
    named = found["after"]
    return Part(
        slug=slug,
        ask=found["ask"],
        heading=heading,
        independent=found["independent"] is not None,
        marked=named is not None,
        after=names_of(named),
    )


def names_of(named: str | None) -> tuple[str, ...]:
    """The names of an `(after ...)` mark, separated by commas, each once in its order."""
    if named is None:
        return ()
    names = (name.strip() for name in named.split(","))
    return tuple(dict.fromkeys(names))


def grouped(criteria: tuple[Criterion, ...]) -> dict[str, list[Criterion]]:
    """The criteria of each part, by its heading, in the order of the headings."""
    groups: dict[str, list[Criterion]] = {}
    for criterion in criteria:
        if criterion.part is not None:
            groups.setdefault(criterion.part, []).append(criterion)
    return groups


def unplaced(part: Part, name: str, slugs: list[str]) -> Refusal:
    """The refusal of a name in a part's mark that is no part above its heading: the part
    itself, a part below it, or no part of the split."""
    if name == part.slug:
        what = "the part itself"
    elif name in slugs:
        what = "a part whose heading comes below it"
    else:
        what = "no part of this split"
    return Refusal(
        CODE,
        f"the heading {part.heading!r} names {name!r} in its (after ...) mark, and "
        f"{name!r} is {what}",
        "a part's (after ...) names only parts whose headings come above its own: name "
        "those, or end the heading in (independent); a changed heading takes the owner's "
        "yes to the criteria again",
    )


def waits(part: Part, slugs: list[str]) -> Part:
    """The part with the parts it waits for, among the slugs of the split `slugs`: those its
    mark names, none when it is independent or first with no mark, else the one before it;
    refused when its mark names no part above it."""
    above = slugs[: slugs.index(part.slug)]
    if part.marked:
        wrong = next((name for name in part.after if name not in above), None)
        if wrong is not None:
            raise unplaced(part, wrong, slugs)
        return part
    if part.independent or not above:
        return part
    return replace(part, after=(above[-1],))


def ordered(parts: list[Part]) -> tuple[Part, ...]:
    """The parts, each waiting for the parts its heading says (`waits`)."""
    slugs = [part.slug for part in parts]
    return tuple(waits(part, slugs) for part in parts)


def twice(parts: list[Part]) -> None:
    """Refuse two headings of one slug."""
    seen: set[str] = set()
    for part in parts:
        if part.slug in seen:
            raise Refusal(
                CODE,
                f"two headings name the part {part.slug}",
                "a part takes one heading",
            )
        seen.add(part.slug)


def parts_of(feature: str, criteria: tuple[Criterion, ...]) -> tuple[Part, ...]:
    """The parts of the feature's criteria, in the order of their headings; criteria with no
    part's heading, two parts of one slug, and a mark that names no part above its heading,
    are refused."""
    groups = grouped(criteria)
    if not groups:
        raise Refusal(CODE, f"the criteria of {feature} have no part's heading", FORM)
    parts = [
        replace(headed(heading, feature), criteria=tuple(found))
        for heading, found in groups.items()
    ]
    twice(parts)
    return ordered(parts)
