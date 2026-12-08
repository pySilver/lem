"""`lem session talk`: the owner's turns and the agent's, copied word for word from the session's
own transcript into the task's talk.md, less another topic."""

import json
from typing import TYPE_CHECKING

import pytest

from lem.adapters import claude_talk, claude_talk_turns
from lem.app.sessions import talking
from lem.kernel.errors import Refusal
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path


def owner(text: object, at: str, **more: object) -> dict[str, object]:
    """A prompt the owner typed."""
    record = {"type": "user", "timestamp": at, "origin": {"kind": "human"}}
    return {**record, "message": {"content": text}, **more}


def agent(text: str, at: str) -> dict[str, object]:
    """The agent's reply, with a tool's call that is no words."""
    parts = [{"type": "text", "text": text}, {"type": "tool_use", "name": "Bash"}]
    return {"type": "assistant", "timestamp": at, "message": {"content": parts}}


TALK: tuple[object, ...] = (
    owner("an old topic", "2026-11-25T09:00:00Z"),
    agent("an old answer", "2026-11-25T09:00:05Z"),
    owner(
        "<command-message>lem</command-message><command-name>/lem:lem</command-name>"
        "<command-args>add a gift note</command-args>",
        "2026-11-25T10:00:00Z",
    ),
    owner("the skill's text", "2026-11-25T10:00:01Z", isMeta=True),
    agent("Which page?", "2026-11-25T10:00:10Z"),
    {"type": "user", "message": {"content": [{"type": "tool_result"}]}},
    agent("The checkout page, I think.", "2026-11-25T10:00:20Z"),
    owner("by the way, the build is slow", "2026-11-25T10:01:00Z"),
    agent("It is the cache.", "2026-11-25T10:01:10Z"),
    {
        "type": "user",
        "origin": {"kind": "task-notification"},
        "message": {"content": "x"},
    },
    owner("the checkout page", "2026-11-25T10:02:00Z"),
    {
        "type": "assistant",
        "isSidechain": True,
        "message": {"content": [{"type": "text", "text": "sub"}]},
    },
)


def transcript(home: Path, records: tuple[object, ...]) -> dict[str, str]:
    """A transcript of the session `c1` under Claude Code's folder `home`, and the
    environment that names it."""
    path = home / "projects" / "repo" / "c1.jsonl"
    path.parent.mkdir(parents=True)
    path.write_text("".join(f"{json.dumps(one)}\n" for one in records) + "not json\n")
    return {
        "CLAUDE_CONFIG_DIR": str(home),
        "CLAUDE_CODE_SESSION_ID": "c1",
        "HOME": "/x",
    }


def test_the_talk_is_copied_from_the_owners_turn_less_another_topic(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path / "repo")
    made(here)
    environ = transcript(tmp_path / "claude", TALK)
    turns = claude_talk_turns.turns(claude_talk.own_transcript(environ))
    got = talking.copied(here, SLUG, turns, ("add a gift", ("by the way",)))
    assert (got.turns, got.owner_turns, got.lem_turns) == (3, 2, 1)
    assert [(one.words, one.lem_turns) for one in got.left_out] == [
        ("by the way, the build is slow", 1)
    ]
    text = (here.folder(SLUG) / "talk.md").read_text()
    assert "/lem add a gift note" in text
    assert "Which page?\n\nThe checkout page, I think." in text
    assert "the skill's text" not in text
    assert "an old topic" not in text
    assert "sub" not in text.split("## ")[-1]


def test_a_start_or_a_leave_no_turn_of_his_has_is_refused(tmp_path: Path) -> None:
    here = here_of(tmp_path / "repo")
    made(here)
    environ = transcript(tmp_path / "claude", TALK)
    turns = claude_talk_turns.turns(claude_talk.own_transcript(environ))
    for asked in (("never said", ()), ("add a gift", ("never said",)), ("", ())):
        with pytest.raises(Refusal):
            talking.copied(here, SLUG, turns, asked)


def queued(text: str, at: str, kind: str = "human") -> dict[str, object]:
    """A message sent while the agent's turn ran, as Claude Code 2.1.336 writes it: an
    `attachment` record, and no `user` record (read in the owner's transcripts, 2026-12-08)."""
    said = {
        "type": "queued_command",
        "prompt": text,
        "source_uuid": "7ea987ee-f56e-4cd8-8bc6-df07c6dee2e3",
        "delivery_id": "c2bc2b0f-6a21-4469-b6d1-8d100149c80e",
        "commandMode": "prompt",
        "origin": {"kind": kind},
        "timestamp": at,
    }
    return {"type": "attachment", "timestamp": at, "attachment": said}


def test_a_message_the_owner_sent_while_the_agent_worked_is_copied_in_its_place(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path / "repo")
    made(here)
    records = (
        owner("the page does not load", "2026-12-04T17:44:06Z"),
        agent("The address does not help.", "2026-12-04T17:45:26Z"),
        queued("not loaded again. use tailscale", "2026-12-04T17:45:28Z"),
        queued("a task finished", "2026-12-04T17:45:29Z", kind="task-notification"),
        agent("I open the task.", "2026-12-04T17:47:26Z"),
    )
    environ = transcript(tmp_path / "claude", records)
    turns = claude_talk_turns.turns(claude_talk.own_transcript(environ))
    assert [(one.who, one.text) for one in turns] == [
        ("owner", "the page does not load"),
        ("lem", "The address does not help."),
        ("owner", "not loaded again. use tailscale"),
        ("lem", "I open the task."),
    ]
    talking.copied(here, SLUG, turns, ("the page", ()))
    text = (here.folder(SLUG) / "talk.md").read_text()
    assert text.count("not loaded again. use tailscale") == 1


def test_two_messages_sent_during_one_turn_are_two_turns_in_their_order(
    tmp_path: Path,
) -> None:
    records = (
        owner("fix the page", "2026-12-04T17:44:06Z"),
        agent("I read the page.", "2026-12-04T17:45:26Z"),
        queued("the header first", "2026-12-04T17:45:28Z"),
        queued("then the footer", "2026-12-04T17:45:30Z"),
        {"type": "queue-operation", "operation": "enqueue", "content": "not yet got"},
        agent("The header is fixed.", "2026-12-04T17:47:26Z"),
    )
    environ = transcript(tmp_path / "claude", records)
    turns = claude_talk_turns.turns(claude_talk.own_transcript(environ))
    assert [(one.who, one.text) for one in turns] == [
        ("owner", "fix the page"),
        ("lem", "I read the page."),
        ("owner", "the header first"),
        ("owner", "then the footer"),
        ("lem", "The header is fixed."),
    ]


def test_a_transcript_of_another_form_or_no_session_is_refused(tmp_path: Path) -> None:
    environ = transcript(
        tmp_path / "claude", ({"type": "user", "message": {"content": "x"}},)
    )
    with pytest.raises(Refusal, match="no prompt's origin"):
        claude_talk_turns.turns(claude_talk.own_transcript(environ))
    with pytest.raises(Refusal) as none:
        claude_talk.own_transcript({"HOME": str(tmp_path)})
    assert none.value.code == "no-claude-session"
