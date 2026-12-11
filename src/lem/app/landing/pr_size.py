"""The size of the pull request's body before each send of it
(`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`, criterion 6 and decision 4): GitHub
refuses a body over 65,536 characters, and a send it refuses leaves nothing, so a body over the
limit is refused before the send, never cut. The refusal gives the body's size, the limit and its
largest part, each part named where it is made: at the proposal the head, the results, the bar and
each fold (`pr_text.parts`); at the merge's edit the text on GitHub and the merge's lines
(`merge_text.sent`)."""

from lem.kernel.errors import Refusal

# GitHub's limit of the body of a pull request, in characters.
LIMIT = 65_536
GITHUB = "the text on GitHub"
MERGE = "the merge's lines"

# A part of the body: its name, as the owner reads it, and its size in characters.
type Part = tuple[str, int]


def over(body: str) -> bool:
    """Whether GitHub refuses `body` for its size."""
    return len(body) > LIMIT


def largest(parts: tuple[Part, ...]) -> str:
    """The name of the part with the most characters, the first of two of the same size."""
    return max(parts, key=lambda part: part[1])[0]


def said(body: str, parts: tuple[Part, ...]) -> str:
    """The body's size, the limit and its largest part, in one sentence."""
    return (
        f"the body of the pull request is {len(body):,} characters, GitHub takes "
        f"{LIMIT:,}; its largest part is {largest(parts)}"
    )


def edited(given: str, body: str) -> tuple[Part, ...]:
    """The two parts of the body of the merge's edit: the text the forge holds (`given`), and
    the merge's lines the edit adds to it."""
    added = max(len(body) - len(given), 0)
    return ((GITHUB, len(given)), (MERGE, added))


def refusal(slug: str, body: str, parts: tuple[Part, ...]) -> Refusal:
    """The refusal of the proposal's body over the limit, before it is published, pushed or
    sent: its size, the limit and its largest part."""
    return Refusal(
        "size",
        f"{said(body, parts)}; nothing went to GitHub",
        "make that part shorter where it is written (the notes are the session's file; a "
        "part Lem writes from the record is a defect of Lem for the owner), then run "
        f"lem land propose {slug} again",
    )
