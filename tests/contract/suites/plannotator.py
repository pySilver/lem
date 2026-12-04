"""The contract of the `Plannotator` port (`docs/plans/2026-12-03-plannotator-port.md`, task 2):
what every `Plannotator` gives back when the owner answers a page, what a message to a task's
thread and a card give, and what every call does when no Inbox runs.

The fake passes it (`tests/contract/test_fakes.py`). The adapter passes it in
`tests/contract/test_plannotator.py`: its pages with the installed `plannotator`, its Inbox that
runs with the stand-in program of `tests/unit/plannotator/stand_in.py` (no case sends to the
owner's Inbox, decision 6), and no Inbox with both the stand-in and the installed program.

The owner's act on a page is what the page posts to its own endpoint (Plannotator's
`packages/server/shared-handlers.ts`): `/api/approve`, `/api/feedback` with his note, and
`/api/exit` for Close. Each body is what a run of `plannotator 0.29.17` took on 2026-12-03.
"""

from typing import TYPE_CHECKING

import pytest

from lem.kernel.errors import Refusal
from lem.ports.plannotator import PageFile
from lem.ports.plannotator_cards import NewCard
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_pages import Annotated, Approved, Dismissed

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.plannotator import Page, Plannotator

type Body = dict[str, object]

# How long a case waits for a page's end after the owner's act, in seconds. The installed program
# exited 1 to 4 s after a post on 2026-12-03; the rest is room for a loaded machine (an
# unmeasured estimate).
END_WAIT = 20
# How long a case looks at a page nobody answered: a page never ends by itself, so any wait
# holds; one second keeps the case short.
NO_END_WAIT = 1
CRITERIA = "# Criteria\n\n1. A page starts with sharing off.\n"
NOTE = "Make the second criterion testable."
THREAD = "lem plannotator-port"


class PagesContract:
    """What every `Plannotator` gives back when the owner answers a page: a typed record, and
    nothing while he has not answered (criterion 8)."""

    def plannotator(self, folder: Path) -> Plannotator:
        """A port that opens real pages, or keeps them, in `folder`."""
        raise NotImplementedError

    def post(self, page: Page, endpoint: str, body: Body | None) -> None:
        """The owner's act on `page`: what the page posts to `endpoint`, with `body`."""
        raise NotImplementedError

    def where(self, folder: Path, name: str) -> PageFile:
        """The task's folder of pages, outside any repository, and the page's name."""
        return PageFile(folder=str(folder / "task" / "pages"), name=name)

    def test_the_owner_s_approve_is_read_as_approved(self, tmp_path: Path) -> None:
        port = self.plannotator(tmp_path)
        page = port.annotate(
            self.where(tmp_path, "criteria"), CRITERIA, tailscale=False
        )
        self.post(page, "/api/approve", {})
        assert port.annotated(page, END_WAIT) == Approved()

    def test_the_owner_s_note_is_read_as_annotated_with_his_note(
        self, tmp_path: Path
    ) -> None:
        port = self.plannotator(tmp_path)
        page = port.annotate(
            self.where(tmp_path, "criteria"), CRITERIA, tailscale=False
        )
        self.post(page, "/api/feedback", {"feedback": NOTE, "annotations": []})
        assert port.annotated(page, END_WAIT) == Annotated(feedback=NOTE)

    def test_a_page_the_owner_closes_is_read_as_dismissed(self, tmp_path: Path) -> None:
        port = self.plannotator(tmp_path)
        page = port.annotate(
            self.where(tmp_path, "criteria"), CRITERIA, tailscale=False
        )
        self.post(page, "/api/exit", None)
        assert port.annotated(page, END_WAIT) == Dismissed()

    def test_a_page_the_owner_has_not_answered_has_no_end(self, tmp_path: Path) -> None:
        port = self.plannotator(tmp_path)
        page = port.annotate(
            self.where(tmp_path, "criteria"), CRITERIA, tailscale=False
        )
        assert port.annotated(page, NO_END_WAIT) is None
        port.stop(page)


class InboxContract:
    """What every `Plannotator` gives for a message to a task's thread and a card, while the
    Inbox runs and its Board is on (criterion 10)."""

    def inbox(self, folder: Path) -> Plannotator:
        """A port whose Inbox runs and whose Board is on."""
        raise NotImplementedError

    def delivered(self) -> list[Body]:
        """What the Inbox got for each message, in order: the JSON of `send_message`."""
        raise NotImplementedError

    def test_a_message_to_a_task_s_thread_gives_its_ids_and_names_the_thread(
        self, tmp_path: Path
    ) -> None:
        port = self.inbox(tmp_path)
        sent = port.send(Message(thread=THREAD, body="Which one?"))
        assert sent.message_id
        assert sent.thread_id
        (got,) = self.delivered()
        # The thread's name, never a message id: the real Inbox starts a new thread for a
        # message with no `thread`, and refuses an id there (`inbox-mcp.ts`,
        # `refuseIdShapedThread`).
        assert got["thread"] == THREAD
        assert got.get("reply_to") is None

    def test_a_reply_names_its_thread_and_the_message_it_answers(
        self, tmp_path: Path
    ) -> None:
        port = self.inbox(tmp_path)
        asked = port.send(Message(thread=THREAD, body="Which one?"))
        port.send(Message(thread=THREAD, body="B it is.", reply_to=asked.message_id))
        reply = self.delivered()[1]
        assert (reply["thread"], reply["reply_to"]) == (THREAD, asked.message_id)

    def test_a_card_made_for_a_task_gives_its_id_and_column(
        self, tmp_path: Path
    ) -> None:
        port = self.inbox(tmp_path)
        card = port.create(
            NewCard(title="Plannotator port", column="in_progress", say="building")
        )
        assert card.id
        assert (card.title, card.column) == ("Plannotator port", "in_progress")


class NoInboxContract:
    """What every call of the Inbox and the Board does when no Inbox runs: a refusal that names
    the Inbox, never an empty receipt, and nothing that could start an Inbox the owner stopped
    (criterion 10, decision 1)."""

    def stopped(self, folder: Path) -> Plannotator:
        """A port whose Inbox does not run."""
        raise NotImplementedError

    def reached(self) -> list[str]:
        """What reached the Inbox or the Board beyond a read of its status."""
        raise NotImplementedError

    def test_a_call_when_no_inbox_runs_is_a_refusal_that_names_the_inbox(
        self, tmp_path: Path
    ) -> None:
        port = self.stopped(tmp_path)
        calls: tuple[Callable[[], object], ...] = (
            lambda: port.send(Message(thread=THREAD, body="Which one?")),
            lambda: port.thread("msg_0"),
            lambda: port.create(NewCard(title="Plannotator port")),
            lambda: port.move("crd_1", "done", None),
            lambda: port.say("crd_1", "waits for the owner"),
            port.cards,
            port.capabilities,
        )
        for asked in calls:
            with pytest.raises(Refusal) as refused:
                asked()
            assert refused.value.code == "plannotator-no-inbox"
            assert "Plannotator Inbox does not run" in refused.value.why
            assert "plannotator inbox --open" in refused.value.fix
        assert self.reached() == []
        assert not port.status().running
