"""The proof of the owner's word, through the functions of its module
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 1; criteria 2 to 5).
The cases of the commands (`tests/unit/landing/test_owner_word_proof.py`) run one path of each
proof; these hold the rest of each rule:

- the whole sentence of criterion 2.5: a split at a line end and at an end mark before a space,
  none inside "v1.2" and none after a title such as "Dr." (decision 28);
- which session holds a task, by its record or by `LEM_TASK` (decision 24), and the moment of
  each act: a word before it counts only as a standing word of a session of no task, and only for
  a merge (criteria 3 and 5);
- the session of a deleted task, which its launch line or the session-start hook's mark still
  names, and a session with no mark at its first start, which gives no standing word
  (`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, task 4; criterion 4);
- the brainstorm's companion, which its brief's first prompt ties to its own task, on Claude Code
  and on Codex (`docs/plans/2026-12-17-codex-brainstorm-seat.md`, task 2);
- his reply, which proves only his own message in the thread of Lem's question, after Lem put the
  act to him (criterion 4);
- the question his reply answers, bound to the tip of the merge, the round of the review's stop,
  or the breaker, as the board's record of the Inbox holds it (criterion 4, decision 30).
"""

import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from fakes.owner_turns import NO_TASK_MARK, STAMP, Session
from fakes.owner_turns import SESSION as OWNER_SESSION
from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT
from lem.adapters import claude_transcript, codex_messages
from lem.addons.inbox import asked_for, store
from lem.addons.inbox.messages import Sent
from lem.addons.inbox.records import Entry, Record, Wait
from lem.app.decisions.owner_word import ANY_TIME
from lem.app.decisions.owner_word import act_of as decision_act
from lem.app.owner import asked as asks
from lem.app.owner import word_reply, word_typed
from lem.app.owner.word import Act
from lem.kernel.errors import Refusal
from lem.model.decisions.log import Logged
from lem.model.owner.sentences import sentence_of
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_messages import Put
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.asks import Ask, Question, Receipt, Sender
from lem.records.sessions import SessionLine
from lem.store import places, sessions
from unit.owner.word_world import AFTER, ASKED, BEFORE, criteria_wait, interview
from unit.owner.word_world import SLUG as WORLD_SLUG
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.addons.inbox.records import Stored
    from lem.app.owner.word import Kind

SLUG = "gift-note-in-export"
OTHER = "invoice-dates"
TIP = "4f2a91c" + "0" * 33
NEWER = "50040a6" + "1" * 33
WORDS = "ok, merge it please"


def minutes(count: int) -> datetime:
    """The moment `count` minutes after Lem put the act to the owner."""
    return MOMENT + timedelta(minutes=count)


@pytest.mark.parametrize(
    ("message", "quote", "found"),
    [
        ("I read the diff. ok, merge it please", "ok, merge it please", WORDS),
        ("I read the diff. ok, merge it please", "OK,  merge it please.", WORDS),
        ("I read the diff. ok, merge it please", "merge it", None),
        ("I read the diff. ok, merge it please", "I read the diff. ok", None),
        ("please don't merge it yet", "merge it", None),
        ("Looks good!\nmerge it", "merge it", "merge it"),
        (
            "Keep v1.2 in the export.",
            "Keep v1.2 in the export",
            "Keep v1.2 in the export.",
        ),
        ("Keep v1.2 in the export.", "Keep v1", None),
        ("Merge it after Dr. Lee says ok.", "Merge it after Dr.", None),
        (
            "Merge it after Dr. Lee says ok.",
            "merge it after dr. lee says ok",
            "Merge it after Dr. Lee says ok.",
        ),
        ("ok, merge it please", "", None),
    ],
)
def test_criterion_2_a_quote_proves_only_one_whole_sentence_of_his_message(
    message: str, quote: str, found: str | None
) -> None:
    assert sentence_of(message, quote) == found


def act(kind: Kind = "merge", task: str = SLUG, pick: str | None = "Merge") -> Act:
    """The act Lem put to the owner at `MOMENT`."""
    return Act(
        task=task, kind=kind, since=MOMENT, what=f"the {kind} of {task}", pick=pick
    )


# How the session names its task (by its record, `LEM_TASK`, both, or neither), the act, the
# minute he typed his words at, and the refusal's code, or the word taken: `standing`, or
# `word` for his word since the act's moment. A session that names neither has no launch line,
# since a launch line names a task, and the hook's mark of a session with no task at its first
# start, since only that mark gives the standing word.
SESSIONS = [
    pytest.param("record", act(), -20, "owner-word-typed", id="record-only-before"),
    pytest.param("lem-task", act(), -20, "owner-word-typed", id="lem-task-only-before"),
    pytest.param("both", act(), 20, "word", id="task-after"),
    pytest.param(
        "record", act(task=OTHER), 20, "owner-word-other-task", id="other-task"
    ),
    pytest.param("neither", act(), -20, "standing", id="no-task-merge-standing"),
    pytest.param(
        "neither", act("stop"), -20, "owner-word-typed", id="no-task-stop-before"
    ),
    pytest.param("neither", act("stop"), 20, "word", id="no-task-stop-after"),
]


@pytest.mark.parametrize(("names", "done", "typed_at", "then"), SESSIONS)
def test_criteria_3_and_5_his_typed_word_counts_by_the_task_the_session_holds_and_its_moment(
    tmp_path: Path, names: str, done: Act, typed_at: int, then: str
) -> None:
    state = workspace(tmp_path / "shop").state
    talk = Session(config=tmp_path / "claude", cwd=tmp_path / "shop", task=SLUG)
    if names == "neither":
        talk.marked(minutes(-60), "startup", None)
    else:
        talk.launched(minutes(-60))
    talk.typed(minutes(typed_at), f"I read the diff. {WORDS}")
    if names in {"record", "both"}:
        talk.recorded(state, minutes(-60))
    environ = talk.environ()
    if names not in {"lem-task", "both"}:
        del environ["LEM_TASK"]
    if then not in {"standing", "word"}:
        with pytest.raises(Refusal) as refused:
            word_typed.typed_word(done, WORDS, state=state, environ=environ)
        assert refused.value.code == then
        return
    word = word_typed.typed_word(done, WORDS, state=state, environ=environ)
    assert (word.source, word.quote, word.at, word.standing) == (
        "typed",
        WORDS,
        minutes(typed_at),
        then == "standing",
    )
    assert word.message == f"I read the diff. {WORDS}"


DELETED = "old-fix"
ELSE = "other-task"
MERGE_IT = "Merge it."


def merge(task: str) -> Act:
    """The merge of `task` that Lem put to the owner at `MOMENT`."""
    return act(task=task)


def gone_session(tmp_path: Path, task: str | None) -> tuple[Session, Path]:
    """A Claude Code session of the task `task` (None for one of no task) in a workspace with
    no folder of it, and the workspace's state folder."""
    state = workspace(tmp_path / "shop").state
    talk = Session(config=tmp_path / "claude", cwd=tmp_path / "shop", task=task)
    return talk, state


def no_task_named(talk: Session) -> dict[str, str]:
    """The environment of the session's Bash tool with no `LEM_TASK`: an old agterm session
    of the task opened again."""
    environ = talk.environ()
    environ.pop("LEM_TASK", None)
    return environ


def test_criterion_4_the_launch_line_of_a_deleted_task_holds_that_task(
    tmp_path: Path,
) -> None:
    """The folder of `old-fix` is gone and its old session has no `LEM_TASK`: the launch line
    still names `old-fix`, so "Merge it." typed there proves no merge of `other-task`; and
    once a new `old-fix` opens after that launch, the line names the earlier task of the slug,
    so it proves no merge of the new one either."""
    talk, state = gone_session(tmp_path, DELETED)
    talk.launched(minutes(-60))
    talk.typed(minutes(20), MERGE_IT)
    environ = no_task_named(talk)
    assert not places.task_folder(state, DELETED).exists()
    with pytest.raises(Refusal) as refused:
        word_typed.typed_word(merge(ELSE), MERGE_IT, state=state, environ=environ)
    assert refused.value.code == "owner-word-other-task"

    made(places.workspace(tmp_path / "shop"), DELETED, opened=MOMENT)
    for task in (ELSE, DELETED):
        with pytest.raises(Refusal) as again:
            word_typed.typed_word(merge(task), MERGE_IT, state=state, environ=environ)
        assert again.value.code == "owner-word-other-task", task


# The owner's pick, typed in the brainstorm's companion, and the option of Lem's question it is.
PICKED = "I pick the second way."
SECOND_WAY = "Second way"


def pick_on(task: str) -> Act:
    """His decision on `task` that the brainstorm logs, as `decisions.owner_word.act_of` makes
    its act: a question's, with any moment."""
    return Act(
        task=task,
        kind="question",
        since=ANY_TIME,
        what=f'the owner\'s decision "{SECOND_WAY}" on {task}',
        pick=SECOND_WAY,
        note_proves=True,
    )


def brainstorm_brief(cwd: Path, task: str) -> str:
    """The first prompt of the brainstorm's companion of `task`
    (`skills/lem/harness/claude-code/brainstorm.md`, step 2)."""
    return f"Read {cwd}/.lem/state/tasks/{task}/brainstorm-brief.md and follow it."


def companion(tmp_path: Path, agent: str) -> tuple[dict[str, str], Path]:
    """The environment of the shell of a brainstorm's companion of `SLUG` on `agent`, and its
    transcript: no `LEM_TASK`, the hook's mark of a session with no task at its first start,
    the brief as its first prompt, then his pick, typed."""
    cwd = tmp_path / "shop"
    brief = brainstorm_brief(cwd, SLUG)
    if agent == "claude":
        talk = Session(config=tmp_path / "claude", cwd=cwd, task=None)
        talk.marked(minutes(-61), "startup", None)
        talk.prompt(minutes(-60), brief)
        talk.typed(minutes(20), PICKED)
        return talk.environ(), talk.transcript
    rows = [
        codex_turn(minutes(-60), "t1"),
        codex_said(minutes(-60), "t1", NO_TASK_MARK, hooked=True),
        codex_said(minutes(-60), "t1", brief),
        codex_turn(minutes(20), "t2"),
        codex_said(minutes(20), "t2", PICKED),
    ]
    environ = codex_thread(tmp_path, rows)
    day = Path(environ["CODEX_HOME"]) / "sessions" / "2026" / "12" / "10"
    return environ, day / f"rollout-2026-12-10T22-11-11-{THREAD}.jsonl"


@pytest.mark.parametrize("agent", ["claude", "codex"])
def test_a_brainstorms_companion_proves_his_typed_pick_for_its_own_task_only(
    tmp_path: Path, agent: str
) -> None:
    """The companion of `gift-note-in-export`, opened with no `LEM_TASK` while
    `invoice-dates` is open too: his typed "I pick the second way." proves the decision of
    `gift-note-in-export` and no decision of `invoice-dates`
    (`docs/plans/2026-12-17-codex-brainstorm-seat.md`, task 2, decision 4). The brief names
    the task for this proof only: Lem's readers of a task's own session name none."""
    state = workspace(tmp_path / "shop").state
    for task in (SLUG, OTHER):
        made(places.workspace(tmp_path / "shop"), task, opened=minutes(-120))
    environ, transcript = companion(tmp_path, agent)
    word = word_typed.typed_word(pick_on(SLUG), PICKED, state=state, environ=environ)
    assert (word.source, word.quote) == ("typed", PICKED)
    with pytest.raises(Refusal) as refused:
        word_typed.typed_word(pick_on(OTHER), PICKED, state=state, environ=environ)
    assert refused.value.code == "owner-word-other-task"
    named = (
        claude_transcript.task_named if agent == "claude" else codex_messages.task_named
    )
    assert named(transcript) is None


def test_criterion_4_the_hooks_mark_of_a_deleted_task_holds_it_after_a_clear(
    tmp_path: Path,
) -> None:
    """A conversation that `/clear` started in the pane of `old-fix` has no launch line: the
    session-start hook's mark of `old-fix` names the task, so "Merge it." typed there proves no
    merge of `other-task` after the folder is gone."""
    talk, state = gone_session(tmp_path, DELETED)
    talk.marked(minutes(-60), "clear", DELETED)
    talk.typed(minutes(20), MERGE_IT)
    with pytest.raises(Refusal) as refused:
        word_typed.typed_word(
            merge(ELSE), MERGE_IT, state=state, environ=no_task_named(talk)
        )
    assert refused.value.code == "owner-word-other-task"


def opened_unmarked(talk: Session, first: str) -> None:
    """What a conversation that `/clear` started before this release holds before a resume:
    a prompt the owner typed, nothing, a prompt with a picture and no text, or a task's
    notification, sent while a turn ran; none of them with a mark."""
    at = minutes(-60)
    if first == "typed":
        talk.typed(at, "look at the export of the notes")
    picture = {"type": "image", "source": {"type": "base64", "data": "iVBORw0KGgo="}}
    pictured = {
        "type": "user",
        "timestamp": at.strftime(STAMP),
        "sessionId": talk.claude,
        "promptId": "prompt-picture",
        "turnOrigin": "human",
        "origin": {"kind": "human"},
        "message": {"role": "user", "content": [picture]},
    }
    notified = {
        "type": "attachment",
        "timestamp": at.strftime(STAMP),
        "sessionId": talk.claude,
        "attachment": {
            "type": "queued_command",
            "prompt": "<task-notification>done</task-notification>",
            "commandMode": "task-notification",
            "origin": {"kind": "task-notification", "producer": "session-task"},
        },
    }
    written = {"picture": pictured, "notification": notified}.get(first)
    if written is not None:
        talk.write(written)


@pytest.mark.parametrize("first", ["typed", "nothing", "picture", "notification"])
def test_criterion_4_a_session_unmarked_at_its_first_start_gives_no_standing_word(
    tmp_path: Path, first: str
) -> None:
    """A session with no mark at its first start, as one started before this release, that a
    later resume marks as one with no task, whatever it held before: Lem cannot place it, so his
    typed "Merge it." proves no merge, also after the act's moment, and the refusal names his
    reply in the task's Inbox thread as the proof. The resume's mark is no first start's, also
    as the transcript's first line."""
    talk, state = gone_session(tmp_path, None)
    opened_unmarked(talk, first)
    talk.marked(minutes(-30), "resume", None)
    talk.typed(minutes(20), MERGE_IT)
    with pytest.raises(Refusal) as refused:
        word_typed.typed_word(
            merge(ELSE), MERGE_IT, state=state, environ=no_task_named(talk)
        )
    assert "--reply" in refused.value.fix
    assert ELSE in refused.value.fix


@pytest.mark.parametrize("source", ["startup", "resume"])
def test_criterion_4_a_mark_the_hook_printed_as_json_is_a_first_start_by_its_own_start(
    tmp_path: Path, source: str
) -> None:
    """Lem's hook prints JSON when it has a line for the owner (an update not yet reloaded):
    Claude Code keeps the mark in a record that names no source, after the record of the same
    hook that names it. His "Merge it.", typed before the act in a session of no task, is his
    standing word when that start is a startup, and proves nothing when it is a resume."""
    talk, state = gone_session(tmp_path, None)
    talk.marked(minutes(-60), source, None, printed=True)
    talk.typed(minutes(-20), MERGE_IT)
    environ = no_task_named(talk)
    if source == "resume":
        with pytest.raises(Refusal) as refused:
            word_typed.typed_word(merge(ELSE), MERGE_IT, state=state, environ=environ)
        assert refused.value.code == "owner-word-unplaced"
        return
    word = word_typed.typed_word(merge(ELSE), MERGE_IT, state=state, environ=environ)
    assert (word.quote, word.standing) == (MERGE_IT, True)


# A Codex lead's rollout (`tests/fixtures/codex/rollout-typed-and-queued.jsonl`): Lem's launch
# brief, a turn the owner typed, then a turn the mailbox recipe queued with Lem's line.
ROLLOUT = (
    Path(__file__).resolve().parents[2]
    / "fixtures/codex/rollout-typed-and-queued.jsonl"
)
THREAD = "019b0d1e-5a00-7d81-b2f6-0000000000a1"
CODEX_TASK = "export-notes-in-order"
CODEX_TYPED = "no, the export keeps one file for every note"
CODEX_QUEUED = "The checks of export-notes-in-order are green; run lem land next."
CODEX_ASKED = datetime(2026, 12, 10, 22, 11, 40, tzinfo=UTC)


def codex_lead(tmp_path: Path, state: Path, *, named: bool) -> dict[str, str]:
    """The environment of a Codex lead's shell, whose thread's rollout Codex keeps under
    `CODEX_HOME`: `CODEX_THREAD_ID` and no Claude Code session id, and `LEM_TASK` when `named`;
    with no `LEM_TASK`, the task's record names the thread, as the session-start hook writes
    it."""
    home = tmp_path / "codex"
    day = home / "sessions" / "2026" / "12" / "10"
    day.mkdir(parents=True)
    shutil.copy(ROLLOUT, day / f"rollout-2026-12-10T22-11-11-{THREAD}.jsonl")
    environ = {
        "HOME": str(tmp_path),
        "CODEX_HOME": str(home),
        "CODEX_THREAD_ID": THREAD,
    }
    if named:
        return {**environ, "LEM_TASK": CODEX_TASK}
    line = SessionLine(
        at=CODEX_ASKED,
        source="startup",
        claude=THREAD,
        transcript=str(day),
        task=CODEX_TASK,
        agent="codex",
    )
    folder = places.task_folder(state, CODEX_TASK)
    folder.mkdir(parents=True, exist_ok=True)
    sessions.append(folder, line)
    return environ


@pytest.mark.parametrize("names", ["lem-task", "record"])
def test_his_answer_typed_in_a_codex_leads_terminal_proves_his_word_and_lems_line_does_not(
    tmp_path: Path, names: str
) -> None:
    """A Codex lead runs `lem ask took --typed` in its shell: his words are a turn he typed in
    the lead's own rollout, never Lem's launch brief or a line the mailbox recipe queued, and
    the lead's session holds its task by `LEM_TASK` or by its record."""
    state = workspace(tmp_path / "shop").state
    environ = codex_lead(tmp_path, state, named=names == "lem-task")
    asked = Act(
        task=CODEX_TASK,
        kind="question",
        since=CODEX_ASKED,
        what="the answer",
        pick=None,
    )
    word = word_typed.typed_word(asked, CODEX_TYPED, state=state, environ=environ)
    assert (word.source, word.quote, word.session, word.standing) == (
        "typed",
        CODEX_TYPED,
        THREAD,
        False,
    )
    assert word.at == datetime(2026, 12, 10, 22, 12, 2, 180000, tzinfo=UTC)
    brief = f"Read /repo/.lem/state/tasks/{CODEX_TASK}/session.md and follow it."
    for lems in (CODEX_QUEUED, brief):
        whole = Act(task=CODEX_TASK, kind="question", since=MOMENT, what="x", pick=None)
        with pytest.raises(Refusal) as refused:
            word_typed.typed_word(whole, lems, state=state, environ=environ)
        assert refused.value.code == "owner-word-typed", lems
    with pytest.raises(Refusal) as other:
        word_typed.typed_word(
            act(task=OTHER), CODEX_TYPED, state=state, environ=environ
        )
    assert other.value.code == "owner-word-other-task"


# The kind of a Codex message that holds a hook's context, and how Codex writes a moment.
HOOKED = "hooks.additional_context"
CODEX_STAMP = "%Y-%m-%dT%H:%M:%S.%fZ"


def codex_row(at: datetime, kind: str, payload: Mapping[str, object]) -> str:
    """One record of a Codex rollout, as the CLI writes it."""
    return json.dumps(
        {"timestamp": at.strftime(CODEX_STAMP), "type": kind, "payload": payload}
    )


def codex_turn(at: datetime, turn: str, trigger: str = "user") -> str:
    """The start of the turn `turn`, which the owner's input started, or the `trigger` that
    started it."""
    started = {"turn_id": turn, "turn_trigger": trigger}
    payload = {"type": "task_started", "turn_id": turn, "turn_attribution": started}
    return codex_row(at, "event_msg", payload)


def codex_said(at: datetime, turn: str, words: str, *, hooked: bool = False) -> str:
    """A text of the turn `turn`: one the owner typed, or, when `hooked`, the context of
    the session-start hook, which Codex keeps as a `developer` message."""
    kind, role, source = (
        (HOOKED, "developer", "harness") if hooked else ("user.text", "user", "user")
    )
    block = {"type": "input_text", "text": words}
    return codex_input(at, turn, role, ((block, kind),), source)


def codex_input(
    at: datetime,
    turn: str,
    role: str,
    blocks: tuple[tuple[Mapping[str, str], str], ...],
    source: str,
) -> str:
    """A message of the turn `turn` in the role `role`, each of its `blocks` with its kind of
    content, and `source` the provenance of each."""
    meta = {
        "turn_id": turn,
        "content_item_kinds": [kind for _, kind in blocks],
        "content_item_metadata": [{"provenance": {"type": source}} for _ in blocks],
    }
    payload = {
        "type": "message",
        "role": role,
        "content": [block for block, _ in blocks],
        "internal_chat_message_metadata_passthrough": meta,
    }
    return codex_row(at, "response_item", payload)


def codex_thread(tmp_path: Path, rows: list[str]) -> dict[str, str]:
    """The environment of a shell in the Codex CLI thread whose rollout holds `rows` after
    its header, with no `LEM_TASK`: no process holds the rollout, as after a resume in a new
    process, so its first prompt reads as one of unknown origin (`codex_start.typed_first`)."""
    home = tmp_path / "codex"
    day = home / "sessions" / "2026" / "12" / "10"
    day.mkdir(parents=True)
    meta = {"id": THREAD, "source": "cli", "thread_source": "user"}
    header = codex_row(minutes(-90), "session_meta", meta)
    rollout = day / f"rollout-2026-12-10T22-11-11-{THREAD}.jsonl"
    rollout.write_text("\n".join((header, *rows)) + "\n", encoding="utf-8")
    return {"HOME": str(tmp_path), "CODEX_HOME": str(home), "CODEX_THREAD_ID": THREAD}


def codex_opening(first: str) -> list[str]:
    """The first turn of a Codex thread of a deleted task, before a resume: a prompt the owner
    typed, whose origin a new process cannot tell (`unseen`), one the mailbox queued, a picture,
    or a goal, each before any mark; or the mark of a session with no task before his prompt."""
    at = minutes(-60)
    asked = codex_said(at, "t1", "look at the export of the notes")
    picture = {"type": "input_image", "image_url": "data:image/png;base64,iVBORw0KGgo="}
    pictured = (
        ({"type": "input_text", "text": "<image>"}, "user.text"),
        (picture, "user.image"),
    )
    goal = {"type": "input_text", "text": '<codex_internal_context source="user_goal">'}
    openings = {
        "unseen": [codex_turn(at, "t1"), asked],
        "queued": [codex_turn(at, "t1", "queue"), asked],
        "image": [
            codex_turn(at, "t1"),
            codex_input(at, "t1", "user", pictured, "user"),
        ],
        "goal": [
            codex_turn(at, "t1", "goal"),
            codex_input(at, "t1", "user", ((goal, "user.goal"),), "harness"),
        ],
        "mark": [
            codex_turn(at, "t1"),
            codex_said(at, "t1", NO_TASK_MARK, hooked=True),
            asked,
        ],
    }
    return openings[first]


@pytest.mark.parametrize("first", ["unseen", "queued", "image", "goal", "mark"])
def test_criterion_4_a_codex_thread_whose_first_prompt_lem_cannot_attribute_is_unmarked(
    tmp_path: Path, first: str
) -> None:
    """A Codex thread of a deleted task, started before the mark by a prompt (one the owner
    typed, whose origin a new process cannot tell, one the mailbox queued, a picture or a goal),
    is resumed in a new process with no `LEM_TASK`: the resume's mark of a session with no task
    is not its first start's, so "Merge it." typed there proves no merge of `other-task`. A
    thread whose first start Lem marked as one with no task, before that prompt, keeps his
    standing word."""
    state = workspace(tmp_path / "shop").state
    rows = [
        *codex_opening(first),
        codex_turn(minutes(20), "t2"),
        codex_said(minutes(20), "t2", NO_TASK_MARK, hooked=True),
        codex_said(minutes(20), "t2", MERGE_IT),
    ]
    environ = codex_thread(tmp_path, rows)
    if first == "mark":
        word = word_typed.typed_word(
            merge(ELSE), MERGE_IT, state=state, environ=environ
        )
        assert (word.quote, word.standing) == (MERGE_IT, True)
        return
    with pytest.raises(Refusal) as refused:
        word_typed.typed_word(merge(ELSE), MERGE_IT, state=state, environ=environ)
    assert refused.value.code == "owner-word-unplaced", first


QUESTION = f":::question\nMerge the pull request of {SLUG}?\n\n- [ ] Merge\n- [ ] Not now\n:::\n"


def asked(fake: FakePlannotator, task: str, number: int) -> Put:
    """Lem's merge question `number` in the thread of `task`."""
    key = f"lem-{task}-merge-{number}"
    sent = fake.send(Message(thread=task, body=QUESTION, idempotency_key=key))
    return Put(thread_id=sent.thread_id, message_id=sent.message_id)


def picked(fake: FakePlannotator, put: Put, label: str, at: datetime) -> str:
    """The owner's reply at `at` that sends his pick `label` on Lem's question `put`: its
    id."""
    fake.clock = at - timedelta(minutes=1)
    answer = {f"{put.message_id}/q-1": ThreadAnswer(selected=(label,))}
    return fake.owner_answers(put.thread_id, answer, label)


def test_criterion_4_his_reply_proves_only_his_pick_on_lems_question_after_it() -> None:
    fake = FakePlannotator(clock=minutes(-30))
    early, other, later, put = (
        asked(fake, task, number)
        for number, task in enumerate((SLUG, OTHER, SLUG, SLUG))
    )
    merge = picked(fake, put, "Merge", minutes(30))
    refusals = {
        "no question": (merge, None),
        "before the act": (picked(fake, early, "Merge", minutes(-5)), early),
        "another thread": (picked(fake, other, "Merge", minutes(5)), put),
        "Lem's own message": (put.message_id, put),
        "another pick": (picked(fake, later, "Not now", minutes(6)), later),
    }
    for why, (reply, question) in refusals.items():
        with pytest.raises(Refusal) as refused:
            word_reply.replied_word(act(), reply, question, fake)
        assert refused.value.code == "owner-word-reply", why
    word = word_reply.replied_word(act(), merge, put, fake)
    assert (word.source, word.quote, word.at, word.reply, word.thread) == (
        "reply",
        "Merge",
        minutes(30),
        merge,
        put.thread_id,
    )


def entry(task: str, wait: Wait, number: int, *, sent: bool = True) -> Entry:
    """The board's entry of Lem's question for `wait`, taken by the Inbox as message
    `msg-NUMBER` of the task's thread, or not yet sent."""
    posted = (
        Sent(message_id=f"msg-{number}", thread_id=f"thread-{task}") if sent else None
    )
    return Entry(wait=wait, key=f"lem-{task}-{number}", sent=posted)


def test_criterion_4_his_reply_binds_to_the_question_lem_sent_for_that_tip_round_or_breaker(
    tmp_path: Path,
) -> None:
    def wait(
        task: str,
        kind: Stored,
        number: int,
        *,
        tip: str | None = None,
        stop_round: int | None = None,
    ) -> Wait:
        key = f"{kind}:{task}:{number}"
        return Wait(
            key=key, task=task, kind=kind, since=MOMENT, tip=tip, stop_round=stop_round
        )

    entries = (
        entry(SLUG, wait(SLUG, "merge", 1, tip=TIP), 1),
        entry(OTHER, wait(OTHER, "merge", 2, tip=NEWER), 2),
        entry(SLUG, wait(SLUG, "blocked", 3, stop_round=3), 3),
        entry(SLUG, wait(SLUG, "blocked", 4, stop_round=4), 4, sent=False),
        entry(SLUG, wait(SLUG, "breaker", 5), 5),
        entry(OTHER, wait(OTHER, "breaker", 6), 6),
        entry(OTHER, wait(OTHER, "breaker", 7), 7),
    )
    state = workspace(tmp_path / "shop").state
    store.write(state, Record(), Record(entries=entries), MOMENT)
    found = {
        "merge at its tip": asked_for.merge_put(state, SLUG, TIP),
        "merge at a newer tip": asked_for.merge_put(state, SLUG, NEWER),
        "stop of round 3": asked_for.stop_put(state, SLUG, 3),
        "stop of round 2": asked_for.stop_put(state, SLUG, 2),
        "stop not yet sent": asked_for.stop_put(state, SLUG, 4),
        "breaker": asked_for.breaker_put(state, SLUG),
        "two breakers": asked_for.breaker_put(state, OTHER),
    }
    assert {name: put and put.message_id for name, put in found.items()} == {
        "merge at its tip": "msg-1",
        "merge at a newer tip": None,
        "stop of round 3": "msg-3",
        "stop of round 2": None,
        "stop not yet sent": None,
        "breaker": "msg-5",
        "two breakers": None,
    }


# The owner's two Codex CLI threads in agterm (`docs/plans/2026-12-17-codex-here-interview.md`,
# task 2): in the first he typed `/lem new` and `here`, in agterm's session S-MINE; the second
# holds no task. What he typed in them, and the moment his first thread's here open took the task.
HERE_THREAD = "019b2c4d-7e10-7a3f-9c21-00000000beef"
ELSEWHERE = "019b2c4d-7e10-7a3f-9c21-00000000f00d"
AGTERM = "S-MINE"
# A Claude Code session of his that holds no task.
FREE = "9d3e7a10-4b2c-4f5e-8a6d-1c0b2e3f4a5b"
YES = "Yes."
NEW = "new"
HERE_OPEN = minutes(-50)


def owners_thread(home: Path, thread: str) -> dict[str, str]:
    """The environment of a shell in his Codex CLI thread `thread`, with no `LEM_TASK`, whose
    rollout under `home` holds the mark of a session with no task at its first start, then his
    request, then his "Yes." after Lem put the act to him and his "new" after it."""
    day = home / "sessions" / "2026" / "12" / "10"
    day.mkdir(parents=True, exist_ok=True)
    meta = {"id": thread, "source": "cli", "thread_source": "user"}
    rows = [
        codex_row(minutes(-90), "session_meta", meta),
        codex_turn(minutes(-60), "t1"),
        codex_said(minutes(-60), "t1", NO_TASK_MARK, hooked=True),
        codex_said(minutes(-60), "t1", "$lem new let the export keep gift notes"),
        codex_turn(minutes(20), "t2"),
        codex_said(minutes(20), "t2", YES),
        codex_turn(minutes(40), "t3"),
        codex_said(minutes(40), "t3", NEW),
    ]
    rollout = day / f"rollout-2026-12-10T21-30-00-{thread}.jsonl"
    rollout.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return {
        "HOME": str(home.parent),
        "CODEX_HOME": str(home),
        "CODEX_THREAD_ID": thread,
    }


def here_on_record(
    state: Path,
    *,
    opened: bool,
    closed: bool,
    thread: str = HERE_THREAD,
    at: datetime = HERE_OPEN,
) -> None:
    """The line of his thread `thread` (his first by default) in the task's `sessions.jsonl` at
    `at`, as the here open writes it, with its agterm session; when `opened`, the here open act
    of that session at the same moment, and when `closed`, the close by which the shape let the
    session go. The acts it writes take the place of those on record."""
    folder = places.task_folder(state, SLUG)
    line = SessionLine(
        at=at,
        source="startup",
        claude=thread,
        transcript="/codex/sessions/2026/12/10/rollout.jsonl",
        pane=AGTERM,
        task=SLUG,
        agent="codex",
    )
    sessions.append(folder, line)
    acts: list[dict[str, object]] = []
    if opened:
        acts.append(
            {
                "kind": "open",
                "at": at.isoformat(),
                "session": AGTERM,
                "name": "main",
                "phase": "shape",
                "why": "here",
                "workspace": "W-1",
                "pane": "left",
            }
        )
    if closed:
        acts.append(
            {
                "kind": "close",
                "at": minutes(30).isoformat(),
                "session": AGTERM,
                "why": "handoff",
            }
        )
    written = b"".join(b"\n" + json.dumps(act).encode() + b"\n" for act in acts)
    (folder / "session-acts.jsonl").write_bytes(written)


def shape_act(kind: Kind) -> Act:
    """His yes to the criteria (`criteria`) or his answer to a question of the talk
    (`question`) on the task, which Lem put to him at MOMENT: an act that needs a session that
    holds its task."""
    return Act(
        task=SLUG,
        kind=kind,
        since=MOMENT,
        what=f"the owner's {kind} on {SLUG}",
        pick=None,
        held=True,
    )


def outcome(done: Act, quote: str, state: Path, environ: Mapping[str, str]) -> str:
    """The thread his word came from, when `quote` proves it for `done`; else the code of the
    refusal."""
    try:
        word = word_typed.typed_word(done, quote, state=state, environ=environ)
    except Refusal as refused:
        return refused.code
    return word.session or ""


def test_his_yes_proves_the_criteria_only_in_the_thread_whose_here_open_carries_the_task(
    tmp_path: Path,
) -> None:
    """Criterion 2, steps 1 and 2: he chose `here` in his first Codex thread, whose here open
    carries the task. His "Yes." typed there after Lem's ask proves his yes to the criteria and
    his answer to a question of the talk; the same "Yes." typed in his second thread, which holds
    no task, proves neither."""
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="shaping")
    home = tmp_path / "codex"
    first, second = owners_thread(home, HERE_THREAD), owners_thread(home, ELSEWHERE)
    here_on_record(where.state, opened=True, closed=False)
    kinds: tuple[Kind, ...] = ("criteria", "question")
    found = {
        (kind, thread): outcome(shape_act(kind), YES, where.state, environ)
        for kind in kinds
        for thread, environ in (("first", first), ("second", second))
    }
    assert found == {
        ("criteria", "first"): HERE_THREAD,
        ("question", "first"): HERE_THREAD,
        ("criteria", "second"): "owner-word-no-task",
        ("question", "second"): "owner-word-no-task",
    }


@pytest.mark.parametrize(
    ("opened", "closed"),
    [(True, True), (False, False)],
    ids=["the-shape-let-the-thread-go", "a-line-with-no-open-on-record"],
)
def test_a_here_line_that_no_open_carries_holds_no_task(
    tmp_path: Path, *, opened: bool, closed: bool
) -> None:
    """`docs/plans/2026-12-17-codex-here-interview.md`, task 2: his first thread's line in the
    task's `sessions.jsonl` holds the task only while the task's here open of its agterm
    session carries it. After the shape let the thread go, or with no open on record (a stop
    between the line and the open), his "Yes." there proves no yes to the criteria, and his
    "new" there on the open of another task is his word on that task, no act of a task the
    thread holds."""
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="shaping")
    other = made(where, OTHER, status="shaping")
    first = owners_thread(tmp_path / "codex", HERE_THREAD)
    here_on_record(where.state, opened=opened, closed=closed)
    place = Logged(what="where the shape runs", chose=NEW, why="his answer", by="owner")
    found = {
        "his yes to the criteria": outcome(
            shape_act("criteria"), YES, where.state, first
        ),
        "the open of another task": outcome(
            decision_act(place, other), NEW, where.state, first
        ),
    }
    assert found == {
        "his yes to the criteria": "owner-word-no-task",
        "the open of another task": HERE_THREAD,
    }


def test_a_here_line_older_than_the_open_that_carries_the_task_holds_no_task(
    tmp_path: Path,
) -> None:
    """`docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md`, task 1, plan talk
    question 2: his first thread's here open stopped between its line and its act; then his
    second thread, in the same agterm session, opened the task here. The first thread's line is
    older than the open that carries the task, so his "Yes." typed there after Lem's ask proves
    no yes to the criteria, and the one typed in the second thread proves it."""
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="shaping")
    home = tmp_path / "codex"
    first, second = owners_thread(home, HERE_THREAD), owners_thread(home, ELSEWHERE)
    here_on_record(where.state, opened=False, closed=False, at=minutes(-55))
    here_on_record(where.state, opened=True, closed=False, thread=ELSEWHERE)
    criteria = shape_act("criteria")
    found = {
        "the first thread": outcome(criteria, YES, where.state, first),
        "the second thread": outcome(criteria, YES, where.state, second),
    }
    assert found == {
        "the first thread": "owner-word-no-task",
        "the second thread": ELSEWHERE,
    }


def test_a_session_of_no_task_proves_no_yes_to_the_criteria_and_no_answer_of_the_talk(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Criterion 2, step 2: his "Yes." typed after Lem's ask in a session of his that holds no
    task proves no yes or No to the criteria and no answer to a question of the talk, as Lem's
    asks put them to him; the same words in the task's session prove them. A decision of the
    open (`stages/new.md`), logged from his session of no task, keeps today's rule: any message
    he typed proves it."""
    criteria = criteria_wait(tmp_path / "criteria", monkeypatch, asked=True)
    talk, question = interview(tmp_path / "talk", monkeypatch)
    number = question.rsplit("/", 1)[1]
    found: dict[str, str] = {}
    for name, made_in in (("criteria", criteria), ("talk", talk)):
        free = Session(
            config=made_in.talk.config, cwd=made_in.checkout, task=None, claude=FREE
        )
        free.marked(BEFORE - timedelta(minutes=30), "startup", None)
        free.typed(AFTER, YES)
        made_in.talk.typed(AFTER, YES)
        record = made_in.record()
        act_of = (
            asks.criteria(record.task, approves=True).act
            if name == "criteria"
            else asks.question(record.task, record.task.asks[-1], number).act
        )
        for where_typed, environ in (
            ("no task", free.environ()),
            ("its task", made_in.talk.environ()),
        ):
            key = f"{name} from a session of {where_typed}"
            found[key] = outcome(act_of, YES, made_in.state, environ)
        place = Logged(
            what="where the shape runs", chose="here", why="his answer", by="owner"
        )
        key = f"the open's decision from a session of no task ({name})"
        found[key] = outcome(
            decision_act(place, record), YES, made_in.state, free.environ()
        )
    assert found == {
        "criteria from a session of no task": "owner-word-no-task",
        "criteria from a session of its task": OWNER_SESSION,
        "the open's decision from a session of no task (criteria)": FREE,
        "talk from a session of no task": "owner-word-no-task",
        "talk from a session of its task": OWNER_SESSION,
        "the open's decision from a session of no task (talk)": FREE,
    }


# The Claude Code id of a brainstorm's companion, and the way the owner picks there.
COMPANION = "c0a1b2c3-d4e5-4f60-8a7b-9c0d1e2f3a4b"
COLUMN = "A column after the notes."


def ask_sent_by(sender: str, number: int) -> Ask:
    """Ask `number` of the task: a page of one question, "Where does the note go?", in the
    task's Inbox thread, which the session named `sender` (`identity.current`) sent at
    `ASKED`."""
    ask_id = f"q{number}-20261218T090000Z"
    question = Question(
        number=1,
        block="question",
        prompt="Where does the note go?",
        options=("A column after the notes", "A line under the title"),
    )
    receipt = Receipt(
        message_id=f"msg-{number}",
        thread_id="thread-1",
        url="http://inbox.test/thread-1",
        at=ASKED,
        sender=Sender(by="session", claude=sender),
    )
    return Ask(
        id=ask_id,
        kind="page",
        path=f"asks/{ask_id}.md",
        digest="0" * 64,
        title="Where the note goes",
        thread="thread-1",
        idempotency_key=f"lem-{ask_id}",
        asked=ASKED,
        questions=(question,),
        receipt=receipt,
        place="inbox",
        at_mac=True,
    )


def brainstorm_companion(
    tmp_path: Path, checkout: Path, config: Path, agent: str
) -> tuple[dict[str, str], str, str]:
    """The shell of the brainstorm's companion of the task of `checkout` on `agent`, which
    holds no `LEM_TASK`: the hook's mark of a session with no task at its first start, the
    task's brief as its first prompt, then his "Yes." and his pick, typed after Lem's asks. Its
    environment, the name an ask it sends keeps as its sender, and the id his typed word
    keeps."""
    brief = brainstorm_brief(checkout, WORLD_SLUG)
    if agent == "claude":
        talk = Session(config=config, cwd=checkout, task=None, claude=COMPANION)
        talk.marked(BEFORE - timedelta(minutes=1), "startup", None)
        talk.prompt(BEFORE, brief)
        talk.typed(AFTER, YES)
        talk.typed(AFTER + timedelta(seconds=30), COLUMN)
        return talk.environ(), COMPANION, COMPANION
    rows = [
        codex_turn(BEFORE, "t1"),
        codex_said(BEFORE, "t1", NO_TASK_MARK, hooked=True),
        codex_said(BEFORE, "t1", brief),
        codex_turn(AFTER, "t2"),
        codex_said(AFTER, "t2", YES),
        codex_turn(AFTER + timedelta(seconds=30), "t3"),
        codex_said(AFTER + timedelta(seconds=30), "t3", COLUMN),
    ]
    return codex_thread(tmp_path, rows), f"codex:{THREAD}", THREAD


@pytest.mark.parametrize("agent", ["claude", "codex"])
def test_a_brainstorms_companion_proves_its_own_asks_and_pick_and_never_the_tasks_acts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, agent: str
) -> None:
    """`docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md`, task 1, the join, and
    criterion 3: the brainstorm's companion holds its task by its brief for three acts only.
    His typed pick proves the brainstorm's pick, and his answer proves the question of the ways
    page that the companion itself sent. His "Yes." typed there after the criteria's ask is
    refused for the criteria, his words typed there after a question that the task's own
    session sent are refused as its answer, and so is a decision of the interview
    (`--task-session`). In the task's own session, the same "Yes." and the same answer prove
    both."""
    made_in = criteria_wait(tmp_path / "shape", monkeypatch, asked=True)
    environ, sender, said_in = brainstorm_companion(
        tmp_path, made_in.checkout, made_in.talk.config, agent
    )
    made_in.talk.typed(AFTER, YES)
    made_in.talk.typed(AFTER + timedelta(seconds=30), COLUMN)
    record = made_in.record()
    assert record.task.slug == WORLD_SLUG
    interviews = ask_sent_by(made_in.talk.claude, 1)
    ways = ask_sent_by(sender, 2)
    pick = Logged(
        what="the brainstorm's pick",
        chose="a column after the notes",
        why="his pick in the brainstorm",
        by="owner",
    )
    interviewed = Logged(
        what="where the note goes",
        chose="a column after the notes",
        why="his answer in the interview",
        by="owner",
        held=True,
    )
    yes = asks.criteria(record.task, approves=True).act
    asked_by_task = asks.question(record.task, interviews, "1").act
    state = made_in.state
    found = {
        "his yes to the criteria": outcome(yes, YES, state, environ),
        "a question the task's session sent": outcome(
            asked_by_task, COLUMN, state, environ
        ),
        "a decision of the interview": outcome(
            decision_act(interviewed, record), COLUMN, state, environ
        ),
        "the question of its own ways page": outcome(
            asks.question(record.task, ways, "1").act, COLUMN, state, environ
        ),
        "the brainstorm's pick": outcome(
            decision_act(pick, record), COLUMN, state, environ
        ),
        "his yes in the task's session": outcome(
            yes, YES, state, made_in.talk.environ()
        ),
        "the task's question in the task's session": outcome(
            asked_by_task, COLUMN, state, made_in.talk.environ()
        ),
    }
    assert found == {
        "his yes to the criteria": "owner-word-no-task",
        "a question the task's session sent": "owner-word-no-task",
        "a decision of the interview": "owner-word-no-task",
        "the question of its own ways page": said_in,
        "the brainstorm's pick": said_in,
        "his yes in the task's session": OWNER_SESSION,
        "the task's question in the task's session": OWNER_SESSION,
    }
