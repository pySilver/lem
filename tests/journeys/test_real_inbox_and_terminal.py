"""The real Plannotator and the real agterm of this Mac, as Lem reads them, each night and before a
release (rows C178, C179 and C183 of the merged list's area "11 Questions and sessions").

The Inbox is the installed `plannotator` in the case's own data folder
(`contract/plannotator_program.py`, `Program.inbox`), which the case stops: no case sends to the
owner's Inbox. The owner's answer is the two writes the Inbox's page makes when he picks a choice
and sends it (Plannotator's `packages/inbox/api.ts`, `pick` and `reply`, at the tags `v0.29.17`
and `v0.29.27`): `POST /api/inbox/messages/ID/picks` with the answer that
`packages/core/inbox-answers.ts` builds, then `POST /api/inbox/messages/ID/reply` with the
question's key and the revision the pick gave it. A run of 0.29.27 on 2026-12-10 took both with
no `Origin` header and no `serverSession`.

The terminal is the owner's own agterm, which always holds a session he looks at, so C183 does not
use the `Terminal` contract, whose terminal starts with none. `tests/conftest.py:isolate` clears
every `AGTERM_` variable and moves HOME, so the adapter calls `agtermctl` with no `--socket` and
no `--window`, and the case gives it the account's own home, where agtermctl finds agterm's
default socket (`~/Library/Application Support/agterm/agterm.sock`): the window agterm takes is
its frontmost one. The case opens one session of its own and closes only that one. It gives back
the focus only while its own session is the selected one, so a session the owner clicked during
the case stays his pick (the plan's decision 5).

A machine with no Plannotator, or no agterm that answers, fails the case with what to install or
start: never a skip.
"""

import os
import pwd
import time
from typing import TYPE_CHECKING

import httpx
import pytest

from contract.plannotator_program import Program
from contract.suites.plannotator import SessionInboxContract
from lem.adapters import terminal_agterm
from lem.app.asks.inbox_read import InboxRead, read_one
from lem.model.asks.picked import Pick
from lem.ports.place import Place
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_threads import ThreadAnswer
from lem.ports.terminal import Opening, Pane, Unreadable
from lem.records.asks import Question

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from lem.adapters.plannotator import PlannotatorCli

# The Claude Code session the shell of the case's sends names.
SESSION = "11111111-2222-4333-8444-555555555555"
THREAD = "lem export-notes"
PROMPT = "Keep the empty cell?"
OPTIONS = ("Yes", "No")
ASKED = (
    f"# The export\n\n:::question\n{PROMPT}\n\n- [ ] Yes\n- [ ] No\n\n"
    "Recommended: Yes\n:::\n"
)
# The owner's pick: not the recommended one, so a default can not pass for it.
PICKED = "No"
# The longest one write to the case's own Inbox may take, in seconds (an unmeasured estimate).
POST_WAIT = 10
# How long a session agterm made may take to show in its tree, in seconds (an unmeasured
# estimate: agterm lists it in the answer to the next read).
LISTED_WAIT = 10
AGTERM_FAULT = (
    "the owner's agterm does not answer agtermctl on this Mac ({why}): the journeys run on a Mac "
    "where agterm runs, so start agterm, or install it with its agtermctl on the PATH"
)


@pytest.fixture
def program(tmp_path: Path) -> Iterator[Program]:
    """The installed program in the case's folder; its own Inbox stops at the end."""
    installed = Program(tmp_path / "plannotator")
    yield installed
    installed.close()


class InstalledInbox(SessionInboxContract):
    """The contract's cases on an Inbox of the installed program in the case's data folder."""

    def __init__(self, installed: Program) -> None:
        self.installed = installed

    def inbox(self, folder: Path, session: str) -> PlannotatorCli:
        return self.installed.inbox(session)


def answered_in_the_inbox(installed: Program, tmp_path: Path) -> None:
    """C178: the owner picks a choice in the Inbox and sends it; Lem's adapter reads the
    question as sent, with his pick and the reply that sent it, and Lem's read gives that pick."""
    port = installed.inbox(SESSION)
    sent = port.send(Message(thread=THREAD, body=ASKED, idempotency_key="lem-c178"))
    (asked,) = sent.questions
    reply_id = owner_sends(port.status().url or "", sent.message_id, asked.key)
    thread = port.thread(sent.thread_id)
    ask = next(one for one in thread.messages if one.id == sent.message_id)
    (found,) = ask.questions
    assert (found.key, found.state, found.answer, found.sent_reply_id) == (
        asked.key,
        "sent",
        ThreadAnswer(selected=(PICKED,)),
        reply_id,
    )
    reply = next(one for one in thread.messages if one.id == reply_id)
    assert (reply.author.kind, reply.reply_to) == ("person", sent.message_id)
    question = Question(
        number=1,
        block="question",
        prompt=PROMPT,
        options=OPTIONS,
        recommended="Yes",
        key=asked.key,
    )
    assert read_one(question, ask) == InboxRead(
        picks=(Pick(number=1, picked=(PICKED,), words=PICKED, reply=reply_id),)
    )


def owner_sends(url: str, message_id: str, key: str) -> str:
    """The owner's pick of `PICKED` for the question `key` and his Send, as the Inbox's page
    posts them; the id of the reply the Send wrote."""
    base = f"{url.rstrip('/')}/api/inbox/messages/{message_id}"
    answer = {
        "v": 1,
        "key": key,
        "kind": "single",
        "prompt": PROMPT,
        "selected": [PICKED],
    }
    with httpx.Client(trust_env=False, timeout=POST_WAIT) as http:
        picked = http.post(
            f"{base}/picks",
            json={"questions": [{"key": key, "revision": 0, "answer": answer}]},
        )
        assert picked.status_code == httpx.codes.OK, picked.text
        (saved,) = picked.json()["questions"]
        sent = http.post(
            f"{base}/reply",
            json={
                "idempotency_key": "owner-send-1",
                "words": "",
                "questions": [{"key": key, "revision": saved["revision"]}],
            },
        )
    assert sent.status_code == httpx.codes.OK, sent.text
    return str(sent.json()["reply"]["id"])


def sent_twice(installed: Program, tmp_path: Path) -> None:
    """C179: two sends with one key give one message, and the key with another body is
    refused."""
    InstalledInbox(
        installed
    ).test_a_second_send_with_the_same_key_returns_the_first_message(tmp_path)


@pytest.mark.parametrize(
    "row",
    [
        pytest.param(answered_in_the_inbox, id="C178"),
        pytest.param(sent_twice, id="C179"),
    ],
)
def test_plannotator_real(
    row: Callable[[Program, Path], None], program: Program, tmp_path: Path
) -> None:
    row(program, tmp_path)


def owners_agterm(tmp_path: Path) -> terminal_agterm.AgtermTerminal:
    """The adapter as `lem` binds it, on the owner's agterm: the run's environment, with the
    account's own home, where agtermctl finds agterm's default socket."""
    home = pwd.getpwuid(os.getuid()).pw_dir
    place = Place(
        checkout=tmp_path,
        home=tmp_path / "lem-home",
        environ={**os.environ, "HOME": home},
    )
    return terminal_agterm.bind(place)


def listed(terminal: terminal_agterm.AgtermTerminal) -> tuple[Pane, ...]:
    """The sessions of the owner's agterm; the case fails as a fault of the machine when the
    list does not read."""
    found = terminal.sessions()
    if isinstance(found, Unreadable):
        pytest.fail(AGTERM_FAULT.format(why=found.why), pytrace=False)
    return found


def selected_of(panes: tuple[Pane, ...]) -> list[str]:
    """The ids of the sessions agterm marks as selected."""
    return [pane.id for pane in panes if pane.selected]


def listed_with(
    terminal: terminal_agterm.AgtermTerminal, made: str
) -> tuple[Pane, ...]:
    """The sessions once agterm's tree lists `made`, read again until it does, for
    `LISTED_WAIT` seconds at most."""
    until = time.monotonic() + LISTED_WAIT
    while True:
        panes = listed(terminal)
        if any(pane.id == made for pane in panes):
            return panes
        if time.monotonic() > until:
            pytest.fail(
                f"agterm made the session {made} and listed none in {LISTED_WAIT} s"
            )


def test_c183_a_real_open_returns_its_id_and_leaves_the_selected_session_selected(
    tmp_path: Path,
) -> None:
    terminal = owners_agterm(tmp_path)
    before = selected_of(listed(terminal))
    if len(before) != 1:
        pytest.fail(
            AGTERM_FAULT.format(
                why=f"its tree marks {len(before)} sessions as selected"
            ),
            pytrace=False,
        )
    name = f"lem-c183-{tmp_path.name}"
    made = None
    try:
        made = terminal.open(Opening(name=name, cwd=str(tmp_path), command=("cat",)))
        panes = listed_with(terminal, made)
        assert (selected_of(panes), made in selected_of(panes)) == (before, False)
    finally:
        closed_after(terminal, made, name, before[0])


def closed_after(
    terminal: terminal_agterm.AgtermTerminal, made: str | None, name: str, before: str
) -> None:
    """Close the case's own session: the one `open` gave, or, when `open` gave no id, the one
    agterm lists under the case's name. Only while that session is the selected one, select
    first the session selected before the case: a session the owner clicked stays his."""
    panes = listed(terminal)
    own = [
        pane
        for pane in panes
        if pane.id == made or (made is None and pane.name == name)
    ]
    for pane in own:
        if pane.selected:
            terminal.select(before)
        terminal.close(pane.id, when_unselected=False)
