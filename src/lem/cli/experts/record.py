"""`lem experts record`: record one expert's answer.

lem experts record --folder DIR --expert NAME [--task SLUG] [--agent claude|codex] [--seat S]...

`--task` names the task whose question it is (`lem experts brief --task`), and `--agent` the
agent the harness started for the expert, which a decision of the experts counts as the
answer's model family.
"""

from typing import TYPE_CHECKING, Literal

import click
import msgspec

from lem.addons.experts import record
from lem.cli.place import folder

if TYPE_CHECKING:
    from lem.addons.experts.records import Summary


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem experts record`."""

    folder: str
    expert: str
    task: str | None = None
    agent: Literal["claude", "codex"] | None = None
    seats: tuple[str, ...] = ()


def run(call: Call) -> Summary:
    """Run the experts command in the active checkout."""
    where = (call.task, call.agent)
    return record.record(folder(), call.folder, call.expert, where)


COMMAND = click.Command(
    "record",
    params=[
        click.Option(
            ["--folder"],
            required=True,
            help="the folder of the question, as brief printed it",
        ),
        click.Option(["--expert"], required=True, help="the expert that answered"),
        click.Option(["--task"], help="the task whose question it is"),
        click.Option(
            ["--agent"],
            type=click.Choice(["claude", "codex"]),
            help="the agent the harness started for the expert",
        ),
        click.Option(
            ["--seat", "seats"],
            multiple=True,
            help="an expert, once for each, in the place of seats.experts",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Record one expert's answer.",
)
