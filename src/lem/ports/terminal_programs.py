"""A program in a session's overlay, for the `Terminal` port: its open, hidden at once, with no
focus taken (`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, task 1). The program has the
overlay's terminal, so what it draws there, a bar of `OSC 9;4` too, reaches the session's row
while nobody sees the overlay; the owner opens it with agterm's own act.

The open gives one of three outcomes, kept apart because only one of them proves that nothing
started: `OpenRefused` when the program did not start (Lem's own refusal before the call, or a
call the terminal refused); `OpenUnanswered` when the call may have started it (no answer in time,
or an answer Lem cannot read), so a caller never starts the program a second time; and `Opened`.
Both of the last two are hidden at once, since the program may run in either. A hide that failed
after the open is part of the outcome (`shown`), never a reason to close the overlay or to start
the program again.

The port does not say whether the program still runs: agterm names a session's overlay by its
session, never by an id of the program, so a later program in that overlay would pass for this
one. A caller that needs to know asks the program itself.

The protocol stands beside `Terminal`, not in it: its caller binds the terminal's adapter
(`terminal_agterm`, which has the act) for this act alone, as `app/sessions/terminal_only.py`
binds the whole of it.
"""

from typing import Protocol

from lem.records.base import Tagged


class OpenRefused(Tagged, tag="refused", frozen=True, kw_only=True):
    """Nothing started: why, in Lem's words or the terminal's."""

    why: str


class OpenUnanswered(Tagged, tag="unanswered", frozen=True, kw_only=True):
    """The program may have started, and Lem cannot tell: why; `shown` holds the terminal's
    words when the hide after the open failed and the overlay may be in sight."""

    why: str
    shown: str | None = None


class Opened(Tagged, tag="opened", frozen=True, kw_only=True):
    """The program started in the overlay; `shown` holds the terminal's words when the hide
    failed and the overlay may be in sight."""

    shown: str | None = None


type Open = OpenRefused | OpenUnanswered | Opened


class TerminalPrograms(Protocol):
    """A program in a session's overlay, opened hidden: the program's words run in the folder
    `cwd`, with the terminal's own environment, not the caller's."""

    def run_hidden(self, session: str, program: tuple[str, ...], cwd: str) -> Open: ...
