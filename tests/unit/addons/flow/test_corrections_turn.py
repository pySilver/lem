"""The correction worker drops a prompt that no person typed before Jev, by the session's
transcript (`addons/corrections/turn.py`, `adapters/claude_turn_origin.py`): a scheduled prompt,
a peer's, a plugin's and a task's notification go nowhere.

The transcripts hold the forms of the owner's Claude Code 2.1.332 to 2.1.337 (counted on
2026-12-07); the waiting file is written by the hook's own writer (`lem.hooks.handoff`).
"""

import json
from typing import TYPE_CHECKING

import pytest

from lem.addons.corrections import queue, turn, worker
from lem.hooks import handoff
from unit.addons.flow.test_corrections import NOW, Jev, home
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

TYPED = "no, the night takes one item"
SCHEDULED = "Read night-run.md whole, do its Watch steps"
LAUNCH = "Read /repo/.lem/state/tasks/gift-note/session.md and follow it."
TALK = "Read /repo/.lem/state/tasks/gift-note/talk-brief.md and follow it."
# The record forms of each origin, as the owner's transcripts write them.
FORMS: dict[str, dict[str, object]] = {
    "typed": {
        "promptSource": "typed",
        "turnOrigin": "human",
        "origin": {"kind": "human"},
    },
    "scheduled": {"promptSource": "system", "turnOrigin": "scheduled", "isMeta": True},
    "peer": {
        "promptSource": "system",
        "turnOrigin": "peer",
        "origin": {"kind": "peer"},
        "isMeta": True,
    },
    "plugin": {"turnOrigin": "system", "origin": {"kind": "plugin"}},
    "task notification": {
        "promptSource": "system",
        "turnOrigin": "task_notification",
        "origin": {"kind": "task-notification"},
    },
}


def prompt(words: str, prompt_id: str | None, form: str = "typed") -> dict[str, object]:
    """A `user` record that opens a turn, in the form of `form`."""
    record: dict[str, object] = {
        "type": "user",
        "timestamp": "2026-12-07T10:00:00.000Z",
        "message": {"role": "user", "content": words},
        **FORMS[form],
    }
    if prompt_id:
        record["promptId"] = prompt_id
    return record


def after(prompt_id: str) -> list[dict[str, object]]:
    """What follows a prompt in its turn: the agent's call, its result and a skill's text, each
    with the prompt's id."""
    return [
        {
            "type": "assistant",
            "message": {"content": [{"type": "tool_use", "name": "Bash"}]},
        },
        {
            "type": "user",
            "promptId": prompt_id,
            "message": {"content": [{"type": "tool_result", "content": "ok"}]},
        },
        {
            "type": "user",
            "promptId": prompt_id,
            "isMeta": True,
            "message": {"content": [{"type": "text", "text": TYPED}]},
        },
    ]


def talk(folder: Path, *records: dict[str, object]) -> Path:
    """A transcript of the records, one JSON object a line."""
    path = folder / "talk.jsonl"
    with path.open("a") as stream:
        stream.writelines(f"{json.dumps(record)}\n" for record in records)
    return path


def waiting(
    state: Path, words: str, transcript: Path | str, prompt_id: str = ""
) -> Path:
    """The correction the hook writes for `words`, with the transcript and the prompt's id."""
    folder = state / queue.WAITING
    folder.mkdir(exist_ok=True)
    path = folder / f"{len(list(folder.iterdir()))}-1.json"
    body = handoff.correction(
        {
            "session_id": "c1",
            "transcript_path": str(transcript),
            "prompt_id": prompt_id,
        },
        str(state.parents[1]),
        words,
    )
    path.write_bytes(body)
    return path


def notes(state: Path) -> list[str]:
    """The notes of the queue's log."""
    lines = queue.lines(state / queue.LOG, queue.LogLine)
    return [line.note for line in lines if line.note]


def run(
    state: Path, path: Path, config: Path, pauses: list[float] | None = None
) -> tuple[worker.Worked, Jev]:
    """The worker on `path`, with a Jev that calls everything a lesson and pauses that take no
    time."""
    jev = Jev(0.9)
    taken = pauses if pauses is not None else []
    look = turn.Look(pause=taken.append)
    return worker.worked(path, home(config), NOW, jev.asker(), look), jev


@pytest.mark.parametrize("form", ["scheduled", "peer", "plugin", "task notification"])
def test_a_prompt_no_person_typed_goes_nowhere(tmp_path: Path, form: str) -> None:
    state = workspace(tmp_path / "repo").state
    transcript = talk(
        tmp_path, prompt(TYPED, "p0"), prompt(SCHEDULED, "p1", form), *after("p1")
    )
    path = waiting(state, SCHEDULED, transcript, "p1")
    done, jev = run(state, path, tmp_path / "config")
    assert (done.queued, done.why) == (False, turn.MACHINE)
    assert jev.sent == []
    assert not path.exists()
    assert not (state / queue.QUEUE).exists()
    assert not (state / queue.LOG).exists()
