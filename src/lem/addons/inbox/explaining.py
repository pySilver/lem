"""The explainer page of a merge question that is the owner's (`model/landing/explainer.py`): the
part the page is in the message, which goes at once: attached, or a `Missing:` line with why.

Each proposal has its page before it goes (`model/landing/explainer_row.py`), so the question
takes the page that exists, the saved page first; its `Wait` has no key of the page, so a page
made after the send changes nothing that went. At the Inbox's receipt of a merge question that
carries the page, the owner's look at it is written (`page_look.py`).
"""

import functools
from typing import TYPE_CHECKING

from lem.addons.inbox import framed, merges, shown
from lem.app.landing import explainer_files
from lem.model.landing import explainer

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.addons.inbox.parts import Attached
    from lem.addons.inbox.source import RowFacts
    from lem.app.sessions.here import Here

type Skill = Callable[[], bool]


def skill_of(called: Here) -> Skill:
    """Whether Claude Code loads the skill of the page in the workspace of `called`, asked
    once at most."""
    return functools.cache(
        functools.partial(explainer_files.skill_found, called.where.checkout)
    )


def facts_of(folder: Path, found: RowFacts, skill: Skill) -> explainer.Facts | None:
    """What decides the page of the merge row of `found`, whose task's folder is `folder`;
    None for a row that is no merge question of his. `skill` says whether Claude Code loads
    the skill, asked only for such a row with no page on record."""
    review = merges.review_of(found) if found.row.kind == "merge" else None
    if review is None:
        return None
    page = explainer_files.page_of(folder, review.tip, found.now)
    return explainer.Facts(skill=page is not None or skill(), page=page)


def part(
    folder: Path, found: RowFacts, skill: Skill
) -> tuple[Attached | None, str | None]:
    """The page attached, as the Inbox checks an attachment, or the `Missing:` line that says
    why it is not; neither for a row that is no merge question."""
    facts = facts_of(folder, found, skill)
    said = explainer.OFF if facts is None else explainer.said(facts)
    review = merges.review_of(found)
    if said.made and review is not None:
        name = explainer_files.named(review.tip, explainer.PAGE)
        return shown.attached(folder, explainer.WHAT, name), None
    if said.why is None:
        return None, None
    return None, framed.missing(explainer.WHAT, said.why)
