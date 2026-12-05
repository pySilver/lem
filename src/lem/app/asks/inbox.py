"""The Plannotator Inbox of an ask's command: the port bound for the workspace's main checkout and
the command's environment, and the one check before a send that it runs.

An ask whose place is the Inbox goes only to the Inbox of this Mac, and nothing moves it to a
page or a line (`model/asks/place.py`): with no Inbox that runs the command is refused with the
fix of `lem doctor`, whose row of the Inbox says how the owner starts it. An ask of a talk waits
in the task's session and needs no Inbox. An Inbox with no tailnet address takes the
ask all the same; `lem doctor` warns that the owner's phone cannot reach it.

The send names no session (`plannotator inbox call send_message -` with no `--session`), so the
Inbox files the message under the session the shell names: the Claude Code session whose Bash
tool runs `lem`, by `PLANNOTATOR_SESSION_TAG`, which Plannotator's plugin sets in each process
that session starts (Plannotator's `apps/hook/server/inbox-call-command.ts`, `inboxCallerOf`, at
the tag `v0.29.17`).
"""

from typing import TYPE_CHECKING, cast

from lem.app import wiring
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.ports.place import Place
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.plannotator import Inbox, Plannotator

ADAPTER = "lem.adapters.plannotator"
NO_INBOX = "plannotator-no-inbox"
DOCTOR = (
    "run lem doctor: its row of the Plannotator Inbox says how the owner starts it; then run "
    "this again"
)


def place_of(folder: Path, environ: Mapping[str, str]) -> Place:
    """The place of a command that runs in the workspace `folder` is in: its main checkout,
    Lem's home folder, and the command's environment."""
    checkout = places.workspace(folder).checkout
    return Place(checkout=checkout, home=paths.home(environ), environ=environ)


def bound(folder: Path, environ: Mapping[str, str]) -> Plannotator:
    """Plannotator for the main checkout of the workspace `folder` is in, with the command's
    environment, which names the session of its shell: its Inbox, and the pages an answer
    stops."""
    return cast("Plannotator", wiring.adapter(ADAPTER, place_of(folder, environ)))


def running(inbox: Inbox) -> None:
    """Refuse when the Inbox does not run: the owner's question has no other place."""
    status = inbox.status()
    if status.running:
        return
    raise Refusal(
        NO_INBOX,
        f"the Plannotator Inbox does not run (its state is {status.state}), and this question "
        "of Lem's goes to the owner there alone",
        DOCTOR,
    )
