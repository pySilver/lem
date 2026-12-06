"""A terminal that does not take the line for some sessions, as an agterm that gives no answer to
`msg send`, or that gives no look at its sessions
(`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 3): the fault the adapter
raises, `Unanswered`, or the list it cannot read, `Unreadable`, while the returned set holds it; a
test empties the set to let the lines or the looks through again."""

from typing import TYPE_CHECKING, Literal

from lem.ports.faults import Unanswered
from lem.ports.terminal import Unreadable

if TYPE_CHECKING:
    import pytest

    from lem.ports.terminal import Foreground, Pane
    from unit.sessions.terminal import LookingTerminal

# How agterm gives no look at its sessions: no list of them, or no answer to the read of the
# programs in their panes.
type Blind = Literal["no list", "no answer"]


def deafened(
    terminal: LookingTerminal, monkeypatch: pytest.MonkeyPatch, *sessions: str
) -> set[str]:
    """Make `terminal` refuse each line to the sessions of the returned set."""
    deaf = set(sessions)
    tell = terminal.tell

    def refused(session: str, line: str) -> None:
        if session in deaf:
            raise Unanswered("agtermctl", f"msg send to {session}:left got no answer")
        tell(session, line)

    monkeypatch.setattr(terminal, "tell", refused)
    return deaf


def unseen(
    terminal: LookingTerminal, monkeypatch: pytest.MonkeyPatch, how: Blind
) -> set[Blind]:
    """Make `terminal` give no look at its sessions, in the way `how`, while the returned set
    holds it."""
    blind = {how}
    sessions = terminal.sessions
    foregrounds = terminal.foregrounds

    def listed() -> tuple[Pane, ...] | Unreadable:
        if "no list" in blind:
            return Unreadable(why="agtermctl list got no answer")
        return sessions()

    def grounds() -> dict[str, Foreground]:
        if "no answer" in blind:
            raise Unanswered("agtermctl", "the read of the panes got no answer")
        return foregrounds()

    monkeypatch.setattr(terminal, "sessions", listed)
    monkeypatch.setattr(terminal, "foregrounds", grounds)
    return blind
