"""The size of the pull request's body before each send of it
(`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`, criterion 6 and decision 4;
`docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`, criterion 4): GitHub refuses a
body over 65,536 characters, and a send it refuses leaves nothing, so a body over the limit is
refused before the send, never cut. The refusal gives the body's size, the limit, its largest
part, each part named where it is made, and what to cut: at the proposal the head, the results
and each fold of the decisions (`pr_text.parts`); at the merge's edit the text on GitHub and the
merge's lines (`merge_text.fits`).

The text on GitHub is the larger part of an edit when the owner wrote long words there, or when
an earlier release of Lem wrote the body whole: before the merge, the next proposal replaces it
with the short frame (`pr_text.body`); after it, no proposal runs, and the owner shortens the text
on GitHub. The merge's lines are Lem's own, and a set of them over the limit is a defect of Lem.
"""

from types import MappingProxyType

from lem.kernel.errors import Refusal

# GitHub's limit of the body of a pull request, in characters.
LIMIT = 65_536
GITHUB = "the text on GitHub"
MERGE = "the merge's lines"
# What to cut from an edit whose larger part is the merge's lines, and the step after it.
OURS = (
    (
        "nothing the owner wrote: the merge's lines are Lem's own, and their size is a "
        "defect of Lem for the owner"
    ),
    "tell the owner, with this refusal, and wait for his word",
)
# What to cut from an edit whose larger part is the text on GitHub, and the step after it, by
# whether GitHub merged the pull request; the step names the task's slug.
THEIRS = MappingProxyType(
    {
        True: (
            (
                "the owner shortens the text on GitHub, his own words there or a body an "
                "earlier release of Lem wrote"
            ),
            "after the owner's cut, lem land merged {0} tries the edit again",
        ),
        False: (
            (
                "a body an earlier release of Lem wrote goes at the next proposal, which "
                "writes the short body, and the owner shortens his own words on GitHub"
            ),
            (
                "run lem land propose {0} again, after the owner's cut when his own words "
                "on GitHub are the long part"
            ),
        ),
    }
)
# What waits for the edit, by whether GitHub merged the pull request.
WAITS = MappingProxyType(
    {
        True: "GitHub merged the pull request and its newer text waits",
        False: "the merge agent's read waits for the pull request's newer text",
    }
)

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
        "make that part shorter where it is written (the decisions of the build's notes are "
        "the session's file; a part Lem writes from the record is a defect of Lem for the "
        f"owner), then run lem land propose {slug} again",
    )


def cut(larger: str, *, merged: bool) -> tuple[str, str]:
    """What to cut from the body of the merge's edit, by its larger part `larger` and whether
    GitHub merged the pull request, and the step after the cut, which may name the slug as
    `{0}`."""
    return OURS if larger == MERGE else THEIRS[merged]


def edit_refusal(slug: str, edit: tuple[str, str], *, merged: bool) -> Refusal:
    """The refusal of the body of the merge's edit over the limit (`edit`: the text on GitHub
    and the newer body), before it is sent: its size, the limit, its larger part and what to
    cut, in its why, which the session reads after a later decision too (`text_now.edited`)."""
    parts = edited(*edit)
    what, then = cut(largest(parts), merged=merged)
    size = said(edit[1], parts)
    why = f"{WAITS[merged]}: {size}; nothing went to GitHub; what to cut: {what}"
    return Refusal("text", why, then.format(slug))
