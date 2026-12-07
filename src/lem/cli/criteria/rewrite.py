"""`lem criteria rewrite`: a persona's rewrite of a criterion, taken before the owner's first yes.

    lem criteria rewrite SLUG --number N --was TEXT --now TEXT --by PERSONA

While the criteria wait for the owner's first yes after the personas' read of this text, a
persona's rewrite of criterion N's sentence that keeps its rule is taken: the record keeps it
(its number, the sentence before and after, the persona, the moment), then `criteria.md` takes
the new sentence with its case kept. His page shows it marked as changed, with the sentence before
under it, and the read stays the read of the rewritten text. Run again with the same words, it
ends a rewrite that stopped between the record and the file. Refused for a `--was` that is not the
sentence now, and after any approval: then a criterion changes with `lem decisions criterion`.
"""

import click
import msgspec

from lem.app.criteria import rewrite
from lem.cli import place
from lem.model.criteria.rewrite import Asked


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria rewrite`."""

    slug: str
    number: int
    was: str
    now: str
    by: str


def run(call: Call) -> rewrite.Rewritten:
    """Take the rewrite, or end one that stopped."""
    words = msgspec.structs.asdict(call)
    words.pop("slug")
    return rewrite.taken(place.folder(), call.slug, Asked(**words))


COMMAND = click.Command(
    "rewrite",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--number"],
            required=True,
            type=click.IntRange(1),
            help="the criterion's number",
        ),
        click.Option(["--was"], required=True, help="the criterion's sentence now"),
        click.Option(
            ["--now"],
            required=True,
            help="the persona's sentence, which keeps its rule",
        ),
        click.Option(["--by"], required=True, help="the persona who gave the rewrite"),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="A persona's rewrite of a criterion, taken before the owner's first yes.",
)
