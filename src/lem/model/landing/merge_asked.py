"""What a merge is asked with, and why it may not go as asked (`landing.md` E, "Stale tap",
"GitHub refuses", "Owner merge refused for the base"; `main:land.expected_refusal`, `cmd_merge`,
`merge_locked`).

The owner's word is for the tip he saw: another tip merges nothing, and it goes only with its
proof, which Lem checked under the merge lock (`proof`;
`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 2): every call in his
name but `--standing` takes it, and the server carries out only an approval on record
(`--standing`), so `--via server` in his name with no `--standing` is refused. His standing merge
goes only while it stands. After GitHub refused a tip nobody merges it again unasked: only his word
does. A squash takes the subject of the builder's report, and a merge that keeps the branch's
commits takes none.
"""

import re
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.landing import feature, merge_approval
from lem.model.landing.world import Merger
from lem.records.base import Frozen
from lem.records.landing.merge import Via
from lem.records.landing.record import Landing
from lem.records.owner_word import OwnerWord

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

WHOLE = re.compile("[0-9a-f]{40}")
OWNER: Merger = "owner"


class Asked(Frozen, frozen=True, kw_only=True):
    """A merge asked for: who, through what, the whole commit the caller saw, whether it is
    the owner's standing merge, the subject of the one commit of a squash, the moment of
    the merge call on record whose outcome the owner checked on GitHub (`checked`): his word
    for a new call over it, a word the first call cannot carry; and the proof of his own word,
    as Lem checked it under the merge lock (`proof`; None before the check, and for the merge
    agent's merge and his standing merge carried out)."""

    by: Merger
    via: Via
    tip: str | None = None
    standing: bool = False
    subject: str | None = None
    checked: str | None = None
    proof: OwnerWord | None = None


def server_refusal(slug: str, asked: Asked) -> Refusal | None:
    """Why the server may not merge in the owner's name as asked: it carries out only his
    approval on record (`--standing`), never a word of his of its own."""
    if asked.by != OWNER or asked.standing or asked.via != "server":
        return None
    return Refusal(
        "owner-word-server",
        f"--via server with --by owner carries out only an approval of the owner's on record, "
        f"and this merge of {slug} has no --standing: nothing was merged",
        "the board's server passes --standing for an approval that stands; the owner's own "
        "word runs from a session with --typed SENTENCE or --reply ID",
    )


def word_refusal(slug: str, asked: Asked) -> Refusal | None:
    """Why the owner's own word may not merge as asked: the server's call in his name with no
    approval on record, or no proof of his word that Lem checked."""
    server = server_refusal(slug, asked)
    if server is not None or asked.by != OWNER or asked.standing:
        return server
    if asked.proof is not None:
        return None
    return Refusal(
        "owner-word-missing",
        f"the merge of {slug} in the owner's name gives no proof of his word that Lem "
        "checked: nothing was merged",
        "give one whole sentence the owner typed with --typed SENTENCE, or the id of his "
        "reply with --reply ID; with neither, ask the owner and wait for his answer",
    )


def tip_why(record: Record, asked: Asked, world: World) -> str | None:
    """Why the tip the caller saw is not the proposed one: not a whole commit, his standing
    merge that no longer stands, the owner's word for another tip, or another tip."""
    proposed = (record.landing or Landing()).proposed
    shown = proposed.tip if proposed else None
    tip = asked.tip
    held = merge_approval.stands(record, world).why if asked.standing else None
    found = (
        (
            tip is not None and not WHOLE.fullmatch(tip),
            f"--tip is not a whole commit: {tip}",
        ),
        (
            held is not None,
            f"no merge of the owner's stands for {shown}: {held}",
        ),
        (
            asked.by == OWNER and not asked.standing and tip != shown,
            f"the owner's merge names {tip}, and the proposal is {shown}",
        ),
        (
            tip is not None and tip != shown,
            f"it was asked for {tip}, and the proposal is {shown}",
        ),
    )
    return next((pair[1] for pair in found if pair[0]), None)


def tip_refusal(record: Record, asked: Asked, world: World) -> Refusal | None:
    """Why the merge may not go for the tip the caller saw (`tip_why`)."""
    why = tip_why(record, asked, world)
    if why is None:
        return None
    slug = record.task.slug
    return Refusal(
        "tip",
        f"{why}: nothing was merged",
        f"the owner reads the pull request as it is now (lem land next {slug}), and merges "
        "the tip he saw",
    )


def github_refusal(record: Record, asked: Asked) -> Refusal | None:
    """Why the merge agent and the server do not merge a tip GitHub refused: no automatic
    retry of that tip; the owner's word merges it after he acted on GitHub."""
    landing = record.landing or Landing()
    refused, proposed = landing.refused, landing.proposed
    if asked.by == OWNER and not asked.standing:
        return None
    if refused is None or refused.source != "github" or proposed is None:
        return None
    if refused.tip != proposed.tip:
        return None
    return Refusal(
        "github",
        f"GitHub refused the merge of {refused.tip}: {refused.line}; it is not tried again "
        "unasked",
        "the owner acts on GitHub, then merges it on his word",
    )


def message_refusal(world: World, asked: Asked) -> Refusal | None:
    """Why the subject does not fit the merge: a squash needs it, a merge that keeps the
    branch's commits takes none. A feature is always a squash."""
    squash = feature.squashes(world)
    if squash and world.rules.history != "squash" and not asked.subject:
        why = "the request is a feature: its branch lands as one commit, with a subject"
        fix = "pass --message with the commit subject of the feature"
    elif squash and not asked.subject:
        why = (
            'branch.history is "squash": the one commit takes the subject of the report'
        )
        fix = "pass --message with the commit subject of the builder's report"
    elif not squash and asked.subject:
        why = (
            'branch.history is "keep": the branch\'s own commits land, with no subject'
        )
        fix = "run it again with no --message"
    else:
        return None
    return Refusal("message", why, fix)


def refusal(record: Record, world: World, asked: Asked) -> Refusal | None:
    """The first reason the merge may not go as asked."""
    return (
        word_refusal(record.task.slug, asked)
        or tip_refusal(record, asked, world)
        or github_refusal(record, asked)
        or message_refusal(world, asked)
    )


def contract_moved(record: Record) -> bool:
    """Whether the proposal's criteria differ from the task's current contract."""
    proposed = (record.landing or Landing()).proposed
    return (
        proposed is not None
        and contract.moved(record.task, proposed.contract) is not None
    )
