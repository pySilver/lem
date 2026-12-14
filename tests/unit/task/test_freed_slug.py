"""A slug the wipe frees (task 5 of `docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`,
criterion 1): after the prune deleted the old `old-fix`, a new task may take its slug, while the
old task's plan stays in the plans folder and its end comment stays on the issue. The readers
tell the old task's leftovers from the new task's: a plan counts for a task only when the day its
name holds is not before the day the task opened (`lem task plan-file`, `building.slug_of`), and
a landing's end comment counts as the task's own only when it holds the task's own pull request
(`issues.comment.commented`); a drop's comment is known by its last line alone, as before; and a
feature's parts comment counts as its own only when it was made after the feature opened
(`issues.tick_due.written`)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.command import lem
from fakes.records import record
from lem.adapters.tracker_gh_facts import Checked, Comment, Issue
from lem.app.tasks import building
from lem.app.tasks.issues import comment, tick_due
from lem.app.tasks.issues.run import Run
from lem.records.landing.record import Landing, Pull
from lem.records.tickets import Ticket
from lem.store import tasks
from unit.task.spaces import made, result, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SLUG = "old-fix"
PATTERN = "YYYY-MM-DD-<slug>.md"
# The gone task's plan, written long before the new task of its slug opened (`fakes.records`
# MOMENT, 2026-11-25), and the new task's own, written on the day it opened.
OLD_PLAN = "2026-10-01-old-fix.md"
NEW_PLAN = "2026-11-25-old-fix.md"
REPO = "acme/shop"
NUMBER = 42
PULL = "https://github.com/acme/shop/pull/123"
OLD_PULL = "https://github.com/acme/shop/pull/12"
# The gone feature's parts comment, made long before the new feature of its slug opened, and the
# new feature's own, made after it opened (`fakes.records` MOMENT, 2026-11-25 10:00 UTC).
OLD_PARTS_AT = "2026-10-01T09:00:00Z"
NEW_PARTS_AT = "2026-11-25T11:00:00Z"


class Issues:
    """The issue's comments as GitHub gives them, and each comment posted."""

    def __init__(self, texts: tuple[str, ...]) -> None:
        self.found = tuple(Comment(id=one, text=text) for one, text in enumerate(texts))
        self.posted: list[str] = []
        self.edited: list[int] = []

    def origin(self) -> str:
        return REPO

    def who(self) -> str:
        return "owner"

    def issue(self, repo: str, number: int) -> Issue:
        return Issue(
            number=number,
            url=f"https://github.com/{repo}/issues/{number}",
            title="t",
            body="b",
            state="open",
        )

    def comments(self, repo: str, number: int) -> tuple[Comment, ...]:
        return self.found

    def check(self) -> Checked:
        return Checked()

    def assign(self, repo: str, number: int, login: str) -> str | None:
        return None

    def unassign(self, repo: str, number: int, login: str) -> None:
        return None

    def comment(self, repo: str, number: int, body: str) -> str:
        self.posted.append(body)
        return body

    def edit_comment(self, repo: str, comment: int, body: str) -> None:
        self.edited.append(comment)

    def close(self, repo: str, number: int) -> None:
        return None


def ended(state: Path, status: str) -> Record:
    """The new `old-fix`, with its issue, ended as `status` with its own pull
    request."""
    ticket = Ticket(tracker="github", id=f"#{NUMBER}", repo=REPO)
    landing = Landing(pull=Pull(number=123, url=PULL, title="Fix the old thing"))
    made = record(SLUG, status=status, ticket=ticket)
    return tasks.create(state, replace(made, landing=landing))


def end_comment(pull: str, word: str) -> str:
    """An end comment of a task of the slug, with the line of `pull`, ended with `word`."""
    return f"The work ended.\n\nThe pull request: {pull}, green when it was proposed.\n\nlem: {SLUG} {word}\n"


def test_a_plan_of_the_slug_written_before_the_task_opened_is_no_plan_of_it(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, SLUG, status="building")
    plans = where.checkout / "docs" / "plans"
    plans.mkdir(parents=True)
    (plans / OLD_PLAN).write_text("# the gone task's plan\n")
    every = tasks.every(where.state)

    ran = lem("task", "plan-file", SLUG, cwd=tmp_path)

    assert result(ran).get("found") is None
    assert building.slug_of(f"docs/plans/{OLD_PLAN}", every, PATTERN) is None
    (plans / NEW_PLAN).write_text("# the new task's plan\n")
    again = lem("task", "plan-file", SLUG, cwd=tmp_path)
    assert result(again)["found"] == f"docs/plans/{NEW_PLAN}"
    assert building.slug_of(f"docs/plans/{NEW_PLAN}", every, PATTERN) == SLUG


def test_an_end_comment_of_another_pull_request_is_not_the_tasks_own(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    landed = ended(where.state, "landed")
    issues = Issues((end_comment(OLD_PULL, "landed"),))
    run = Run(
        state=where.state,
        record=landed,
        every=(landed,),
        issues=issues,
        repo=REPO,
        number=NUMBER,
    )

    comment.commented(run, "land", "The work landed.")

    (posted,) = issues.posted
    assert posted.rstrip().endswith(f"lem: {SLUG} landed")
    now = tasks.read(where.state, SLUG)
    told = Issues((end_comment(OLD_PULL, "dropped"),))
    again = Run(
        state=where.state,
        record=now,
        every=(now,),
        issues=told,
        repo=REPO,
        number=NUMBER,
    )
    comment.commented(again, "drop", "The work was dropped.")
    assert told.posted == []


def test_a_parts_comment_of_the_slug_made_before_the_feature_opened_is_not_its_own(
    tmp_path: Path,
) -> None:
    feature = record(SLUG, status="building")
    marker = f"lem: {SLUG} parts"
    issues = Issues(())
    issues.found = (
        Comment(
            id=12, at=OLD_PARTS_AT, text=f"- [x] old-fix-1: the old part\n\n{marker}\n"
        ),
    )
    run = Run(
        state=tmp_path,
        record=feature,
        every=(feature,),
        issues=issues,
        repo=REPO,
        number=NUMBER,
    )
    body = f"- [ ] old-fix-1: the new part\n\n{marker}\n"

    tick_due.written(run, body, marker)

    assert issues.edited == []
    assert issues.posted == [body]
    issues.found = (
        *issues.found,
        Comment(
            id=13, at=NEW_PARTS_AT, text=f"- [ ] old-fix-1: a hand edit\n\n{marker}\n"
        ),
    )
    tick_due.written(run, body, marker)
    assert issues.edited == [13]
