"""The line of the pull request's text on its merge page after a clean rebase
(`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, task 3, criteria 2 and 4) or
after a builder's repair of a conflict
(`docs/plans/2026-12-12-repair-page-keeps-what-did-not-change.md`, task 3, criterion 5), at the
end of its head, near the top.

The page record of the proposed tip (`Facts.merge_page`, `records/landing/explainer.Page`) says
which of three lines the text gets, or none:

- a copy of the page of the tip proposed before, which stood through a clean rebase
  (`copied_from`): the page was made for the tip a builder first made it for (`Page.first`) and
  still holds for the tip now, because moving the change onto the new base had no conflict and
  left every file the same as replaying the tip proposed before gives;
- a page a builder started from the page of the tip proposed before, after its repair of a
  conflict (`kept_from`): the page carries over from that tip, the conflict with the base in the
  conflict files (`conflict`) was repaired in between, and the parts it made again (`remade`,
  `remade_criteria`), in the words of `REMADE`; the part on the repair is added, not made again,
  so the line leaves it out;
- a page a builder made after a clean rebase, whose record keeps why the page proposed before did
  not stand (`fresh`, with `fresh_part` for the part of the lines that differs): the page is new,
  and why, in the words of `CAUSES` and `PARTS`.

A page with none of those keys (a builder's whole page after no proposal, after a rebase that
changed the change, or after a repair Lem could not tell, and each page of Lem 0.4.31) gets no
line. A cause or a part that this release does not know is named by its key, so a newer
release's record still gives a line.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import explainer_given
from lem.app.landing.pr_inputs import Block, block
from lem.model.landing import page_kept
from lem.model.landing.propose_runs import SHORT

if TYPE_CHECKING:
    from lem.records.landing.explainer import Page

STANDS = (
    "**The explainer page stands.** It was made for `{made}` and still holds for `{tip}`: "
    "moving the change onto the new base had no conflict and left every file the same as "
    "replaying {source} onto it gives."
)
SAME = "`{0}`"
BEFORE = "`{0}`, the commit proposed before,"
FRESH = (
    "**The explainer page is new.** Moving the change onto the new base had no conflict and "
    "left every file the same, but the page of the commit proposed before did not hold for "
    "`{tip}`, because {why}."
)
CAUSES = MappingProxyType(
    {
        "files": "the change's diff from its base is not the diff that page was made from",
        "review": "a review of the change ran after that page was made",
        "no-lines": "Lem kept no copy of what that page tells",
        "lines": "something that page tells would now read differently",
        "notes": "the notes of the pull request changed",
        "look": (
            "the owner looked at an earlier page, and a page after his look opens with what "
            "changed since it"
        ),
    }
)
PARTS = MappingProxyType(
    {
        explainer_given.VERDICT: "the verdict changed",
        explainer_given.CHECKS: "the checks line changed",
        explainer_given.CRITERIA: "a criterion's proof changed",
        explainer_given.DECISIONS: "a decision taken for the owner changed",
        explainer_given.HIS: "a decision the owner took changed",
        explainer_given.OPEN: "a reason it is not green changed",
    }
)
KEPT = (
    "The page carries over from `{kept}`: a conflict with the base {where}was repaired in "
    "between, and {parts} {were} made again."
)
WHERE = "in {0} "
# Each part a builder makes again after a repair, by its key (`records/landing/explainer.Page.
# remade`), in the order the line names them; the criteria come after the checks (`HEAD`).
REMADE = MappingProxyType(
    {
        page_kept.SINCE_PART: "what changed since the owner's last look",
        "verdict": "the verdict",
        "checks": "the checks line",
        page_kept.DECISIONS_PART: "the decisions",
        page_kept.OPEN_PART: "what is still open",
        "today": "Today and After",
        "files": "the files",
    }
)
HEAD = frozenset((page_kept.SINCE_PART, "verdict", "checks"))
REST = frozenset(REMADE) - HEAD
# The part on the repair is new on the page, not made again.
ADDED = "repair"
KNOWN = frozenset((*REMADE, ADDED))
# The words of a part that is a plural noun on its own, so that one such part "were made again".
PLURAL = frozenset(("the decisions", "Today and After", "the files"))
PROOF = "the proof of criterion {0}"
PROOFS = "the proofs of criteria {0}"
MANY_PROOFS = "the proofs of criteria"
NO_PART = "no part"


def why_of(page: Page) -> str:
    """Why the page proposed before did not stand, by the cause and the part the page record
    `page` keeps, in the owner's words."""
    cause = page.fresh or ""
    if cause == "lines" and page.fresh_part:
        return PARTS.get(
            page.fresh_part, f"the part {page.fresh_part!r} of what it tells changed"
        )
    return CAUSES.get(cause, f"of the cause {cause!r}")


def listed(words: tuple[str, ...]) -> str:
    """`words`, at least one, as the owner reads a list: `a`, `a and b`, `a, b and c`."""
    head = ", ".join(words[:-1])
    last = words[-1]
    return f"{head} and {last}" if head else last


def remade_of(page: Page) -> tuple[str, ...]:
    """The parts the builder made again by the page record `page`, in the owner's words: the head
    parts, the proofs of the criteria, then the rest; a key this release does not know by its key,
    after them."""
    keys = page.remade or ()
    head = words_of(HEAD.intersection(keys))
    rest = words_of(REST.intersection(keys))
    return (*head, *proofs_of(page), *rest, *unknown_of(keys))


def words_of(wanted: frozenset[str]) -> tuple[str, ...]:
    """The parts of the keys `wanted`, in the owner's words and in the line's order."""
    ordered = (key for key in REMADE if key in wanted)
    return tuple(REMADE[key] for key in ordered)


def unknown_of(keys: tuple[str, ...]) -> tuple[str, ...]:
    """The parts of `keys` that this release does not know, each by its key, in their order."""
    return tuple(f"the part {key!r}" for key in keys if key not in KNOWN)


def proofs_of(page: Page) -> tuple[str, ...]:
    """The proofs of the criteria the builder made again by the page record `page`, or none."""
    numbers = tuple(str(number) for number in page.remade_criteria or ())
    if not numbers:
        return ()
    form = PROOF if len(numbers) == 1 else PROOFS
    return (form.format(listed(numbers)),)


def kept_line(page: Page, kept: str) -> str:
    """The line on the page record `page` of a page that carries over from the tip `kept` after a
    builder's repair of a conflict."""
    named = tuple(f"`{path}`" for path in page.conflict or ())
    parts = remade_of(page)
    return KEPT.format(
        kept=kept[:SHORT],
        where=WHERE.format(listed(named)) if named else "",
        parts=listed(parts) if parts else NO_PART,
        were=verb_of(parts),
    )


def verb_of(parts: tuple[str, ...]) -> str:
    """`were` for more than one part or for one that is a plural noun, else `was`."""
    if len(parts) > 1:
        return "were"
    plural = any(map(is_plural, parts))
    return "were" if plural else "was"


def is_plural(part: str) -> bool:
    """Whether the words `part` of a part are a plural noun."""
    return part in PLURAL or part.startswith(MANY_PROOFS)


def line_of(page: Page) -> str | None:
    """The line on the page record `page` of the proposed tip, or None."""
    tip = page.tip[:SHORT]
    if page.copied_from:
        made = page.first()[:SHORT]
        copied = page.copied_from[:SHORT]
        source = SAME if copied == made else BEFORE
        return STANDS.format(made=made, tip=tip, source=source.format(copied))
    if page.kept_from:
        return kept_line(page, page.kept_from)
    if page.fresh:
        return FRESH.format(tip=tip, why=why_of(page))
    return None


def block_of(page: Page | None) -> tuple[Block, ...]:
    """The block of the line on the merge page of the proposed tip, or none."""
    found = None if page is None else line_of(page)
    return block(None, (found,) if found else ())
