"""The fakes of the terminal and the ports to the outside against their contracts."""

from typing import TYPE_CHECKING

from contract.suites.outside import (
    HarnessContract,
    JudgeContract,
    TrackerContract,
)
from contract.suites.terminal import TerminalContract
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.terminal import FakeTerminal
from lem.ports.terminal import Unreadable
from lem.ports.tracker import TicketView

if TYPE_CHECKING:
    from pathlib import Path


class TestFakeTerminal(TerminalContract):
    def terminal(self, folder: Path) -> FakeTerminal:
        return FakeTerminal()


class TestFakeHarness(HarnessContract):
    def harness(self) -> FakeHarness:
        return FakeHarness()


class TestFakeTracker(TrackerContract):
    def tracker(self) -> tuple[FakeTracker, str]:
        ticket = TicketView(
            id="MBZ-12", title="Fix the login", body="", state="open", url="u"
        )
        return FakeTracker(tickets={"MBZ-12": ticket}), "MBZ-12"


class TestFakeJudge(JudgeContract):
    def judge(self) -> FakeJudge:
        return FakeJudge(over={"The login drops the session": 0.8})


class TestFakeJudgeWithNoKey(JudgeContract):
    def judge(self) -> FakeJudge:
        return FakeJudge(key=False)


def test_an_unreadable_terminal_is_told_from_an_empty_one() -> None:
    assert FakeTerminal().sessions() == ()
    assert FakeTerminal(unreadable="agterm did not answer").sessions() == Unreadable(
        why="agterm did not answer"
    )
