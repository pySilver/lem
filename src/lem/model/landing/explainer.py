"""The explainer page of a merge that is the owner's (criteria 2 and 4 of
`docs/plans/2026-12-05-merge-messages-in-inbox-no-web-push.md`): whether the board server holds
his merge question while the page is made, what his message says of the page when it goes, and
why `lem land explainer` owes no builder for it.

The page goes with every merge that is his, whatever the reason of the call (a careful change, a
change that is not green, `branch.land = "owner"`, his "I review this one", the merge agent's
call). `branch.explainer = false` in the developer's own file turns it off: no hold, no page and
no line. The task's session starts one builder for the tip of the read that calls him, and the
board server makes no `Wait` for the merge row while that page is owed: the setting on, the skill
where Claude Code reads it, a session of the task that runs, and no end of the builder on record,
for `LIMIT` at most from the read's moment. Then the message goes once, from the files as they
are: the page, or a `Missing:` line with why. A page made after the send changes no `Wait`, so
the question that went is never withdrawn for it, and the page stays in the task's folder.

The page is no step of the landing: who merges and what `lem land next` names do not change, and
his merge is taken while the page is made.
"""

from datetime import timedelta

from lem.records.base import Frozen, Moment
from lem.records.landing.explainer import Page

# How long the server holds his merge question for the page, from the read's moment, in
# minutes: an unmeasured estimate of a builder's run with the skill (the plan, task 3).
LIMIT_MINUTES = 20
LIMIT = timedelta(minutes=LIMIT_MINUTES)
WHAT = "the explainer page"
FOLDER = "explainer"
PAGE = "explainer.html"
RECORD = "explainer.json"
NOT_INSTALLED = (
    "the skill plannotator-visual-explainer is not installed for Claude Code; "
    "run lem doctor"
)
NO_SESSION = "no session of the task runs to make it"
LATE = f"it was not made in {LIMIT_MINUTES} minutes"
GIVEN_UP = "its builder gave it up"


class Facts(Frozen, frozen=True, kw_only=True):
    """What decides the page of one merge that is his: `branch.explainer` (`on`), whether the
    skill is where Claude Code reads it, whether a session of the task runs, the builder's end
    for the read's tip, the read's moment, and now."""

    on: bool
    skill: bool
    live: bool
    page: Page | None = None
    read_at: Moment
    now: Moment


class Said(Frozen, frozen=True, kw_only=True):
    """What the message says of the page: attach it (`made`), a `Missing:` line with `why`, or
    nothing (the setting off)."""

    made: bool = False
    why: str | None = None


OFF = Said()


def holds(facts: Facts) -> bool:
    """Whether the server holds his merge question for the page: owed and not late."""
    owed = facts.on and facts.skill and facts.live and facts.page is None
    return owed and facts.now - facts.read_at < LIMIT


def said(facts: Facts) -> Said:
    """What the message says of the page when it goes, which is never while `holds`."""
    if not facts.on:
        return OFF
    if not facts.skill:
        return Said(why=NOT_INSTALLED)
    if facts.page is not None:
        return ended(facts.page)
    return Said(why=LATE if facts.live else NO_SESSION)


def ended(page: Page) -> Said:
    """The page its builder made, or why it gave the page up."""
    if page.made:
        return Said(made=True)
    return Said(why=page.why or GIVEN_UP)


def unowed(facts: Facts, tip: str) -> str | None:
    """Why no builder is owed for the page of `tip` now, or None when one is."""
    if not facts.on:
        return "branch.explainer is false"
    if not facts.skill:
        return NOT_INSTALLED
    if facts.page is not None:
        return ended_why(ended(facts.page), tip)
    if facts.now - facts.read_at >= LIMIT:
        return (
            f"the {LIMIT_MINUTES} minutes for the page of {tip} passed, so the owner's "
            "question goes without it"
        )
    return None


def ended_why(end: Said, tip: str) -> str:
    """Why the builder's end of the page of `tip` owes no builder."""
    if end.made:
        return f"the page of {tip} is made"
    return f"the page of {tip} was given up: {end.why}"
