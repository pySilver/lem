"""What a page of an ask at the Mac needs, bound for the command's environment: Plannotator, the
terminal, the agterm session the command runs in, which is the task's session the page is shown
over, the system's temporary folder, which the Stop hook reads too, and the pause between two
looks of a thread's page (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the
Mac").

A command that runs in no agterm session shows no page: the session says the questions of an
ask of Lem 0.4.27 in its terminal instead, and takes the owner's words with `lem ask took
--typed`; for a talk's page, which waits in the task's Inbox thread, the refusal the command
passes (`away`) gives the thread's link instead (`thread_page.outside`).
"""

import time
from dataclasses import dataclass
from tempfile import gettempdir
from typing import TYPE_CHECKING, cast

from lem.app import wiring
from lem.app.asks import inbox
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from lem.ports.plannotator import Plannotator
    from lem.ports.terminal import Terminal

TERMINAL = "lem.adapters.terminal_agterm"


@dataclass(frozen=True, kw_only=True, slots=True)
class Mac:
    """Plannotator, the terminal, the agterm session a page is shown over, the system's
    temporary folder, and the pause between two looks of a thread's page."""

    plannotator: Plannotator
    terminal: Terminal
    session: str
    temporary: str
    pause: Callable[[float], None] = time.sleep


def bound(folder: Path, environ: Mapping[str, str], away: Refusal | None = None) -> Mac:
    """The Mac of the command that runs in the workspace `folder` is in, with `environ`;
    `away` is the refusal of a command that runs in no agterm session, when its ask has one of
    its own."""
    place = inbox.place_of(folder, environ)
    terminal = cast("Terminal", wiring.adapter(TERMINAL, place))
    session = terminal.here()
    if session is None and away is not None:
        raise away
    if session is None:
        raise Refusal(
            "no-agterm-session",
            "lem ask page shows the page over the task's session in agterm, and this command "
            "runs in no agterm session",
            "run it from the task's session; at another terminal, say its questions there and "
            "take the owner's words with lem ask took SLUG --typed WORDS --question ASK/N",
        )
    return Mac(
        plannotator=inbox.bound(folder, environ),
        terminal=terminal,
        session=session,
        temporary=gettempdir(),
    )
