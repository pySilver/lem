"""Both agent hosts address only the native session that the task currently owns."""

import json
import sys
from typing import TYPE_CHECKING

import msgspec

from fakes.records import MOMENT
from lem.adapters import plannotator_inbox
from lem.addons.inbox import live, rpc
from lem.app.sessions import identity, log
from lem.app.sessions.acts import Open
from lem.cli import lazy
from lem.model.asks import kept
from lem.model.owner.looks import Look, Session
from lem.records.asks import Sender
from lem.records.sessions import SessionLine
from lem.store import sessions
from unit.asks import world as asks_world
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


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


# A `plannotator` on the PATH that answers as an Inbox that runs: it writes down each
# `inbox call send_message -` with the variables that name its caller (Plannotator reads the
# caller's session from them, `plannotator_inbox.CALLER`) and the JSON it was given, and gives
# one key for each question block of the message.
FAKE_PLANNOTATOR = """
import json, os, re, sys
args = sys.argv[1:]
if args == ["inbox", "status", "--json"]:
    print(json.dumps({"state": "running", "running": True, "url": "http://localhost:4600",
                      "tailnet_url": None, "version": "0.29.23"}))
    sys.exit(0)
if args == ["inbox", "call", "send_message", "-"]:
    given = json.load(sys.stdin)
    named = {name: os.environ[name] for name in NAMES if name in os.environ}
    with open(os.environ["FAKE_PLANNOTATOR_CALLS"], "a") as stream:
        stream.write(json.dumps({"caller": named, "given": given}) + "\\n")
    blocks = re.findall(r"^:::question", given["body"], re.MULTILINE)
    print(json.dumps({"message_id": "msg_1", "thread_id": "thr_1", "new_thread": True,
                      "url": "http://localhost:4600/t/thr_1", "replayed": False,
                      "questions": [{"key": f"q-{n}", "prompt": "?"}
                                    for n in range(1, len(blocks) + 1)]}))
    sys.exit(0)
sys.exit(1)
"""
CODEX_LEAD = "019b0d1e-5a00-7d81-b2f6-0000000000a1"


def test_a_codex_leads_question_goes_out_from_its_thread_and_its_reply_owes_no_wake(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = asks_world.workspace(tmp_path / "shop")
    asks_world.inbox_task(checkout)
    program = tmp_path / "bin" / "plannotator"
    program.parent.mkdir()
    names = sorted({*plannotator_inbox.CALLER, "CLAUDE_CODE_SESSION_ID", "LEM_AGENT"})
    program.write_text(
        f"#!{sys.executable} -I\nNAMES = {names!r}\n{FAKE_PLANNOTATOR}",
        encoding="utf-8",
    )
    program.chmod(0o755)
    calls = tmp_path / "calls.jsonl"
    for name in names:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("PATH", f"{program.parent}:/usr/bin:/bin")
    monkeypatch.setenv("FAKE_PLANNOTATOR_CALLS", str(calls))
    # the shell of the Codex lead: its hook's agent, and the thread Codex names in each command
    monkeypatch.setenv("LEM_AGENT", "codex")
    monkeypatch.setenv("CODEX_THREAD_ID", CODEX_LEAD)
    path = asks_world.ask_file(tmp_path / "session", asks_world.LINE_ASK)
    argv = ["--repo", str(checkout), "ask", "put", asks_world.SLUG, "--file", str(path)]
    assert lazy.main(argv) == 0
    (call,) = map(json.loads, calls.read_text(encoding="utf-8").splitlines())
    ask = asks_world.ask_of(checkout)
    # Plannotator files the question under the Codex thread, and brings the reply there
    assert call["caller"] == {"CODEX_THREAD_ID": CODEX_LEAD, "LEM_AGENT": "codex"}
    assert call["given"]["thread"] == ask.thread
    assert ask.receipt is not None
    assert ask.receipt.sender == Sender(by="session", claude=f"codex:{CODEX_LEAD}")
    # the server reads the task's live session as that same Codex thread, so it owes the ask
    # no wake of its own: the reply reaches the thread that asked
    here = here_of(checkout)
    (here.folder(asks_world.SLUG) / sessions.SESSIONS).write_bytes(
        msgspec.json.encode(
            SessionLine(
                at=MOMENT,
                source="startup",
                claude=CODEX_LEAD,
                transcript="/rollout.jsonl",
                pane="P1",
                task=asks_world.SLUG,
                agent="codex",
            )
        )
    )
    look = Look(
        record=asks_world.read(checkout), session=Session(live=True, since=MOMENT)
    )
    named = live.session_of(here, look)
    assert named == f"codex:{CODEX_LEAD}"
    assert kept.sent_by(ask, named)
