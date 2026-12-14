"""`lem land repair`: the owner's repair at the merge call, and the end of its builder with no
commit.

    lem land repair SLUG --tip TIP [--typed SENTENCE | --reply ID]
    lem land repair SLUG --none REASON

Task 2 of `docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md` builds it
(`app/landing/owner_repair.py`, `owner_repair_end.py`). His Repair takes the proof of his word,
`--typed` or `--reply` (`cli/owner_word.py`); with `--reply`, against Lem's merge question at
TIP, or against its question of what to repair when his repair of TIP waits for his words.
`--none` ends the repair
whose builder committed nothing, with the builder's reason, and takes no proof.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.addons.inbox import asked_for
from lem.app.landing import owner_repair, owner_repair_end
from lem.cli import checks, owner_word, place
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope

# The words that only the owner's Repair takes, and none of the end with no commit.
HIS = ("tip", "typed", "reply")


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land repair`."""

    slug: str
    tip: str | None = None
    typed: str | None = None
    reply: str | None = None
    none: str | None = None


def run(call: Call) -> Envelope:
    """Take the owner's Repair at the merge call, with the check of the proof of his word the
    call carries, or end his repair whose builder committed nothing."""
    folder = place.folder()
    if call.none is not None or call.tip is None:
        return owner_repair_end.run(folder, call.slug, call.none or "")
    asked = (None, None)
    if call.reply is not None:
        state = places.workspace(folder).state
        asked = (
            asked_for.merge_put(state, call.slug, call.tip),
            asked_for.repair_put(state, call.slug, call.tip),
        )
    proof = (call.typed, call.reply)
    proofs = owner_repair.Proofs(
        merge=owner_word.hear_words(folder, proof, asked[0]),
        what=owner_word.hear_words(folder, proof, asked[1]),
    )
    return owner_repair.run(folder, call.slug, call.tip, proofs)


def given(words: checks.Given) -> checks.Given:
    """Refuse a call that gives neither the owner's Repair at a tip nor the end with no
    commit, or both."""
    ctx = click.get_current_context()
    his = any(words.get(name) is not None for name in HIS)
    if words.get("none") is not None and his:
        why = (
            "--none ends the repair whose builder committed nothing: it takes no --tip, "
            "--typed or --reply"
        )
        raise click.UsageError(why, ctx)
    if words.get("none") is None and words.get("tip") is None:
        why = "give --tip TIP with the proof of the owner's word, or --none REASON"
        raise click.UsageError(why, ctx)
    return words


COMMAND = click.Command(
    "repair",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--tip"],
            help="the whole commit of the merge call that the owner answered with Repair",
        ),
        owner_word.typed_option(),
        owner_word.reply_option(),
        click.Option(
            ["--none"],
            metavar="REASON",
            help=(
                "the end of the repair whose builder committed nothing, with the builder's "
                "reason: the merge of the tip is the owner's again"
            ),
        ),
    ],
    callback=lambda **words: run(msgspec.convert(given(words), Call)),
    help=(
        "The owner's repair at the merge call, on his word: its record, and the builder that "
        "makes it; with --none, the end of that builder with no commit."
    ),
)
