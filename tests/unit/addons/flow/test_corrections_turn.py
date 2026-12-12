"""The correction worker drops a prompt that no person typed before Jev, by the session's
transcript (`addons/corrections/turn.py`, `adapters/claude_turn_origin.py`): a scheduled prompt,
a peer's, a plugin's and a task's notification go nowhere.

The transcripts hold the forms of the owner's Claude Code 2.1.332 to 2.1.337 (counted on
2026-12-07); the waiting file is written by the hook's own writer (`lem.hooks.handoff`). The
Codex rollout of `tests/fixtures/codex/` holds the form of codex-cli 0.176.0 (read in the owner's
rollouts on 2026-12-11), with made-up words and ids: Lem's launch line as the first prompt, a
typed turn (`turn_trigger` `user`) and a turn that `codex queue` started (`queue`), the way each
of Lem's lines reaches a Codex lead through the agterm mailbox recipe.
"""

import json
from pathlib import Path

import pytest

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


# The Codex rollout of a task's lead, and its turns (`tests/fixtures/codex/`).
ROLLOUT = ROOT / "tests/fixtures/codex/rollout-typed-and-queued.jsonl"
THREAD = "019b0d1e-5a00-7d81-b2f6-0000000000a1"
CODEX_LAUNCH = (
    "019b0d1e-5a10-75f1-98d9-0000000000b1",
    "Read /repo/.lem/state/tasks/export-notes-in-order/session.md and follow it.",
)
CODEX_TYPED = (
    "019b0d1e-5b10-78f0-ac83-0000000000b2",
    "no, the export keeps one file for every note",
)
CODEX_QUEUED = (
    "019b0d1e-5c10-7c23-ba6e-0000000000b3",
    "The checks of export-notes-in-order are green; run lem land next.",
)


def codex_waiting(state: Path, turn_id: str, words: str) -> Path:
    """The correction the hook writes in a Codex session for `words`, typed in the turn
    `turn_id` of the lead's rollout: the hook's event names the turn's id, and the plugin's
    hook names its agent."""
    folder = state / queue.WAITING
    folder.mkdir(exist_ok=True)
    path = folder / f"{len(list(folder.iterdir()))}-1.json"
    body = {
        "at": "2026-12-10T22:12:02Z",
        "session": THREAD,
        "cwd": str(state.parents[1]),
        "owner": words,
        "previous": handoff.NO_PREVIOUS,
        "agent": "codex",
        "transcript": str(ROLLOUT),
        "prompt_id": turn_id,
    }
    path.write_text(json.dumps(body))
    return path


def test_in_a_codex_session_only_a_typed_turn_is_judged_and_lems_lines_go_nowhere(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "repo").state
    seen: dict[str, tuple[bool, int]] = {}
    for name, (turn_id, words) in {
        "typed": CODEX_TYPED,
        "queued": CODEX_QUEUED,
        "launch": CODEX_LAUNCH,
        "never shown": ("019b0d1e-ffff-7000-8000-0000000000ff", CODEX_TYPED[1]),
        "other words": (CODEX_TYPED[0], CODEX_QUEUED[1]),
    }.items():
        waiting_file = codex_waiting(state, turn_id, words)
        done, jev = run(state, waiting_file, tmp_path / name)
        seen[name] = (done.queued, len(jev.sent))
    # only the typed turn reaches Jev and the queue; a queued line of Lem's, the launch line and
    # a turn the rollout does not show (another id, or other words in that turn) reach neither
    assert seen == {
        "typed": (True, 1),
        "queued": (False, 0),
        "launch": (False, 0),
        "never shown": (False, 0),
        "other words": (False, 0),
    }
    (one,) = queue.lines(state / queue.QUEUE, Correction)
    assert one.owner == CODEX_TYPED[1]
    assert not (state / queue.LOG).exists()
