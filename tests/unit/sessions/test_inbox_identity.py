"""Both agent hosts address only the native session that the task currently owns."""

from typing import TYPE_CHECKING

import msgspec

from fakes.records import MOMENT
from lem.addons.inbox import live, rpc
from lem.app.sessions import identity, log
from lem.app.sessions.acts import Open
from lem.model.owner.looks import Look, Session
from lem.records.sessions import SessionLine
from lem.store import sessions
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path


def test_a_codex_replacement_gets_the_inbox_reply_as_codex(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    record = made(here)
    folder = here.folder(SLUG)
    log.append(
        folder, Open(at=MOMENT, session="NEW", name=SLUG, phase="build", why="ready")
    )
    lines = [
        SessionLine(
            at=MOMENT,
            source="startup",
            claude=thread,
            transcript="/t",
            pane=pane,
            task=SLUG,
            agent=agent,
        )
        for thread, pane, agent in (
            ("original", "OLD", "claude"),
            ("replacement", "NEW", "codex"),
        )
    ]
    (folder / sessions.SESSIONS).write_bytes(
        b"\n".join(map(msgspec.json.encode, lines))
    )
    target = live.session_of(
        here, Look(record=record, session=Session(live=True, since=MOMENT))
    )
    assert target == identity.current(
        {"LEM_AGENT": "codex", "CODEX_THREAD_ID": "replacement"}
    )
    call = rpc.call("send_message", {"body": "question"}, "/repo", target)
    assert call.arguments.arguments == {
        "body": "question",
        "agent_host": "codex",
        "agent_session": "replacement",
        "agent_name": "Codex",
    }


def test_an_existing_claude_seat_keeps_its_inbox_address_and_a_board_read_only_peeks() -> (
    None
):
    target = identity.current(
        {
            "LEM_AGENT": "claude",
            "CLAUDE_CODE_SESSION_ID": "lead",
            "CODEX_THREAD_ID": "parent",
        }
    )
    call = rpc.call("send_message", {}, "/repo", target)
    assert (
        call.arguments.arguments["agent_host"],
        call.arguments.arguments["agent_session"],
    ) == ("claude-code", "lead")
    peek = rpc.call("read_thread", {}, "/repo", None)
    assert "agent_session" not in peek.arguments.arguments
    assert peek.arguments.meta["ai.plannotator/inbox-peek"] is True
