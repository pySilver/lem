"""The fakes of the terminal and the ports to the outside against their contracts."""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from contract.suites.outside import (
    HarnessContract,
    JudgeContract,
    TrackerContract,
)
from contract.suites.plannotator import (
    Body,
    InboxContract,
    NoInboxContract,
    PagesContract,
)
from contract.suites.terminal import TerminalContract
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.plannotator import FakePlannotator
from fakes.terminal import FakeTerminal
from lem.ports.plannotator_facts import FactsGiven
from lem.ports.plannotator_interview import Interviewed
from lem.ports.plannotator_pages import Annotated, Approved, Dismissed
from lem.ports.terminal import Unreadable
from lem.ports.tracker import TicketView

if TYPE_CHECKING:
    from lem.ports.plannotator import Page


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


class TestFakePlannotatorPages(PagesContract):
    def plannotator(self, folder: Path) -> FakePlannotator:
        self.fake = FakePlannotator()
        return self.fake

    def post(self, page: Page, endpoint: str, body: Body | None) -> None:
        """The end the owner's act gives, set for the page's name."""
        name = Path(page.document).stem
        given = body or {}
        if endpoint == "/api/goal-setup/submit" and page.kind == "interview":
            self.fake.interview_ends[name] = msgspec.convert(
                {"result": given}, Interviewed
            )
        elif endpoint == "/api/goal-setup/submit":
            self.fake.facts_ends[name] = msgspec.convert({"result": given}, FactsGiven)
        elif endpoint == "/api/approve":
            self.fake.annotate_ends[name] = Approved()
        elif endpoint == "/api/feedback":
            self.fake.annotate_ends[name] = Annotated(feedback=str(given["feedback"]))
        else:
            self.fake.annotate_ends[name] = Dismissed()


class TestFakePlannotatorInbox(InboxContract):
    def inbox(self, folder: Path) -> FakePlannotator:
        self.fake = FakePlannotator()
        return self.fake

    def delivered(self) -> list[Body]:
        return [msgspec.to_builtins(message) for _sent, message in self.fake.messages]


class TestFakePlannotatorWithNoInbox(NoInboxContract):
    def stopped(self, folder: Path) -> FakePlannotator:
        self.fake = FakePlannotator(inbox_runs=False)
        return self.fake

    def reached(self) -> list[str]:
        sent = [message.body for _sent, message in self.fake.messages]
        return [*sent, *self.fake.board]


def test_an_unreadable_terminal_is_told_from_an_empty_one() -> None:
    assert FakeTerminal().sessions() == ()
    assert FakeTerminal(unreadable="agterm did not answer").sessions() == Unreadable(
        why="agterm did not answer"
    )
