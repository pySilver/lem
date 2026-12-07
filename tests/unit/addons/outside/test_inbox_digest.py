"""The weekly digest of what merged (criteria 3, 5 and 6 of
`docs/plans/2026-12-05-merge-messages-in-inbox-no-web-push.md`, and the task's decisions 6, 11,
16 and 19): one message for each repository on each machine, on Monday 08:00 local time, of the
tasks whose merge Lem recorded since the digest before; none for a week with no merge, and no
second one after a restart; a task the prune kept to its small record is still in it; and its
fault leaves the look's merge questions to go on.

Criterion 5's example names "Monday 2026-12-08", which is a Tuesday; the rule is Monday 08:00, so
these cases take Monday 2026-12-07 (the plan's decision on its example). The machine's local time
is one hour after UTC, as Warsaw's is in December.
"""

import json
import logging
from datetime import UTC, date, datetime, timedelta, timezone
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest
from msgspec.structs import replace

from fakes import inbox
from fakes.records import record
from lem.addons.inbox import (
    digest,
    digest_message,
    digest_store,
    merged_lines,
    week,
)
from lem.addons.inbox import workspace as inbox_workspace
from lem.addons.inbox.messages import Door
from lem.addons.inbox.records import Record as InboxRecord
from lem.addons.inbox.week import Local
from lem.model.landing import merge_said
from lem.records.landing.record import Landing, Pull
from lem.store import tasks
from lem.store.retention import run
from unit.landing.verdict_reads import BASE_SAYS, BRIEFED, CALL, CALL_SAYS
from unit.landing.worlds import MERGED, READ, TIP
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.owner import looking
    from lem.records.record import Record
    from lem.store.places import Workspace

ZONE = timezone(timedelta(hours=1))
MONDAY = datetime(2026, 12, 7, 8, 0, tzinfo=ZONE)
LAST_MONDAY = MONDAY - timedelta(days=7)
OPEN = Door(running=True, url="http://127.0.0.1:19080")
WHY = "The row shows its age in days, and the board's other rows keep their look."


class Inbox:
    """The owner's Inbox at its local address: each message it took, a second send with the
    same idempotency key answered with the first message, and, while `lose` is set, a message
    taken whose reply is lost."""

    def __init__(self) -> None:
        self.taken: list[dict[str, object]] = []
        self.lose = False

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(inbox.answering(self.answer))

    def answer(self, request: httpx.Request) -> httpx.Response:
        call = json.loads(request.content)["params"]
        assert call["name"] == "send_message"
        sent = call["arguments"]
        keys = [one["idempotency_key"] for one in self.taken]
        if sent["idempotency_key"] in keys:
            first = self.taken[keys.index(sent["idempotency_key"])]
            assert first == sent, "the same key with another message is refused"
            return receipt(keys.index(sent["idempotency_key"]) + 1)
        self.taken.append(sent)
        if self.lose:
            return httpx.Response(502)
        return receipt(len(self.taken))


def receipt(number: int) -> httpx.Response:
    found = {"message_id": f"msg_{number}", "thread_id": f"thr_{number}", "url": "/t"}
    return httpx.Response(
        200, json={"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": found}}
    )


def number_of(slug: str) -> int:
    """The number of the pull request of the task `slug`."""
    return sum(map(ord, slug)) % 1000


def merged(slug: str, at: datetime, **changed: str) -> Record:
    """A task that landed, its merge recorded at `at` by the merge agent through the board
    server, after a read of the merged head that said merge; `changed` names another `by`,
    `via`, `verdict` or `why`."""
    read = replace(
        READ,
        verdict=changed.get("verdict", "merge"),
        why=changed.get("why", WHY),
    )
    number = number_of(slug)
    pull = Pull(number=number, url=f"https://github.com/o/p/pull/{number}", title=slug)
    done = replace(
        MERGED,
        by=changed.get("by", "merger"),
        via=changed.get("via", "server"),
        at=at.astimezone(UTC),
    )
    landing = Landing(phase="ended", pull=pull, reads=(read,), merged=done)
    since = at.astimezone(UTC)
    return replace(record(slug, status="landed", since=since), landing=landing)


def last_digest(where: Workspace, monday: datetime) -> None:
    """The digest of `monday` went at 08:00 that day."""
    went = digest_store.Digested(
        monday=monday.date(), at=monday.astimezone(UTC), message="msg_0"
    )
    digest_store.write(where.state, went)


def looked(where: Workspace, host: str, at: datetime, owners: Inbox) -> str | None:
    return digest.step(where, Local(host=host, at=at), owners.transport())


@pytest.fixture(autouse=True)
def door_open(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(digest_message.door, "status", lambda: OPEN)


def test_the_digests_monday_is_the_newest_monday_0800_local_time() -> None:
    assert MONDAY.weekday() == 0
    minute = timedelta(minutes=1)
    assert week.monday_of(MONDAY - minute) == LAST_MONDAY
    assert week.monday_of(MONDAY) == MONDAY
    assert week.monday_of(MONDAY + timedelta(days=6, hours=15, minutes=59)) == MONDAY
    window = week.window_of(MONDAY, LAST_MONDAY)
    assert (window.monday, window.after, window.until) == (
        date(2026, 12, 7),
        LAST_MONDAY,
        MONDAY,
    )
    first = week.first_of(MONDAY + timedelta(days=5))
    assert (first.monday, first.after, first.until) == (
        date(2026, 12, 7),
        MONDAY,
        MONDAY,
    )


def test_the_first_look_with_no_record_sends_nothing_and_the_next_monday_tells_the_week_after(
    tmp_path: Path,
) -> None:
    """Decision 24: Lem reaches the Mac on Saturday 2026-12-05, with no `digest.json`; its
    first look sends nothing and marks Monday 2026-11-30 done at its 08:00. A task merged on
    Monday 2026-11-30 at 07:00 stays out of every digest; one merged on Thursday 2026-12-03 is
    in the digest of Monday 2026-12-07 08:00, which covers the 7 days from 2026-11-30 08:00."""
    where = workspace(tmp_path / "book")
    tasks.create(
        where.state, merged("before-the-week", LAST_MONDAY - timedelta(hours=1))
    )
    thursday = datetime(2026, 12, 3, 16, 0, tzinfo=ZONE)
    tasks.create(where.state, merged("on-thursday", thursday))
    owners = Inbox()
    saturday = datetime(2026, 12, 5, 10, 30, tzinfo=ZONE)
    assert looked(where, "macbook", saturday, owners) is None
    assert owners.taken == []
    saved = digest_store.read(where.state)
    assert (saved.monday, saved.at, saved.message, saved.pending) == (
        date(2026, 11, 30),
        LAST_MONDAY.astimezone(UTC),
        None,
        None,
    )
    assert looked(where, "macbook", MONDAY - timedelta(minutes=1), owners) is None
    assert owners.taken == []
    assert looked(where, "macbook", MONDAY, owners) is None
    [told] = owners.taken
    assert told["subject"] == (
        "book on macbook: 1 task merged in the week before Monday 2026-12-07"
    )
    assert "`on-thursday`" in str(told["body"])
    assert "before-the-week" not in str(told["body"])


def test_criterion_5_one_digest_for_each_machine_at_0800_and_none_after_a_restart(
    tmp_path: Path,
) -> None:
    """48 tasks merged on the MacBook in the week before Monday 2026-12-07 and 3 on the Mac
    mini: at 07:59 nothing goes; at 08:00 the MacBook's Inbox gets one digest of 48 tasks
    with the MacBook in its subject, and the Mac mini's its own of 3, with no task in both; the
    MacBook's server restarts at 08:05, and no second digest comes."""
    book, mini = workspace(tmp_path / "book"), workspace(tmp_path / "mini")
    first = LAST_MONDAY + timedelta(hours=1)
    on_book = [f"book-task-{n}" for n in range(48)]
    for number, slug in enumerate(on_book):
        tasks.create(book.state, merged(slug, first + timedelta(hours=3 * number)))
    tasks.create(book.state, merged("told-last-week", first - timedelta(hours=2)))
    tasks.create(book.state, record("still-building", status="building"))
    on_mini = ("mini-task-1", "mini-task-2", "mini-task-3")
    for slug in on_mini:
        tasks.create(mini.state, merged(slug, first + timedelta(days=2)))
    for where in (book, mini):
        last_digest(where, LAST_MONDAY)
    book_inbox, mini_inbox = Inbox(), Inbox()
    assert looked(book, "macbook", MONDAY - timedelta(minutes=1), book_inbox) is None
    assert book_inbox.taken == []
    assert looked(book, "macbook", MONDAY, book_inbox) is None
    assert looked(mini, "mac-mini", MONDAY, mini_inbox) is None
    [told] = book_inbox.taken
    [mini_told] = mini_inbox.taken
    assert told["subject"] == (
        "book on macbook: 48 tasks merged in the week before Monday 2026-12-07"
    )
    assert mini_told["subject"] == (
        "mini on mac-mini: 3 tasks merged in the week before Monday 2026-12-07"
    )
    lines = [line for line in str(told["body"]).splitlines() if line.startswith("- ")]
    assert [line.split("`")[1] for line in lines] == on_book
    assert "told-last-week" not in str(told["body"])
    assert "still-building" not in str(told["body"])
    mini_lines = str(mini_told["body"]).splitlines()
    assert [line.split("`")[1] for line in mini_lines if line.startswith("- ")] == list(
        on_mini
    )
    assert told["project_path"] == str(book.checkout)
    assert len(str(told["body"]).encode()) < 16 * 1024
    assert looked(book, "macbook", MONDAY + timedelta(minutes=5), book_inbox) is None
    assert len(book_inbox.taken) == 1
    saved = digest_store.read(book.state)
    assert (saved.monday, saved.at, saved.pending) == (
        MONDAY.date(),
        MONDAY.astimezone(UTC),
        None,
    )


def test_a_restart_after_a_lost_reply_sends_the_kept_digest_again_and_the_inbox_gives_the_first(
    tmp_path: Path,
) -> None:
    """The Inbox took the digest at 08:00 and its reply was lost; a task merged at 08:02; at
    08:05 the restarted server sends the kept digest with its first key, and the Inbox gives the
    first message back. The task of 08:02 is in the next Monday's digest, and only there."""
    where = workspace(tmp_path / "book")
    last_digest(where, LAST_MONDAY)
    tasks.create(where.state, merged("before-eight", MONDAY - timedelta(hours=5)))
    owners = Inbox()
    owners.lose = True
    problem = looked(where, "macbook", MONDAY, owners)
    assert problem is not None
    assert problem.startswith("the weekly digest of book failed: ")
    assert digest_store.read(where.state).pending is not None
    tasks.create(where.state, merged("after-eight", MONDAY + timedelta(minutes=2)))
    owners.lose = False
    assert looked(where, "macbook", MONDAY + timedelta(minutes=5), owners) is None
    [told] = owners.taken
    assert "before-eight" in str(told["body"])
    assert "after-eight" not in str(told["body"])
    saved = digest_store.read(where.state)
    assert (saved.monday, saved.at, saved.message, saved.pending) == (
        MONDAY.date(),
        MONDAY.astimezone(UTC),
        "msg_1",
        None,
    )
    next_monday = MONDAY + timedelta(days=7)
    assert looked(where, "macbook", next_monday, owners) is None
    assert len(owners.taken) == 2
    assert "after-eight" in str(owners.taken[1]["body"])
    assert "before-eight" not in str(owners.taken[1]["body"])


def test_a_week_with_no_merge_sends_nothing_and_is_marked_done(tmp_path: Path) -> None:
    where = workspace(tmp_path / "book")
    last_digest(where, LAST_MONDAY)
    tasks.create(where.state, record("still-building", status="building"))
    owners = Inbox()
    assert looked(where, "macbook", MONDAY, owners) is None
    assert looked(where, "macbook", MONDAY + timedelta(hours=3), owners) is None
    assert owners.taken == []
    saved = digest_store.read(where.state)
    assert (saved.monday, saved.at, saved.message) == (
        MONDAY.date(),
        MONDAY.astimezone(UTC),
        None,
    )


def test_a_server_that_did_not_run_at_0800_sends_at_its_first_look_after_it(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "book")
    last_digest(where, LAST_MONDAY)
    tasks.create(where.state, merged("on-friday", MONDAY - timedelta(days=3)))
    owners = Inbox()
    wednesday = MONDAY + timedelta(days=2, hours=5)
    assert looked(where, "macbook", wednesday, owners) is None
    [told] = owners.taken
    assert "on-friday" in str(told["body"])
    assert digest_store.read(where.state).at == wednesday.astimezone(UTC)


def test_criterion_3_an_agents_merge_sends_nothing_before_the_next_digest_which_lists_it(
    tmp_path: Path,
) -> None:
    """The task `long-card-values-sit-well`, green and merged by the agent on Wednesday at
    14:10: the look at 14:15 sends no message, and Monday's digest lists it."""
    where = workspace(tmp_path / "book")
    last_digest(where, LAST_MONDAY)
    at = datetime(2026, 12, 2, 14, 10, tzinfo=ZONE)
    slug = "long-card-values-sit-well"
    tasks.create(where.state, merged(slug, at))
    owners = Inbox()
    assert looked(where, "macbook", at + timedelta(minutes=5), owners) is None
    assert owners.taken == []
    assert looked(where, "macbook", MONDAY, owners) is None
    [told] = owners.taken
    assert f"- `{slug}`: [#{number_of(slug)} {slug}]" in str(told["body"])
    assert (
        "merged by the merge agent through the board server; the merge agent's read said "
        f"merge: {WHY}"
    ) in str(told["body"])


def test_criterion_6_a_task_the_prune_kept_to_its_small_record_is_in_the_digest(
    tmp_path: Path,
) -> None:
    """With `state.keep_days = 1`, `long-card-values-sit-well`, merged on Tuesday, is kept to
    its small record on Sunday, and Monday's digest still says what merged and why."""
    where = workspace(tmp_path / "book")
    last_digest(where, LAST_MONDAY)
    slug = "long-card-values-sit-well"
    tuesday = datetime(2026, 12, 1, 11, 0, tzinfo=ZONE)
    made = merged(slug, tuesday)
    landing = made.landing
    assert landing is not None
    read = replace(landing.reads[0], review="merge-review-1.md")
    tasks.create(where.state, replace(made, landing=replace(landing, reads=(read,))))
    review = where.state / "tasks" / slug / "merge-review-1.md"
    review.write_text("The merge agent's review.\n", encoding="utf-8")
    sunday = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
    run.pruned(where.state, 1, "the test", sunday, dry=False)
    assert not review.exists()
    kept = tasks.read(where.state, slug).landing
    assert kept is not None
    assert kept.reads[0].review is None
    owners = Inbox()
    assert looked(where, "macbook", MONDAY, owners) is None
    [told] = owners.taken
    assert f"`{slug}`" in str(told["body"])
    assert f"the merge agent's read said merge: {WHY}" in str(told["body"])


def test_the_line_says_who_merged_and_through_what_then_the_reads_own_words() -> None:
    """Decision 11: the agent's merge, the owner's merge after a call, and his merge after "I
    review this one" on a read that said merge, which is said as his."""
    at = MONDAY - timedelta(days=1)
    agent = merged("agent-merge", at)
    called = merged(
        "after-a-call", at, by="owner", via="board", verdict="call", why="A look."
    )
    reviewed = merged("after-i-review", at, by="owner", via="board")
    assert merged_lines.line_of(agent).endswith(
        "merged by the merge agent through the board server; the merge agent's read said "
        f"merge: {WHY}"
    )
    assert merged_lines.line_of(called).endswith(
        "merged by the owner through the board; the merge agent's read said call: A look."
    )
    assert merged_lines.line_of(reviewed).endswith(
        "merged by the owner through the board; the merge agent's read said merge: "
        f"{WHY}"
    )
    landing = agent.landing
    assert landing is not None
    other_tip = replace(landing.reads[0], tip="2" * 40)
    unread = replace(agent, landing=replace(landing, reads=(other_tip,)))
    assert merged_lines.line_of(unread).endswith(
        "merged by the merge agent through the board server; no read of the merge agent "
        "on record."
    )
    assert landing.merged is not None
    assert landing.merged.merged_head == TIP


def test_the_line_of_a_call_on_a_moved_base_gives_its_reason_not_the_base_sentence() -> (
    None
):
    """The owner's merge of a call on `main` moved to 924d6c075: the line gives the merge
    agent's reason for the call, never the sentence of its call on the base."""
    after = merged(
        "after-a-moved-call", MONDAY - timedelta(days=1), by="owner", via="board"
    )
    landing = after.landing
    assert landing is not None
    read = merge_said.answered(BRIEFED, CALL, moved=True)
    line = merged_lines.line_of(replace(after, landing=replace(landing, reads=(read,))))
    assert line.endswith(
        f"merged by the owner through the board; the merge agent's read said call: {CALL_SAYS}"
    )
    assert BASE_SAYS not in line


def test_a_digest_fault_is_the_looks_problem_and_the_merge_questions_go_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Decision 19: the digest's record does not read; the look still reaches the merge
    question of the open task, its record names the digest's fault, and the server's log has
    the fault once while it stays the same."""
    from unit.landing.merges import opened
    from unit.task.spaces import SETTINGS

    where = workspace(tmp_path / "repo", SETTINGS + 'land = "owner"\n')
    tasks.create(where.state, opened())
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    (where.state / digest_store.RECORD).write_text("{", encoding="utf-8")
    handed: list[looking.Looked] = []

    def reconciled(_called: object, seen: looking.Looked, *_: object) -> InboxRecord:
        handed.append(seen)
        return InboxRecord(problem="the Inbox did not answer")

    monkeypatch.setattr(inbox_workspace.reconcile, "looked", reconciled)
    local = Local(host="macbook", at=MONDAY)
    link = "https://board.test.invalid"
    with caplog.at_level(logging.WARNING, logger=digest.__name__):
        found = inbox_workspace.tick(where, MONDAY, link, local=local)
        again = inbox_workspace.tick(where, MONDAY, link, local=local)
    assert len(handed) == 2
    assert found == again
    assert found.problem is not None
    own, fault = found.problem.split("; ", 1)
    assert own == "the Inbox did not answer"
    assert fault.startswith("the weekly digest of repo failed: ")
    assert [one.getMessage() for one in caplog.records] == [f"lem serve: {fault}"]


def test_the_digests_record_of_a_week_reads_back_whole(tmp_path: Path) -> None:
    where = workspace(tmp_path / "book")
    last_digest(where, LAST_MONDAY)
    raw = (where.state / digest_store.RECORD).read_bytes()
    assert msgspec.json.decode(raw) == {
        "monday": "2026-11-30",
        "at": "2026-11-30T07:00:00Z",
        "message": "msg_0",
    }
