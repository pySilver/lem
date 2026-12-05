"""The explainer page of a merge question that is the owner's (`model/landing/explainer.py`): the
merge rows the look holds while their page is owed, which make no `Wait`, and the part the page is
in the message that goes: attached, or a `Missing:` line with why.

The question of a held row is made at the first look after the hold ends, from the files as they are
then (`prepare.py`); its `Wait` has no key of the page, so a page made after the send changes
nothing that went. While a row is held, a question of an earlier tip that went stays as it is, as a
row that waits behind a note does (`rules.same`): the new question replaces it when it goes.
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
# The task's folder by its slug.
type Folders = Callable[[str], Path]


def skill_of(called: Here) -> Skill:
    """Whether Claude Code loads the skill of the page in the workspace of `called`, asked
    once at most."""
    return functools.cache(
        functools.partial(explainer_files.skill_found, called.where.checkout)
    )


def facts_of(folder: Path, found: RowFacts, skill: Skill) -> explainer.Facts | None:
    """What decides the page of the merge row of `found`, whose task's folder is `folder`;
    None for a row that is no merge question of his. `skill` says whether Claude Code loads
    the skill, asked only for such a row."""
    review = merges.review_of(found) if found.row.kind == "merge" else None
    if review is None:
        return None
    session = found.look.session
    return explainer.Facts(
        on=found.look.basis.explainer,
        skill=skill(),
        live=session is not None and session.live,
        page=explainer_files.page_of(folder, review.tip, found.now),
        read_at=review.at,
        now=found.now,
    )


def held(
    folder_of: Folders, facts: tuple[RowFacts, ...], skill: Skill
) -> frozenset[str]:
    """The keys of the merge rows whose page is owed and not late: no `Wait` for them yet."""
    owed = functools.partial(holds, folder_of, skill=skill)
    return frozenset(found.row.key for found in filter(owed, facts))


def holds(folder_of: Folders, found: RowFacts, skill: Skill) -> bool:
    """Whether the page of the merge question of `found` is owed and not late."""
    facts = facts_of(folder_of(found.row.task), found, skill)
    return facts is not None and explainer.holds(facts)


def part(
    folder: Path, found: RowFacts, skill: Skill
) -> tuple[Attached | None, str | None]:
    """The page attached, as the Inbox checks an attachment, or the `Missing:` line that says
    why it is not; neither with the setting off, or for a row that is no merge question."""
    facts = facts_of(folder, found, skill)
    said = explainer.OFF if facts is None else explainer.said(facts)
    review = merges.review_of(found)
    if said.made and review is not None:
        name = explainer_files.named(review.tip, explainer.PAGE)
        return shown.attached(folder, explainer.WHAT, name), None
    if said.why is None:
        return None, None
    return None, framed.missing(explainer.WHAT, said.why)
