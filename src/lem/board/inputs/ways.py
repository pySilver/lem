"""Where the owner answers, as the page shows it: the act the board takes on a task (`Go`, a
click that goes to the task's session at the Mac, opened first when none carries it), a line he
could type in a session, and a line of where he answers."""

from typing import Literal

from lem.board.inputs.parts import Input, Link
from lem.board.inputs.text import Href, Inline, Plain


class Go(Input, frozen=True, kw_only=True):
    """A click that goes to the task's session: the address it posts to (the task's own
    `/session`, or on a page a joined board relays, that machine's session), and its words
    (`Open the session`, or through the tailnet door `Open a session at the Mac`)."""

    to: Href
    label: Plain


class Typed(Input, frozen=True, kw_only=True):
    """A line the owner can type in any session instead (`/lem drop SLUG`), and what it does."""

    command: Plain
    does: Plain


class Way(Input, frozen=True, kw_only=True):
    """One line of where the owner answers, beside the task's session: its words, a link (the
    Inbox's thread), and the lines he could type. The click to the session is the header's
    (`HeadActs`), so a way carries no act of its own and repeats none."""

    said: Inline
    link: Link | None = None
    typed: tuple[Typed, ...] = ()
    kind: Literal["session", "inbox", "owner"] = "session"
