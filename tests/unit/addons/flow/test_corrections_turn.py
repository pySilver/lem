"""The correction worker drops a prompt that no person typed before Jev, by the session's
transcript (`addons/corrections/turn.py`, `adapters/claude_turn_origin.py`): a scheduled prompt,
a peer's, a plugin's, a task's notification and Lem's first message to a task's session go
nowhere, and the owner's words are judged. A turn the transcript does not show is judged, with
one note of the queue's log.

The transcripts hold the forms of the owner's Claude Code 2.1.332 to 2.1.337 (counted on
2026-12-07); the waiting file is written by the hook's own writer (`lem.hooks.handoff`).
"""

import json
import re
from pathlib import Path

import msgspec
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


def test_a_typed_message_found_by_its_words_alone_is_judged(tmp_path: Path) -> None:
    state = workspace(tmp_path / "repo").state
    transcript = talk(tmp_path, prompt(LAUNCH, "p1"), prompt(TYPED, "p2"), *after("p2"))
    done, jev = run(state, waiting(state, TYPED, transcript), tmp_path / "config")
    assert done.queued is True
    assert len(jev.sent) == 1
    assert notes(state) == []


def test_a_message_that_quotes_the_launch_line_later_is_kept(tmp_path: Path) -> None:
    state = workspace(tmp_path / "repo").state
    transcript = talk(
        tmp_path,
        prompt(LAUNCH, "p1"),
        prompt(TYPED, "p2"),
        prompt(LAUNCH, "p3"),
        *after("p3"),
    )
    done, jev = run(
        state, waiting(state, LAUNCH, transcript, "p3"), tmp_path / "config"
    )
    assert done.queued is True
    assert len(jev.sent) == 1
    assert notes(state) == []


def test_the_launch_line_typed_again_with_no_id_before_the_transcript_shows_it_is_judged(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "repo").state
    # the session's first prompt is the launch line, but the newest prompt is another one
    transcript = talk(tmp_path, prompt(LAUNCH, "p1"), prompt(TYPED, "p2"), *after("p2"))
    pauses: list[float] = []
    done, jev = run(
        state, waiting(state, LAUNCH, transcript), tmp_path / "config", pauses
    )
    assert done.queued is True
    assert len(jev.sent) == 1
    assert sum(pauses) == turn.WAIT_SECONDS
    (note,) = notes(state)
    assert "did not show the turn" in note
    assert "judged as the owner's words" in note
    assert LAUNCH not in (state / queue.LOG).read_text()


def test_a_turn_that_never_shows_is_judged_with_one_note(tmp_path: Path) -> None:
    state = workspace(tmp_path / "repo").state
    transcript = talk(tmp_path, prompt(SCHEDULED, "p1", "scheduled"))
    missing = tmp_path / "gone.jsonl"
    config = tmp_path / "config"
    for path in (transcript, missing):
        pauses: list[float] = []
        done, jev = run(
            state, waiting(state, TYPED, path, "p9"), config / path.stem, pauses
        )
        assert done.queued is True
        assert len(jev.sent) == 1
        assert pauses == [turn.STEP_SECONDS] * 10
    lines = queue.lines(state / queue.LOG, queue.LogLine)
    assert [(line.session, line.error) for line in lines] == [
        ("c1", None),
        ("c1", None),
    ]
    assert all(
        "did not show the turn within 5 seconds" in note for note in notes(state)
    )
    assert TYPED not in (state / queue.LOG).read_text()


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


def test_a_correction_file_of_the_release_before_is_judged_with_one_note(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "repo").state
    folder = state / queue.WAITING
    folder.mkdir()
    path = folder / "1-1.json"
    old = {
        "at": "2026-12-07T10:00:00Z",
        "session": "c1",
        "cwd": str(state.parents[1]),
        "owner": TYPED,
        "previous": "Done.",
    }
    path.write_text(json.dumps(old))
    pauses: list[float] = []
    done, jev = run(state, path, tmp_path / "config", pauses)
    assert done.queued is True
    assert len(jev.sent) == 1
    assert pauses == []
    (note,) = notes(state)
    assert (
        note
        == "the hook named no transcript; the message was judged as the owner's words"
    )
    (one,) = queue.lines(state / queue.QUEUE, Correction)
    assert (one.owner, one.previous, one.session) == (TYPED, "Done.", "c1")


def test_the_worker_of_the_release_before_reads_the_new_waiting_file(
    tmp_path: Path,
) -> None:
    body = handoff.correction("c1", "/repo", TYPED, str(tmp_path / "talk.jsonl"), "p1")
    written = json.loads(body)
    assert (written["transcript"], written["prompt_id"]) == (
        str(tmp_path / "talk.jsonl"),
        "p1",
    )
    # the release before decodes the file as a `Correction`, past the keys it does not know
    correction = msgspec.json.decode(body, type=Correction)
    kept = json.loads(msgspec.json.encode(correction))
    assert set(kept) == {"at", "session", "cwd", "owner", "previous"}
    assert all(written[key] == kept[key] for key in kept)
    assert set(json.loads(handoff.correction("c1", "/repo", TYPED, ""))) == set(kept)


def test_a_prompt_with_no_origin_keys_or_with_a_picture_is_a_persons() -> None:
    old = {"type": "user", "message": {"content": TYPED}}
    picture = {
        "type": "user",
        "promptId": "p1",
        "message": {"content": [{"type": "text", "text": TYPED}, {"type": "image"}]},
    }
    for record in (old, picture):
        lines = [json.dumps(record).encode()]
        assert claude_turn_origin.origin_in(lines, None, TYPED) == "person"
    # a line that does not read is no prompt: the turn is unseen, and so judged, never dropped
    broken = {**prompt(TYPED, "p1", "scheduled"), "isMeta": "yes"}
    assert (
        claude_turn_origin.origin_in([json.dumps(broken).encode()], "p1", TYPED)
        == "unseen"
    )
