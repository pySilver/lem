"""The correction worker drops a prompt that no person typed before Jev, by the session's
transcript (`addons/corrections/turn.py`, `adapters/claude_turn_origin.py`): a scheduled prompt,
a peer's, a plugin's, a task's notification and Lem's first message to a task's session go
nowhere, and the owner's words are judged.

The transcripts hold the forms of the owner's Claude Code 2.1.332 to 2.1.337 (counted on
2026-12-07); the waiting file is written by the hook's own writer (`lem.hooks.handoff`).
"""

import json
import re
from pathlib import Path

import pytest

from lem.adapters import claude_turn_origin
from lem.addons.corrections import queue, turn, worker
from lem.hooks import handoff
from lem.records.corrections import Correction
from unit.addons.flow.test_corrections import NOW, Jev, home
from unit.task.spaces import workspace

TYPED = "no, the night takes one item"
SCHEDULED = "Read night-run.md whole, do its Watch steps"
LAUNCH = "Read /repo/.lem/state/tasks/gift-note/session.md and follow it."
TALK = "Read /repo/.lem/state/tasks/gift-note/talk-brief.md and follow it."
ROOT = Path(__file__).resolve().parents[4]
# The first prompt that the reviewer seat's Claude Code line passes after the system prompt.
REVIEWER_LINE = re.compile(
    r'"\$\(cat "PATH/prompts/reviewer\.md"\)" "(?P<first>[^"]+)"'
)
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
        "c1", str(state.parents[1]), words, str(transcript), prompt_id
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


def test_lems_first_message_to_a_tasks_session_goes_nowhere(tmp_path: Path) -> None:
    state = workspace(tmp_path / "repo").state
    transcript = talk(tmp_path, prompt(LAUNCH, "p1"), *after("p1"))
    for prompt_id in ("p1", ""):
        done, jev = run(
            state,
            waiting(state, LAUNCH, transcript, prompt_id),
            tmp_path / f"c{prompt_id}",
        )
        assert (done.queued, done.why) == (False, turn.MACHINE)
        assert jev.sent == []
    assert not (state / queue.LOG).exists()


def test_the_plan_talks_first_prompt_is_lems_for_the_correction_worker_too() -> None:
    line = (
        b'{"type": "user", "turnOrigin": "human", "origin": {"kind": "human"}, '
        b'"message": {"content": "' + TALK.encode() + b'"}}'
    )

    assert claude_turn_origin.origin_in([line], None, TALK) == "machine"


def test_the_reviewer_seats_first_prompt_is_lems_and_later_words_his() -> None:
    harness = ROOT / "skills/lem/harness/claude-code/second-opinion.md"
    seat = REVIEWER_LINE.search(harness.read_text(encoding="utf-8"))
    assert seat is not None, "the reviewer seat's line names no first prompt"
    for first in (
        seat["first"],
        # Two forms of the harness of 2026-11-23, in the owner's transcripts.
        (
            "You are the reviewer. Wait for the first message. Write each answer as a file "
            "under /tmp and send it with mailbox-chat.py say --file PATH."
        ),
        f"{seat['first']} This talk is a probe of this pane's guard.",
    ):
        typed = prompt(first, "p1")
        lines = [json.dumps(typed).encode(), json.dumps(prompt(TYPED, "p2")).encode()]
        assert claude_turn_origin.origin_in(lines, "p1", first) == "machine"
        assert claude_turn_origin.origin_in(lines, "p2", TYPED) == "person"


def test_the_owners_words_are_judged_and_only_they(tmp_path: Path) -> None:
    state = workspace(tmp_path / "repo").state
    transcript = talk(
        tmp_path,
        prompt(SCHEDULED, "p0", "scheduled"),
        prompt(LAUNCH, "p1"),
        prompt(TYPED, "p2"),
        *after("p2"),
    )
    config = tmp_path / "config"
    first, scheduled_jev = run(
        state, waiting(state, SCHEDULED, transcript, "p0"), config / "a"
    )
    launch, launch_jev = run(
        state, waiting(state, LAUNCH, transcript, "p1"), config / "b"
    )
    typed, typed_jev = run(state, waiting(state, TYPED, transcript, "p2"), config / "c")
    assert (first.queued, launch.queued, typed.queued) == (False, False, True)
    assert scheduled_jev.sent == launch_jev.sent == []
    (sent,) = typed_jev.sent
    assert sent["state"] == {
        "the agent's last message": handoff.NO_PREVIOUS,
        "the owner's reply": TYPED,
    }
    (one,) = queue.lines(state / queue.QUEUE, Correction)
    assert one.owner == TYPED
    assert notes(state) == []


def test_a_prompt_the_transcript_writes_late_is_read_when_it_comes(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "repo").state
    transcript = talk(tmp_path, prompt(TYPED, "p0"))
    path = waiting(state, SCHEDULED, transcript, "p1")
    calls: list[float] = []

    def written_late(seconds: float) -> None:
        calls.append(seconds)
        talk(tmp_path, prompt(SCHEDULED, "p1", "scheduled"))

    jev = Jev(0.9)
    look = turn.Look(pause=written_late)
    done = worker.worked(path, home(tmp_path / "config"), NOW, jev.asker(), look)
    assert (done.queued, done.why) == (False, turn.MACHINE)
    assert calls == [turn.STEP_SECONDS]
    assert jev.sent == []


def test_an_id_the_transcript_never_names_falls_back_to_the_newest_prompts_words(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "repo").state
    transcript = talk(
        tmp_path, prompt(TYPED, "p0"), prompt(SCHEDULED, "p1", "scheduled")
    )
    done, jev = run(
        state, waiting(state, SCHEDULED, transcript, "another-id"), tmp_path / "config"
    )
    assert (done.queued, done.why) == (False, turn.MACHINE)
    assert jev.sent == []
