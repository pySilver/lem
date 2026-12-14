"""The size of the pull request's body before each send of it
(`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`, criterion 6 and decision 4;
`docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`, criterion 4;
`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`, task 2): GitHub refuses a body over
65,536 characters, and a send it refuses leaves nothing, so a body over the limit is refused
before the send, never cut. The refusal gives the body's size, the limit, its largest part, each
part named where it is made, and what to cut: at the proposal the head, the results, the lines
of the criteria's tests the base broke, the fold of the repairs' lists, the fold of the files
that lost a test and each fold of the decisions (`pr_text.parts`); at the merge's edit the
text on GitHub and the merge's lines (`merge_text.fits`).

The text on GitHub is the larger part of an edit when the owner wrote long words there, or when
an earlier release of Lem wrote the body whole. No proposal is due on an open pull request
(`phases.opened`) nor after the merge (`phases.after`), so no step of Lem's replaces that body:
the owner shortens the text on GitHub. Then the merge review, the board at its look at GitHub
(`board/duties/text.py`) or, after the merge, `lem land merged` tries the edit again.

Lem's own lines over the limit by themselves are a defect that only a release of Lem clears: at
the proposal the body printed with no decisions of the build's notes (`ours_refusal`), at the
merge's edit the merge's lines alone, each with its line break (`ours`). The caller then puts the
hold of a release on the task (`held`) and refuses as here, with a fix that says the task waits
for a release of Lem, the owner's word.
"""

from collections import Counter
from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import waits_for

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.records.record import Record

# GitHub's limit of the body of a pull request, in characters.
LIMIT = 65_536
GITHUB = "the text on GitHub"
MERGE = "the merge's lines"
# What to cut from an edit whose merge's lines alone are over the limit.
OURS = (
    "nothing the owner wrote: the merge's lines alone are over the limit, and only a release "
    "of Lem makes them shorter"
)
# The step after the hold of a release is lifted, by whether GitHub merged the pull request;
# it names the task's slug.
AFTER = MappingProxyType(
    {
        True: "lem land merged {0} tries the edit again, as Lem's board does at its own pace",
        False: (
            "Lem's board tries the edit again at its next look at GitHub, and lem land next "
            "{0} gives the session's step"
        ),
    }
)
# What to cut from an edit whose merge's lines fit by themselves.
THEIRS = (
    "the owner shortens the text on GitHub, his own words there or a body an earlier "
    "release of Lem wrote"
)
# The step after the owner's cut, by whether GitHub merged the pull request; it names the
# task's slug.
STEPS = MappingProxyType(
    {
        True: "after the owner's cut, lem land merged {0} tries the edit again",
        False: (
            "after the owner's cut, run lem land next {0} and take the step it gives; "
            "Lem's board, when it runs, tries the edit again at each look at GitHub"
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


def ours(body: str, wanted: tuple[str, ...]) -> int:
    """The size of the merge's lines in the newer `body`: each line of `wanted`
    (`merge_notes.wanted`) that the body holds, those already on GitHub and those the edit
    adds, with the line break each needs (decision 10 of the plan's talk)."""
    left = Counter(body.splitlines())
    size = 0
    for line in wanted:
        if left[line]:
            left[line] -= 1
            size += len(line) + 1
    return min(size, len(body))


def edited(body: str, wanted: tuple[str, ...]) -> tuple[Part, ...]:
    """The two parts of the newer body of the merge's edit: the merge's lines (`ours`), and
    the rest of it as the text on GitHub, which the owner can cut."""
    merge = ours(body, wanted)
    return ((GITHUB, len(body) - merge), (MERGE, merge))


def lem_over(parts: tuple[Part, ...]) -> bool:
    """Whether the merge's lines of an edit's `parts` are over the limit by themselves, so
    that no cut of the owner's makes the body fit."""
    return dict(parts)[MERGE] > LIMIT


def waiting(running: str) -> str:
    """The fix's opening of a refusal that only a release of Lem clears."""
    return (
        f"the task waits for a release of Lem after {running}, on the owner's word, and a "
        "newer Lem lifts the hold"
    )


def refusal(slug: str, body: str, parts: tuple[Part, ...]) -> Refusal:
    """The refusal of the proposal's body over the limit, before it is published, pushed or
    sent: its size, the limit and its largest part."""
    return Refusal(
        "size",
        f"{said(body, parts)}; nothing went to GitHub",
        "Lem's own lines fit without the decisions of the build's notes, which are the "
        f"session's file: make them shorter, then run lem land propose {slug} again",
    )


def ours_refusal(
    slug: str, body: str, parts: tuple[Part, ...], *, own: int, running: str
) -> Refusal:
    """The refusal of the proposal's body whose own lines, printed with no decisions of the
    build's notes (`own` characters), are over the limit by themselves: only a release of Lem
    after `running` clears it."""
    return Refusal(
        "size",
        f"{said(body, parts)}; without the decisions of the build's notes it is still "
        f"{own:,}, so Lem's own lines make it too long; nothing went to GitHub",
        f"{waiting(running)}; then the task's session runs lem land propose {slug} again",
    )


def cut(*, merged: bool, running: str | None) -> tuple[str, str]:
    """What to cut from the body of the merge's edit, by whether GitHub merged the pull
    request, and the step after the cut, which may name the slug as `{0}`: nothing the owner
    wrote while the merge's lines are over the limit by themselves (`running`, the release that
    refused, is given then), and then a release after it; else his cut of the text on
    GitHub."""
    if running is not None:
        return OURS, f"{waiting(running)}; then {AFTER[merged]}"
    return THEIRS, STEPS[merged]


def edit_refusal(
    slug: str,
    body: str,
    parts: tuple[Part, ...],
    *,
    merged: bool,
    running: str | None,
) -> Refusal:
    """The refusal of the newer `body` of the merge's edit over the limit, by its `parts`
    (`edited`), before it is sent: its size, the limit, its larger part and what to cut, in
    its why, which the session reads after a later decision too (`text_now.edited`); `running`
    is the release that refused when the merge's lines alone are over the limit (`lem_over`),
    else None."""
    what, then = cut(merged=merged, running=running)
    size = said(body, parts)
    why = f"{WAITS[merged]}: {size}; nothing went to GitHub; what to cut: {what}"
    return Refusal("text", why, then.format(slug))


def held(context: Context, record: Record, refused: Refusal, running: str) -> None:
    """Put the hold of a release after `running` on the task, with the refusal's why, through
    the revision of `record` under the step's lock (`Context.write`), before the refusal; a
    task that a hold keeps already gets no write."""
    if record.task.hold is not None:
        return
    change = partial(
        waits_for.released, running=running, why=refused.why, now=context.world.now
    )
    context.write(record, change)
