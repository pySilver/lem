"""The lines that open the owner's Inbox merge question on a second look (criterion 6 of
`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`, decisions 16 and 20).

The opener reads the page that goes, never the look alone: the page's end names the look it opens
with (`Page.since`, the folder of that look under `explainer/looks/`), so the opener names that
look's day, in the time zone the machine runs in, and its short commit, also when one tip has two
looks on two bases. A page with no such look (a first look, a look whose commit is no longer in the
repository) gives no opener, and a message that does not attach the page gives none either: when
the Inbox refuses the page, the message goes again without it and without its opener
(`refused.without`, `unopened`).

When the proposal the question names says his earlier merge does not stand (`Proposed.owner_merge`
with `state` `ended`, the judgment `propose` recorded and the pull request's head says), the line
after the opener says so with its why and no commit, with or without the page.
"""

import re
from typing import TYPE_CHECKING

from lem.addons.inbox import merges
from lem.app.landing import explainer_files, explainer_looks
from lem.model.landing import last_look

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.parts import Attached
    from lem.addons.inbox.source import RowFacts
    from lem.records.landing.explainer import Look

OPENER = (
    "The explainer page opens with what changed since your last look, on {day} {month} "
    "({tip})."
)
ENDED = "Your earlier Merge did not go through: {why}."
# The opener as `OPENER` writes it, a paragraph of its own in the message's text.
OPENED = re.compile(
    r"^The explainer page opens with what changed since your last look, on [^\n]+ "
    r"\([0-9a-f]+\)\.$"
)


def opening_of(folder: Path, found: RowFacts, page: Attached | None) -> tuple[str, ...]:
    """The lines that open the merge message of `found`, whose task's folder is `folder`: the
    opener while it attaches `page` and that page opens with his last look, then the line that
    says his earlier merge did not go through."""
    return (*opener(folder, found, page), *ended(found))


def opener(folder: Path, found: RowFacts, page: Attached | None) -> tuple[str, ...]:
    """The line that says the attached page opens with what changed since his last look, with
    that look's day and short commit; none when the page does not go or opens with no look."""
    review = merges.review_of(found)
    if page is None or not page.part.path or review is None:
        return ()
    made = explainer_files.page_of(folder, review.tip, found.now)
    if made is None or not made.made or made.since is None:
        return ()
    look = explainer_looks.one(folder, made.since)
    return () if look is None else (said(look),)


def said(look: Look) -> str:
    """The opener of a second look whose last look is `look`."""
    local = look.at.astimezone()
    return OPENER.format(
        day=local.day, month=local.strftime("%B"), tip=last_look.short(look.tip)
    )


def ended(found: RowFacts) -> tuple[str, ...]:
    """The line that says his earlier merge did not go through, and why, when the proposal of
    the question's tip says so."""
    landing = found.look.record.landing
    proposed = landing.proposed if landing else None
    owner = proposed.owner_merge if proposed else None
    if owner is None or owner.state != "ended":
        return ()
    return (ENDED.format(why=owner.why.rstrip(".")),)


def unopened(body: str) -> str:
    """The text `body` without its opener, for a message that goes without the page."""
    kept = (part for part in body.split("\n\n") if not OPENED.match(part))
    return "\n\n".join(kept)
