"""`lem experts brief`: the experts' brief of one question in words.

lem experts brief --question Q [--context C] [--option O]... [--file F]... [--seat S]...
    [--task SLUG]

With `--task`, the question belongs to that task (a decision of its ladder), and its folder is in
the task's own folder, where `lem decisions log --experts` reads it.
"""

import click
import msgspec

from lem.addons.experts import ask
from lem.addons.experts.records import Asked, Brief
from lem.cli.place import folder

Call = Asked


def run(call: Call) -> Brief:
    """Run the experts command in the active checkout."""
    return ask.ask(folder(), call)


COMMAND = click.Command(
    "brief",
    params=[
        click.Option(
            ["--question"],
            required=True,
            help="a question in words, which has a folder of its own",
        ),
        click.Option(
            ["--context"], default="", help="what is being decided, and why it came up"
        ),
        click.Option(
            ["--option", "options"],
            multiple=True,
            help="an option, word for word, once for each",
        ),
        click.Option(
            ["--file", "files"],
            multiple=True,
            help="a file that matters, once for each",
        ),
        click.Option(
            ["--seat", "seats"],
            multiple=True,
            help="an expert, once for each, in the place of seats.experts",
        ),
        click.Option(["--task"], help="the task whose decision the question is"),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The experts' brief of one question in words.",
)
