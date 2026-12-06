"""A terminal that does not take the line for some sessions, as an agterm that gives no answer to
`msg send` (`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 3): the fault the
adapter raises, `Unanswered`, for each session the returned set holds; a test empties the set to
let the lines through again."""

from typing import TYPE_CHECKING

from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    import pytest

    from unit.sessions.terminal import LookingTerminal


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
