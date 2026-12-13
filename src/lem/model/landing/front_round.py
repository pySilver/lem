"""Which steps of the front's run on a moved base are the board's server's
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 2): the rule that
`taker.py` reads for the steps `start`, `base`, `checks`, `explainer` and `propose`; every other
step stays as `taker.py` gives it.

- `start` (`starts`): the server's for an open task that holds the front of the merge line
  (`merge_front.front` over every task's record, which its caller reads), on a base that moved
  since its checks (`merge_recheck.moved`), with the front's authority standing
  (`front_authority.of`) and the same proof (below), no careful word of the owner's after the
  proposal, and no stop line of the server's run since the proposal; never for a feature or a
  part of one, which the server's run does not land.
- every later step of the round (`runs`): the server's while the round opens with the server's
  start line (`front_stop.START`, which `begin.line_of` writes for a round whose start is the
  server's), no stop line of the run came after it (`front_stop.STOPS`), and the same proof
  holds. "A base that moved since its checks" names no step after `start`: the start clears
  `checked`, and from then `merge_recheck.moved` is false, so the round is read by its line.
- the same proof (`proved`): the owner's approval, or the merge agent's read, keeps the digest of
  the criteria with their tests at the moment of the authority (`Standing.criteria_digest`,
  `MergeRead.criteria_digest`), and it is the digest now (`green_proof.criteria_digest`). An
  authority that keeps none, as the release before wrote it, gives the run to the session.
- the proof of the same change (`same`, a fact of git that its caller reads): `checks`,
  `explainer` and `propose` are the server's only while git's merge of the authorized tip onto
  the round's base is the tree of the rebased tip. None where the caller reads no git (the
  board's rows, `lem land next SLUG --record`): there the run's own stop line for a changed tree
  gives the round back.
- `explainer` (`page`, a fact its caller reads): the server's only while the page of the tip
  proposed before stands for the tip now (`page_stands.py`); a new page is the session's.
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    careful_words,
    front_authority,
    front_stop,
    green_proof,
    merge_recheck,
    mergeread,
)
from lem.records.base import Frozen, Sha, Slug
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

START = "start"
# The steps of the front's run that the server takes, and of them those that need the proof of
# the same change.
STEPS = frozenset((START, "base", "checks", "explainer", "propose"))
PROVED = frozenset(("checks", "explainer", "propose"))


class Seen(Frozen, frozen=True, kw_only=True):
    """What the rule reads beside the record, which its caller gathers: the task that holds the
    front (`holder`), origin's base now (`base`, None where it is not known), `branch.land` as
    the settings give it (`land`, None where its caller read no settings), the proof of the same
    change (`same`, None where its caller reads no git), whether the page of the tip
    proposed before stands for the tip now (`page`), and whether a part names the task
    (`feature`)."""

    holder: Slug | None = None
    base: Sha | None = None
    land: front_authority.Land = None
    same: bool | None = None
    page: bool = False
    feature: bool = False


def of_world(world: World, *, same: bool | None = None) -> Seen:
    """The facts of the rule as the world `world` gives them: the task at the front, origin's
    base, who lands and whether a part names the task; with `same`, the proof of the same
    change its caller read."""
    land, feature = world.rules.land, world.feature is not None
    return Seen(
        holder=world.front, base=world.base, land=land, same=same, feature=feature
    )


def takes(record: Record, step: str, seen: Seen) -> bool:
    """Whether the step `step` of the task of `record` is the server's, by the facts `seen`."""
    if step == START:
        return starts(record, seen)
    if step not in STEPS or not runs(record, seen.land):
        return False
    if step == "explainer" and not seen.page:
        return False
    return step not in PROVED or seen.same is not False


def starts(record: Record, seen: Seen) -> bool:
    """Whether the start of a new round of the open task of `record` is the server's: it holds
    the front, origin's base moved since its checks, no careful word of the owner's came after
    the proposal, no stop line of the server's run came since the proposal, and the front's
    authority holds with the same proof."""
    landing = record.landing
    base = seen.base
    if landing is None or base is None or seen.holder != record.task.slug:
        return False
    moved = merge_recheck.moved(landing, base)
    return moved and claims(record, seen.land, feature=seen.feature)


def claims(
    record: Record, land: front_authority.Land, *, feature: bool = False
) -> bool:
    """Whether the next round of the open task of `record` on a moved base is the server's by
    all but the front and the base: the task is no feature (`feature`, a part names it) and no
    part of one, which the server's run does not land (`fixed.FEATURE`, `fixed.PART`), no
    careful word of the owner's came after the proposal, no stop line of the server's run came
    since the proposal, and the front's authority holds with the same proof. The board's
    conflict duty reads it for the task at the front, which wakes no session for a conflict
    that the server's run meets first."""
    landing, task = record.landing, record.task
    if landing is None or task.status != "open" or feature or task.part_of:
        return False
    if careful_words.after_proposal(record):
        return False
    proposed = landing.proposed
    if proposed is not None and front_stop.after(record, proposed.at):
        return False
    return proved(record, land)


def opened(record: Record) -> StateNoted | None:
    """The server's start line of the round of the task's landing, when the round opened with
    it; None for a round that the task's session started, and for a task not in its landing."""
    landing = record.landing
    if landing is None or record.task.status != "landing" or landing.started is None:
        return None
    began = landing.started.at
    found = [
        entry
        for entry in record.journal
        if isinstance(entry, StateNoted)
        and entry.line == front_stop.START
        and entry.at >= began
    ]
    return found[-1] if found else None


def runs(record: Record, land: front_authority.Land) -> bool:
    """Whether the round of the task's landing is the server's run now: it opened with the
    server's start line, no stop line of the run came after it (`running`), and the front's
    authority holds with the same proof."""
    return running(record) and proved(record, land)


def running(record: Record) -> bool:
    """Whether the task is in a round that the server's start opened, with no stop line of the
    run after that start."""
    line = opened(record)
    return line is not None and not front_stop.after(record, line.at)


def proved(record: Record, land: front_authority.Land) -> bool:
    """Whether the front's authority holds and keeps the digest of the criteria with their
    tests that the task has now: the owner's approval's, or for the merge agent's authority
    its newest read of the proposed tip's."""
    found = front_authority.of(record, land)
    if found is None:
        return False
    kept = digest_of(record, found.by)
    return kept is not None and kept == green_proof.criteria_digest(record.task)


def digest_of(record: Record, by: front_authority.By) -> str | None:
    """The digest of the criteria that the authority `by` kept: the owner's approval's, or the
    merge agent's newest read of the proposed tip's; None when it kept none."""
    landing = record.landing or Landing()
    if by == "owner":
        standing = landing.standing
        return None if standing is None else standing.criteria_digest
    read = mergeread.latest(landing)
    return None if read is None else read.criteria_digest
