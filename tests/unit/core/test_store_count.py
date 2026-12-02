"""The count of questions, `questions.jsonl` (`store/count.py`): each write of a task's record
that begins or ends a wait of the owner, asks or ends a card, takes a decision without him or
records his merge appends its lines once, a park writes none, a prune leaves the file as it
is, and two tasks that write at once keep every line."""

import threading
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.model.criteria import waits, yes
from lem.model.decisions import breaker, log
from lem.model.task import holds, read_question
from lem.records.counted import Asked, Ended, Line, Settled
from lem.records.decisions import Breaker, Taken
from lem.records.landing.record import Landing
from lem.store import count, count_cards, tasks
from lem.store.retention.run import pruned
from unit.board.duties.test_retention import LATER, landed
from unit.landing.worlds import MERGED, READ, TIP

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = "fix-the-login"
WAIT = "the criteria wait for the owner"
STORY = (
    "1. Order 1042 has two notes.\n2. The export keeps one.",
    "derived",
    "One cell.",
)


def counted(state: Path) -> list[Line]:
    """Every line of the state folder's count, in the order written."""
    path = state / count.COUNT
    if not path.exists():
        return []
    body = path.read_bytes().split(b"\n")
    return [msgspec.json.decode(raw, type=Line) for raw in body if raw.strip()]


def written(state: Path, change: tasks.Change, slug: str = SLUG) -> Record:
    """The record after `change`, written as a command writes it."""
    seen = tasks.read(state, slug).revision
    return tasks.update(state, slug, change, expect=seen)


def waited(record: Record) -> Record:
    """The record whose criteria wait for the owner's yes since the test's moment."""
    return holds.waiting(record, on="criteria", line=WAIT, now=MOMENT)


def test_the_criteria_wait_and_his_yes_are_one_question(tmp_path: Path) -> None:
    tasks.create(tmp_path, record(status="shaping"))
    written(tmp_path, waited)

    def yes_of(before: Record) -> Record:
        task = yes.answered_yes(before.task, None, MOMENT + timedelta(minutes=9))
        hold = waits.hold_after(task, ends=True)
        return replace(before, task=replace(task, hold=hold))

    written(tmp_path, yes_of)
    asked, ended = counted(tmp_path)
    key = "criteria:20261125T100000Z"
    assert asked == Asked(at=MOMENT, task=SLUG, id=key, on="criteria", words=WAIT)
    assert isinstance(ended, Ended)
    assert (ended.id, ended.on, ended.how, ended.words) == (
        key,
        "criteria",
        "answered",
        "Yes",
    )
    assert ended.waited == int((ended.at - MOMENT).total_seconds())


def test_the_one_question_of_an_unclear_request_keeps_its_words(tmp_path: Path) -> None:
    tasks.create(tmp_path, record(status="shaping"))
    line = read_question.line_of("the read waits", "A fix, I guess: is it one? (y/n)")
    written(
        tmp_path,
        lambda before: holds.waiting(before, on="request", line=line, now=MOMENT),
    )
    (asked,) = counted(tmp_path)
    assert isinstance(asked, Asked)
    assert (asked.on, asked.words) == ("request", line)


def test_a_breaker_and_his_help_are_one_question(tmp_path: Path) -> None:
    tasks.create(tmp_path, record(status="building"))
    tripped = Breaker(
        id=1,
        at=MOMENT,
        cause="criteria",
        what="no option keeps criterion 2",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    written(
        tmp_path,
        lambda before: breaker.tripped(before, breaker=tripped, why="w", now=MOMENT),
    )
    helped = log.Logged(
        what="the breaker",
        chose="drop criterion 2",
        why="it was a guess",
        by="owner",
        breaker=1,
    )
    written(tmp_path, lambda before: log.logged(before, asked=helped, now=MOMENT))
    asked, ended = counted(tmp_path)
    assert isinstance(asked, Asked)
    assert (asked.on, asked.words) == ("breaker", "no option keeps criterion 2")
    assert isinstance(ended, Ended)
    assert (ended.id, ended.how) == (asked.id, "answered")
    assert ended.words == "drop criterion 2 — it was a guess"
    # the end's moment is that of the decision the write added, not the clock's
    assert (ended.at, ended.waited) == (MOMENT, 0)


def test_a_decision_of_the_gate_and_one_of_the_experts_are_settled_lines(
    tmp_path: Path,
) -> None:
    tasks.create(tmp_path, record(status="building"))
    gate = log.Logged(what="Which port?", chose="8080", why="ruling 3", by="gate")
    experts = log.Logged(
        what="Which queue?",
        chose="one queue",
        why="two said so",
        by="experts",
        story=STORY,
    )
    for asked in (gate, experts):
        written(
            tmp_path,
            lambda before, asked=asked: log.logged(before, asked=asked, now=MOMENT),
        )
    assert counted(tmp_path) == [
        Settled(at=MOMENT, task=SLUG, by="gate", words="Which port?", chose="8080"),
        Settled(
            at=MOMENT, task=SLUG, by="experts", words="Which queue?", chose="one queue"
        ),
    ]


def test_a_park_and_its_resume_write_no_line_and_a_drop_ends_the_wait(
    tmp_path: Path,
) -> None:
    tasks.create(tmp_path, record(status="shaping"))
    held = written(tmp_path, waited).task.hold
    written(tmp_path, lambda before: holds.parked(before, words="later", now=MOMENT))
    written(tmp_path, lambda before: holds.resumed(before, before=held, now=MOMENT))
    assert len(counted(tmp_path)) == 1
    written(
        tmp_path,
        lambda before: holds.moved(before, status="dropped", line="gone", now=MOMENT),
    )
    ended = counted(tmp_path)[-1]
    assert isinstance(ended, Ended)
    assert (ended.on, ended.how, ended.words) == ("criteria", "dropped", None)


def test_his_merge_ends_from_the_first_read_of_the_tip(tmp_path: Path) -> None:
    landing = Landing(phase="open", reads=(READ,))
    tasks.create(tmp_path, replace(record(status="open"), landing=landing))
    done = replace(MERGED, by="owner", at=MOMENT + timedelta(hours=2))
    written(
        tmp_path,
        lambda before: replace(before, landing=replace(landing, merged=done)),
    )
    asked = count_cards.asked_merge(
        SLUG, READ, "the request is careful: the owner merges it"
    )
    assert asked.id == f"merge:{TIP}"
    assert counted(tmp_path) == [
        Ended(at=done.at, task=SLUG, id=asked.id, on="merge", how="merged", waited=7200)
    ]


def test_a_prune_leaves_the_lines(tmp_path: Path) -> None:
    state = tmp_path / ".lem" / "state"
    state.mkdir(parents=True)
    decided = Taken(
        id=1, at=MOMENT, what="Which port?", chose="8080", why="w", by="gate"
    )
    landed(state, "old-task", decisions=(decided,))
    line = Settled(
        at=MOMENT, task="old-task", by="gate", words="Which port?", chose="8080"
    )
    count.appended(state, (line,))
    before = (state / count.COUNT).read_bytes()
    run = pruned(state, 30, "test", LATER, dry=False)
    assert run.old == 1
    assert tasks.read(state, "old-task").task.decisions == ()
    assert (state / count.COUNT).read_bytes() == before


def test_two_tasks_that_write_at_once_keep_every_line(tmp_path: Path) -> None:
    slugs, rounds = ("fix-the-login", "fix-the-logout"), 20
    for slug in slugs:
        tasks.create(tmp_path, record(slug, status="shaping"))

    def toggled(before: Record) -> Record:
        if before.task.hold is None:
            return waited(before)
        return replace(before, task=replace(before.task, hold=None))

    def write_all(slug: str) -> None:
        for _ in range(rounds):
            written(tmp_path, toggled, slug)

    threads = [threading.Thread(target=write_all, args=(slug,)) for slug in slugs]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    lines = counted(tmp_path)
    assert len(lines) == len(slugs) * rounds
    for slug in slugs:
        kinds = [type(one) for one in lines if one.task == slug]
        assert kinds == [Asked, Ended] * (rounds // 2)
