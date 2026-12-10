"""The rows of Plannotator: its program at the release Lem was tested with or newer, whether its
Inbox runs and at an address agterm loads, whether the Inbox has an address on the tailnet, and
its plugin of Claude Code (`plannotator_plugin.py`).

Each row reads through the port's adapter (`lem.adapters.plannotator`), bound to the look's
environment, so that the check and Lem read Plannotator's output with the same records. The
Inbox is asked only `inbox status`, which starts nothing (the plan's decision 1). A refusal or a
fault of the adapter (an output that does not decode, a program that does not answer in time) is
the failure of its row, with the adapter's words, and every other row still comes.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters.claude_checkouts import main_checkout
from lem.adapters.plannotator import PlannotatorCli, bind
from lem.cli.doctor import codex
from lem.cli.doctor import plannotator_words as words
from lem.cli.doctor.plannotator_plugin import plugin_row
from lem.kernel.errors import Fault, Refusal
from lem.model.asks import thread_address
from lem.ports.place import Place

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look
    from lem.cli.doctor.row import Row
    from lem.ports.plannotator_inbox import InboxStatus

NOT_INSTALLED = "plannotator is not on PATH: see the plannotator row"
NOT_RUNNING_HERE = "the Plannotator Inbox does not run: see the Plannotator Inbox row"
STATUS_UNREAD = (
    "the check could not read the Plannotator Inbox's status: "
    "see the Plannotator Inbox row"
)
NO_TAILNET = (
    "the Inbox runs with no address on the tailnet, so the owner's phone cannot reach it over "
    "the tailnet"
)


def failed(row: Row, error: Refusal | Fault) -> Row:
    """`row` failed with the adapter's words: a refusal's why and fix, or a fault's words with
    no fix of its own."""
    if isinstance(error, Refusal):
        return msgspec.structs.replace(
            row, detail=error.why, without_it=error.fix, line=None
        )
    return msgspec.structs.replace(row, detail=str(error), without_it=None, line=None)


def program_row(cli: PlannotatorCli) -> Row:
    """The program, and whether its version is the one Lem was tested with or newer."""
    try:
        version = cli.version()
    except (Refusal, Fault) as error:
        return failed(words.PROGRAM, error)
    said = f"plannotator {version.text}"
    if version.parts >= words.TESTED:
        return msgspec.structs.replace(
            words.PROGRAM, found=True, detail=said, line=None
        )
    return msgspec.structs.replace(
        words.PROGRAM,
        detail=f"{said}, older than {words.TESTED_TEXT}, the release Lem was tested with",
        without_it=words.TOO_OLD,
        line=words.UPDATE,
    )


def inbox_row(cli: PlannotatorCli) -> tuple[Row, InboxStatus | None]:
    """Whether the Inbox runs, and its status when the adapter read one. An Inbox that runs at
    an address agterm does not load is found, with a warning: a talk's page cannot show over
    the task's session (`BLOCKED`)."""
    try:
        status = cli.status()
    except (Refusal, Fault) as error:
        return failed(words.INBOX, error), None
    if not status.running:
        detail = f"the Inbox does not run (its state is {status.state})"
        return msgspec.structs.replace(words.INBOX, detail=detail), status
    detail = f"runs at {status.url}, version {status.version}"
    row = msgspec.structs.replace(words.INBOX, found=True, detail=detail, line=None)
    if status.url is not None and thread_address.blocked(status.url):
        warned = f"{detail}, an address agterm does not load"
        row = msgspec.structs.replace(row, detail=warned, without_it=words.BLOCKED)
    return row, status


def tailnet_row(status: InboxStatus | None) -> Row:
    """Whether the Inbox that runs has an address on the owner's tailnet: a warning with none,
    as a question still goes to the Inbox (criterion 10)."""
    if status is None or not status.running:
        detail = STATUS_UNREAD if status is None else NOT_RUNNING_HERE
        return msgspec.structs.replace(words.TAILNET, detail=detail, without_it=None)
    if status.tailnet_url is None:
        return msgspec.structs.replace(words.TAILNET, detail=NO_TAILNET)
    return msgspec.structs.replace(
        words.TAILNET, found=True, detail=status.tailnet_url, without_it=None
    )


def plannotator_rows(look: Look, session: str = "claude") -> tuple[Row, ...]:
    """The program, its Inbox, the tailnet address and the plugin. With no program, the
    Inbox's rows point to its row and name no fix of their own."""
    if look.which(words.PROGRAM.name) is None:
        gone = {"detail": NOT_INSTALLED, "without_it": None, "line": None}
        return (
            words.PROGRAM,
            *(
                msgspec.structs.replace(row, **gone)
                for row in (words.INBOX, words.TAILNET)
            ),
            *host_rows(look, session, running=False),
        )
    checkout = main_checkout(look.folder) or look.folder
    cli = bind(Place(checkout=checkout, home=look.home, environ=look.environ))
    inbox, status = inbox_row(cli)
    return (
        program_row(cli),
        inbox,
        tailnet_row(status),
        *host_rows(look, session, running=inbox.found),
    )


def host_rows(look: Look, session: str, *, running: bool) -> tuple[Row, ...]:
    """The Inbox's connection to the agent of the task's session: Plannotator's plugin in
    Claude Code, the Inbox's tools in Codex."""
    if session == "codex":
        return (codex.inbox(look, running=running),)
    return (plugin_row(look),)
