"""Finish the builder's proposal page only for the worktree tip and the landing's round. Before
`--made` writes, check the drafts (`explainer_held.py`) and ask again why the old page did not
stand. Lem takes the page's picture itself (`explainer_made.py`). Write the page, picture, lines
and notes before the end so a partial write never satisfies the row.

Keep the owner's last look, the cause of a fresh page and any repair brief for this tip and
round (`explainer_repaired.marked`). A picture Lem could not take is a give-up that Lem writes,
with its cause, counted as a `--missing` is: the first leaves the page due. A second since the
last block for this tip and round, or a missing skill, blocks with the reason
(`model/landing/explainer_block.py`).
"""

from functools import cache, partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.adapters.browser_picture import NoPictureError
from lem.app.landing import (
    explainer_files,
    explainer_given,
    explainer_held,
    explainer_made,
    explainer_open,
    explainer_repaired,
    explainer_round,
    explainer_told,
)
from lem.app.landing.explainer_kept import kept_at_made
from lem.app.landing.explainer_stands import asked, fresh
from lem.kernel.errors import Refusal
from lem.model.landing import explainer, explainer_block, page_stands
from lem.store import guard, tasks

if TYPE_CHECKING:
    from lem.app.landing.explainer_page import Ended
    from lem.kernel.envelope import Envelope
    from lem.records.landing.explainer import Page
    from lem.records.record import Record
    from lem.store import places

CODE = "explainer-round"


def pinned(
    seen: explainer_round.Seen, given: Ended, given_round: int | None
) -> Refusal | None:
    """Why the end of `given` in the round `given_round` is not of the tip and the round the page
    is owed for."""
    slug, now_round = seen.record.task.slug, explainer_round.landing_round(seen)
    fix = (
        f"lem land explainer {slug} names the page owed now, with its tip and its round"
    )
    if given.tip != seen.tip:
        why = f"{given.tip} is not the tip of {slug}'s worktree, {seen.tip}"
        return Refusal(CODE, why, fix)
    if given_round != now_round:
        why = f"round {given_round} is not the landing's round of {slug}, {now_round}"
        return Refusal(
            CODE, f"{why}: a page of another round goes with no proposal", fix
        )
    return None


def again(record: Record, before: Page | None, made: Page) -> bool:
    """Whether `made` gives up the page a second time for the same tip and round, after a
    give-up that no block of `record` spent."""
    if before is None or before.made or explainer_block.spent(record, before):
        return False
    return (before.tip, before.round) == (made.tip, made.round)


def blocked(seen: explainer_round.Seen, made: Page) -> None:
    """Hold the task blocked with the why of the give-up `made`."""
    record = seen.record
    change = partial(
        explainer_block.blocked,
        tip=made.tip,
        why=made.why or explainer.GIVEN_UP,
        now=seen.now,
    )
    tasks.update(seen.state, record.task.slug, change, record.revision)


def lines_now(seen: explainer_round.Seen, not_green: explainer_given.Open) -> str:
    """The lines Lem gives a page builder now, with what keeps the request from green read by
    `not_green`."""
    return explainer_given.text_of(seen.record, seen.one_lab, not_green())


def opened(seen: explainer_round.Seen) -> str | None:
    """The owner's last look the page of the tip opens with, by the name of its folder: the one
    `lem land explainer` gives the builder (`explainer_since.py`); None on a first look and when
    what changed since it cannot be shown, as the page then opens with the line that says so."""
    since = seen.since
    if since is None or since.range is None:
        return None
    return since.look


def ended(
    seen: explainer_round.Seen,
    given: Ended,
    given_round: int | None,
    not_green: explainer_given.Open,
    stands: explainer_round.Stands = explainer_round.unasked,
) -> Page:
    """Write the builder's end of the page of `given.tip` in the landing's round (`recorded`);
    for a give-up, the end, then the block when it is the second for that tip and round since
    the last block, or when no builder can make the page; refused for drafts that leave out the
    verdict with the reasons `not_green` reads, the checks line or a decision taken for the
    owner, before any write."""
    refused = pinned(seen, given, given_round) or explainer_held.lacking(
        seen.record, seen.one_lab, given.drafts, not_green
    )
    if refused is not None:
        raise refused
    before = explainer_files.page_of(seen.folder, given.tip, seen.now)
    made = recorded(seen, given, not_green, stands)
    explainer_files.written(seen.folder, made)
    twice = again(seen.record, before, made)
    if not made.made and (twice or not seen.skill):
        blocked(seen, made)
    return made


def recorded(
    seen: explainer_round.Seen,
    given: Ended,
    not_green: explainer_given.Open,
    stands: explainer_round.Stands,
) -> Page:
    """The end of `given` to write: for a page made, why the page proposed before did not stand
    after a clean rebase, as `stands` says before any write, then the page and the picture Lem
    takes whole and the lines and the notes it was made from (`explainer_kept.py`), each before
    the end that says made, with the old page its builder started from and what it made again
    (`explainer_repaired.marked`); for a give-up, and a picture Lem could not take, the end."""
    landing_round = explainer_round.landing_round(seen)
    if given.drafts is None:
        return given.record(seen.now, landing_round, opened(seen))
    cause = fresh(stands(partial(lines_now, seen, not_green)))
    try:
        explainer_made.made(seen.folder, given.tip, given.drafts, pictured=True)
    except NoPictureError as error:
        unmade = replace(given, drafts=None, why=explainer_made.unmade_why(error))
        return unmade.record(seen.now, landing_round, opened(seen))
    kept_at_made(seen.folder, given.tip, landing_round)
    made = given.record(seen.now, landing_round, opened(seen), cause)
    return explainer_repaired.marked(seen.folder, made, landing_round)


def run(
    workspace: places.Workspace,
    record: Record,
    given: Ended | None,
    given_round: int | None,
    *,
    carries: bool = False,
) -> Envelope:
    """`lem land explainer SLUG` while the landing prepares, and with `--tip` the builder's
    end; `carries` for the board server's run at the front of the merge line, whose authority
    carries, so that no look of the owner stops the page (`page_stands.Facts.carries`)."""
    seen = explainer_round.seen_of(workspace, record)
    unmet = cache(partial(explainer_open.reasons, workspace, record, seen.now))
    stands = partial(asked, workspace, seen, carries=carries)
    if given is None:
        return explainer_round.owed_envelope(
            seen, unmet, stands, partial(explainer_repaired.briefed, workspace, seen)
        )
    guard.writable(workspace.state)
    made = ended(seen, given, given_round, unmet, stands)
    slug = record.task.slug
    return explainer_told.round_envelope(slug, made, tasks.read(workspace.state, slug))


def stands_now(workspace: places.Workspace, record: Record) -> bool:
    """Whether the page of the tip proposed before stands for the worktree's tip now, as the
    board server's run at the front of the merge line asks before it takes the step
    `explainer`, whose authority carries (`front_round.Seen.page`)."""
    seen = explainer_round.seen_of(workspace, record)
    unmet = cache(partial(explainer_open.reasons, workspace, record, seen.now))
    found = asked(workspace, seen, partial(lines_now, seen, unmet), carries=True)
    return not isinstance(found, page_stands.Fresh)
