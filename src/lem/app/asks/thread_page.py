"""A talk's page at the Mac: the task's Inbox thread alone in the session's overlay. Require a
receipt and each question's key so the answers bind. Use the Inbox URL here and the tailnet URL
when another Mac presents the session. The process is `lem ask page` itself, which keeps the
Stop hook's mark (`hooks/page_mark.py`).

If the page cannot show, give the cause and the thread's link. Outside agterm refuse with that
link. Each of these lines says that the owner answers in the thread or types his answer in the
session, but for a version of the mockup, which he answers only on its card there
(`model/asks/mockup_end.py`).
"""

import os
from dataclasses import dataclass
from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.asks import send, taking
from lem.app.asks.page_shown import Shown
from lem.app.asks.page_where import where_of
from lem.hooks import page_mark
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import mockup_end, page_end, page_open, thread_address
from lem.ports.faults import Unanswered
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.at_mac import Mac
    from lem.app.asks.page_where import Where
    from lem.ports.plannotator_inbox import InboxStatus
    from lem.records.ask_steps import Page
    from lem.records.asks import Ask, Receipt

CODE = "thread-not-shown"
# Where the owner answers a thread's questions: there, or typed in the session; a version of the
# mockup only on its card there.
ANSWERS = MappingProxyType(
    {
        False: "the owner answers there, or types his answer in the session",
        True: "the owner answers there, only on the version's card",
    }
)
# The ask whose thread a page shows: its id, the thread's link, and whether it shows a version of
# the mockup.
type Asked = tuple[str, str, bool]


@dataclass(frozen=True, kw_only=True, slots=True)
class Thread:
    """A thread's page written into its ask: the ask's id, the page's record, the address it
    opens, the thread's link in the Inbox, and whether the ask shows a version of the mockup."""

    ask: str
    page: Page
    address: str
    link: str
    version: bool = False

    def key(self) -> str:
        """The page as `ASK/N`: its ask's id and its number in it."""
        number = self.page.number
        return f"{self.ask}/{number}"

    def asked(self) -> Asked:
        """The ask whose thread the page shows, as `not_shown` takes it."""
        return self.ask, self.link, self.version


def link_of(ask: Ask) -> str:
    """The link of the ask's thread in the owner's Inbox, or its name while it has no
    receipt."""
    return ask.receipt.url if ask.receipt else f"the thread {ask.thread}"


def not_shown(slug: str, asked: Asked, why: str, then: str = "") -> Refusal:
    """The one line of a thread's page that did not open over the session: why, the thread's
    link, where the owner answers, and `lem doctor`; `asked` is the ask's id, the thread's link
    and whether it shows a version of the mockup, and `then` what the session runs after, when
    there is something."""
    ask_id, link, version = asked
    return Refusal(
        CODE,
        f"the thread of the ask {ask_id} of {slug} did not open over the session: {why}. Its "
        f"questions still wait in the thread ({link}), and nothing was sent again",
        f"say in one line that the page did not open, why, and the thread's link {link}: "
        f"{ANSWERS[version]}; lem doctor shows what to set right{then}",
    )


def outside(folder: Path, slug: str, ask_id: str) -> Refusal | None:
    """The refusal of a talk's page whose command runs in no agterm session: the thread's link,
    where the owner answers, only on its card for a version of the mockup; None for any other
    ask, which keeps the refusal of today."""
    record = tasks.read(where_of(folder, slug).state, slug)
    asks = {one.id: one for one in record.task.asks}
    ask = asks.get(ask_id)
    if ask is None or not ask.at_mac:
        return None
    link = link_of(ask)
    return Refusal(
        "no-agterm-session",
        f"lem ask page shows the thread of the ask {ask.id} of {slug} over the task's session "
        f"in agterm, and this command runs in no agterm session; its questions wait in the "
        f"thread ({link})",
        f"say in one line the thread's link {link}: {answered_at(ask, slug)}",
    )


def answered_at(ask: Ask, slug: str) -> str:
    """Where the owner answers the thread of `ask` of the task `slug`: there, or typed in the
    session, with the line that records his words; a version of the mockup only on its card
    there."""
    if mockup_end.is_version(ask):
        return ANSWERS[True]
    return (
        f"{ANSWERS[False]}, which lem ask took {slug} --typed WORDS --question {ask.id}/N "
        "records"
    )


def ready(ask: Ask, slug: str) -> Receipt:
    """The receipt of the ask's message; refused for an ask the Inbox did not take, or whose
    answers there Lem cannot bind to its questions."""
    if ask.receipt is None:
        raise Refusal(
            "ask-unsent",
            f"the ask {ask.id} of {slug} has no receipt of the owner's Inbox: it waits on "
            "record for its send, so its thread has no page to show",
            f"lem ask show {slug} sends it again; then lem ask page {slug} {ask.id}",
        )
    if any(one.key is None for one in ask.questions):
        raise Refusal(
            "ask-keys",
            f"the owner's Inbox read another number of questions in the message of the ask "
            f"{ask.id} of {slug} than it holds, so Lem cannot bind his answers there to its "
            "questions, and shows no page of its thread",
            send.keys_differ(ask, slug, len(ask.questions)).fix,
        )
    return ask.receipt


def unshown(status: InboxStatus, base: str | None, *, presented: bool) -> str | None:
    """Why the Inbox gives no address to open: it does not run, or it has none for the Mac
    the page opens on; None when it gives one."""
    if not status.running:
        return f"the Plannotator Inbox does not run (its state is {status.state})"
    if base is not None:
        return None
    if presented:
        return "another Mac presents the session, and the Inbox has no address on the tailnet"
    return "the Plannotator Inbox gives no address"


def address(slug: str, ask: Ask, status: InboxStatus, *, presented: bool) -> str:
    """The address of the ask's thread alone: at the Inbox's address on this Mac, or on the
    tailnet for a session another Mac presents; the line of `not_shown` when it has none, or
    one agterm does not load."""
    receipt = ready(ask, slug)
    base = status.tailnet_url if presented else status.url
    why = unshown(status, base, presented=presented)
    if why is None and base is not None:
        shown = thread_address.address_of(base, receipt.thread_id)
        if not thread_address.blocked(shown):
            return shown
        why = (
            f"the Inbox's address is {base}, and agterm loads plain http only from "
            "localhost, a .local host or an IP address"
        )
    asked = (ask.id, receipt.url, mockup_end.is_version(ask))
    raise not_shown(slug, asked, why or "")


def started(where: Where, ask: Ask, mac: Mac, *, again: bool) -> Thread:
    """The thread's page of `ask` written into it, at its address; `again` is the owner's word
    to open it again."""
    presented = mac.terminal.presented(mac.session)
    shown = address(where.slug, ask, mac.plannotator.status(), presented=presented)
    ran = (ask.path, shown, os.getpid())
    page = page_open.made(ask, ran, clock.now())
    step = partial(page_open.recorded, page, (where.slug, again))
    taking.wrote(where.state, where.slug, ask.id, step)
    return Thread(
        ask=ask.id,
        page=page,
        address=shown,
        link=link_of(ask),
        version=mockup_end.is_version(ask),
    )


def stopped(where: Where, thread: Thread) -> None:
    """Write the thread's page's end as Lem's stop."""
    step = partial(page_end.ending, thread.page.number, "stopped", clock.now())
    taking.wrote(where.state, where.slug, thread.ask, step)


def shown(where: Where, thread: Thread, mac: Mac) -> Shown:
    """Show the thread over the session with no focus taken; an overlay agterm does not open
    ends the page as Lem's stop, with the line of `not_shown`."""
    try:
        overlay = mac.terminal.overlay(mac.session, thread.address)
    except Unanswered as unanswered:
        stopped(where, thread)
        then = f"; once the session's overlay is free, lem ask page {where.slug} {thread.ask}"
        why = f"agterm did not open it ({unanswered.said})"
        raise not_shown(where.slug, thread.asked(), why, then) from unanswered
    return Shown(overlay=overlay, marker=page_mark.path(mac.temporary, mac.session))


def marked(shown_page: Shown, thread: Thread, mac: Mac) -> None:
    """Mark the session as waiting for the owner, and write the page's file for the Stop hook
    with this command's process."""
    mac.terminal.mark(mac.session, "waiting")
    if shown_page.marker is not None:
        page_mark.write(shown_page.marker, thread.page.pid, thread.key())
