"""`lem land merge`: merge the pull request, on the owner's word or the merger's.

    lem land merge SLUG --by owner|merger [--message M] [--via V] [--standing] [--tip TIP]
        [--checked MOMENT] [--typed SENTENCE | --reply ID]

The step `land-merge` owns it. The owner's own word takes its proof, `--typed` or `--reply`
(`cli/owner_word.py`); the merge agent's merge and his standing merge carried out take none.
"""

from typing import TYPE_CHECKING, Literal

import click
import msgspec

from lem.addons.inbox import asked_for
from lem.app.landing import merge
from lem.cli import checks, owner_word, place
from lem.cli.words import choice
from lem.model.landing.merge_asked import Asked
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope

type By = Literal["owner", "merger"]
# The words that carry the proof of the owner's own word (`cli/owner_word.py`).
PROOFS = ("typed", "reply")
type Via = Literal["session", "server"]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land merge`."""

    slug: str
    by: By
    message: str | None = None
    via: Via = "session"
    standing: bool = False
    tip: str | None = None
    checked: str | None = None
    typed: str | None = None
    reply: str | None = None


def run(call: Call) -> Envelope:
    """Merge the pull request, as asked, with the check of the proof of the owner's word the
    call carries; with `--reply`, against Lem's merge question at the tip it names."""
    folder = place.folder()
    asked = Asked(
        by=call.by,
        via=call.via,
        tip=call.tip,
        standing=call.standing,
        subject=call.message,
        checked=call.checked,
    )
    put = None
    if call.reply is not None and call.tip is not None:
        state = places.workspace(folder).state
        put = asked_for.merge_put(state, call.slug, call.tip)
    hear = owner_word.hear(folder, (call.typed, call.reply), put)
    return merge.run(folder, call.slug, asked, hear=hear)


def given(words: checks.Given) -> checks.Given:
    """Refuse `--standing` with the merge agent: it is the owner's merge that stood; and a
    proof of his word on any call but his own word: the merge agent's merge and his standing
    merge carried out take none."""
    ctx = click.get_current_context()
    if words.get("standing") and words.get("by") != "owner":
        why = "--standing is the owner's merge that stood through a moved base: --by owner"
        raise click.UsageError(why, ctx)
    proved = any(words.get(name) is not None for name in PROOFS)
    own = words.get("by") == "owner" and not words.get("standing")
    if proved and not own:
        why = "--typed and --reply prove the owner's own word: --by owner, with no --standing"
        raise click.UsageError(why, ctx)
    return words


COMMAND = click.Command(
    "merge",
    params=[
        click.Argument(["slug"]),
        click.Option(["--by"], required=True, type=choice(By), help="who merges"),
        click.Option(
            ["--message"],
            help="the subject of the one commit, when branch.history is squash",
        ),
        click.Option(
            ["--via"], type=choice(Via), default="session", help="who runs this call"
        ),
        click.Option(
            ["--standing"],
            is_flag=True,
            help="with --by owner: his merge that a moved base refused, still standing",
        ),
        click.Option(["--tip"], help="the whole commit the caller saw"),
        click.Option(
            ["--checked"],
            help=(
                "the moment of a merge call on record that the owner checked on GitHub: "
                "his word for a new call over it"
            ),
        ),
        owner_word.typed_option(),
        owner_word.reply_option(),
    ],
    callback=lambda **words: run(msgspec.convert(given(words), Call)),
    help="Merge the pull request, on the owner's word or the merger's.",
)
