"""When `taker.py` gives the front run to the board server. Start only at the front on a moved base
with authority, no later careful word or server stop and no feature or part. After `start`,
`checked` is gone. Follow `front_stop.START` until a stop gives the round back.

At every step compare `green_proof.criteria_digest` with the approval or read. A missing digest
gives the run to the session. For `checks`, `explainer` and `propose`, git's merge of the
authorized tip onto this base must give the rebased tree. Without git use the run's stop line. A
new page takes the session too (`page_stands.py`).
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
    """Facts beside the record for the server's turn. A missing `base`, `land` or `same` means the
    caller lacked the base, settings or git read. `page` says whether the old page stands and
    `feature` whether a part names this task.
    """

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
    """Check the server's claim apart from the front and base. Exclude features, parts, a later
    careful word or stop and authority without the same proof. The conflict duty can then leave
    the first try to the server without a session wake.
    """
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
