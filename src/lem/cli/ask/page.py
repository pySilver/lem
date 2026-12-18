"""`lem ask page`: show the questions that still wait over the task's session, without taking
focus.

A talk's Inbox page shows its thread alone, over the tailnet when another Mac presents the
session. Read the ask first so even a refusal outside agterm gives the thread's link. For the
criteria and older local pages, run `plannotator annotate` with sharing off and mark the session
as waiting for the owner.

The page ends on an answer, a withdrawal or his close. A move to the Inbox gives the session the
line with the thread's link. After his close only `--again`, on his word, opens it again. A
line, a moved ask and an Inbox ask outside a talk open no page.
"""

import os

import click
import msgspec

from lem.app.asks import at_mac, page, thread_page
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask page`."""

    slug: str
    ask: str
    again: bool = False


def run(call: Call) -> page.Paged:
    """Show the ask at the Mac, and read the page's end."""
    folder = place.folder()
    away = thread_page.outside(folder, call.slug, call.ask)
    mac = at_mac.bound(folder, os.environ, away)
    return page.page(folder, call.slug, (call.ask, call.again), mac)


COMMAND = click.Command(
    "page",
    params=[
        click.Argument(["slug"]),
        click.Argument(["ask"]),
        click.Option(
            ["--again"],
            is_flag=True,
            help="open the page again after the owner closed one: only on the owner's word",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Show an ask's questions on one page over the task's session at the Mac, a talk's "
        "page as its Inbox thread, and wait."
    ),
)
