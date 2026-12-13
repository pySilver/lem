"""`lem task open`: the first record, the owner's words written once, the ticket's claim and the
backlog item's claim."""

import threading
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.command import lem
from fakes.repo import RealRepo
from lem.app.tasks import open as opening
from lem.app.tasks.opening import Asked
from lem.kernel.errors import Refusal
from unit.task.spaces import SETTINGS, made, read, refusal, result, rows, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store.places import Workspace

GITHUB = f'{SETTINGS}[tracker]\nkind = "github"\n'
LINEAR = f'{SETTINGS}[tracker]\nkind = "linear"\n'


def opened(
    where: Workspace, slug: str = "gift-note", **words: str | bool | tuple[str, ...]
) -> str:
    """Open `slug` with `words` over the owner's plain ask; its status."""
    asked = msgspec.convert({"slug": slug, "ask": "add a gift note", **words}, Asked)
    return opening.opened(where.checkout, asked).status


@pytest.mark.parametrize("damage", ["bad-json", "wrong-task", "directory"])
def test_a_damaged_record_is_named_in_the_list_and_refuses_a_claim(
    tmp_path: Path,
    damage: str,
) -> None:
    where = workspace(tmp_path)
    opened(where)
    opened(where, "fix-export")
    damaged = where.state / "tasks/fix-export/task.json"
    if damage == "bad-json":
        damaged.write_text("{")
    elif damage == "wrong-task":
        other = where.state / "tasks/gift-note/task.json"
        damaged.write_bytes(other.read_bytes())
    else:
        damaged.unlink()
        damaged.mkdir()

    listed = lem("task", "list", cwd=where.checkout)
    claimed = lem(
        "task", "open", "third-task", "--ask", "add a flag", cwd=where.checkout
    )

    assert (listed.code, claimed.code) == (0, 1), (listed.stdout, claimed.stdout)
    assert [one["slug"] for one in rows(listed)] == ["gift-note"]
    assert str(damaged) in listed.stderr
    assert refusal(claimed)["code"] == "unread-task-record"
    assert str(damaged) in refusal(claimed)["why"]
    assert not (where.state / "tasks/third-task/task.json").exists()


def test_a_missing_record_beside_a_session_log_is_named_and_refuses_the_same_ticket(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, GITHUB)
    opened(where, "original", ticket="44", ticket_repo="o/r")
    folder = where.state / "tasks/original"
    (folder / "session-acts.jsonl").write_text('{"act": "open"}\n')
    (folder / "task.json").unlink()

    listed = lem("task", "list", cwd=where.checkout)
    claimed = lem(
        "task",
        "open",
        "second",
        "--ask",
        "fix type",
        "--ticket",
        "44",
        "--ticket-repo",
        "o/r",
        cwd=where.checkout,
    )

    assert listed.code == 0, listed.stdout
    assert rows(listed) == []
    assert str(folder / "task.json") in listed.stderr
    assert refusal(claimed)["code"] == "unread-task-record"
    assert str(folder / "task.json") in refusal(claimed)["why"]
    assert not (where.state / "tasks/second").exists()
    shown = refusal(lem("task", "show", "original", cwd=where.checkout))
    assert shown["code"] == "unread-task-record"


def test_the_same_words_again_are_a_retry_and_other_words_are_refused(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    opened(where)
    retry = opening.opened(
        where.checkout, Asked(slug="gift-note", ask="add  a gift note")
    )
    assert (retry.made, retry.status) == (False, "shaping")
    with pytest.raises(Refusal) as refused:
        opening.opened(where.checkout, Asked(slug="gift-note", ask="drop the footer"))
    assert refused.value.code == "task-exists"


def test_an_ended_task_keeps_its_slug(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    made(where, "gift-note", ask="add a gift note", status="landed")
    with pytest.raises(Refusal) as refused:
        opened(where)
    assert refused.value.code == "task-ended"


def test_an_open_after_a_task_that_is_gone_is_refused_and_nothing_is_made(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    made(where, "first", status="building")
    after = ("--after", "first", "--after", "old-fix")
    ran = lem("task", "open", "next-step", "--ask", "add a flag", *after, cwd=tmp_path)
    assert refusal(ran)["code"] == "after"
    assert not (where.state / "tasks" / "next-step").exists()


def test_a_backlog_item_is_claimed_by_an_open_task_and_a_gone_one_is_refused(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    (tmp_path / "docs" / "backlog").mkdir(parents=True)
    (tmp_path / "docs" / "backlog" / "a.md").write_text("# A\n", encoding="utf-8")
    opened(where, backlog_item="docs/backlog/a.md")
    with pytest.raises(Refusal) as held:
        opened(where, "other", backlog_item="docs/backlog/a.md")
    with pytest.raises(Refusal) as gone:
        opened(where, "third", backlog_item="docs/backlog/b.md")
    assert (held.value.code, gone.value.code) == ("item-held", "item-gone")


@pytest.mark.parametrize("ended", ["landed", "dropped", "answered"])
def test_a_backlog_item_an_ended_task_started_from_is_claimed_by_the_new_task(
    tmp_path: Path, ended: str
) -> None:
    where = workspace(tmp_path)
    item = "docs/backlog/a.md"
    (tmp_path / item).parent.mkdir(parents=True)
    (tmp_path / item).write_text("# A\n", encoding="utf-8")
    made(where, "first", status=ended, backlog_item=item)
    assert opened(where, backlog_item=item) == "shaping"
    assert read(where, "gift-note").task.backlog_item == item


def test_outside_a_repository_the_open_is_refused_and_nothing_is_made(
    tmp_path: Path,
) -> None:
    ran = lem("task", "open", "gift-note", "--ask", "add a gift note", cwd=tmp_path)
    assert ran.code == 1
    assert refusal(ran)["code"] == "no-repository"
    assert list(tmp_path.iterdir()) == []


def test_from_a_tasks_worktree_the_state_is_the_main_checkouts(tmp_path: Path) -> None:
    where = workspace(tmp_path / "main")
    git = where.checkout / ".git" / "worktrees" / "gift-note"
    git.mkdir(parents=True)
    (git / "commondir").write_text("../..\n", encoding="utf-8")
    worktree = where.lem / "worktrees" / "gift-note"
    worktree.mkdir(parents=True)
    (worktree / ".git").write_text(f"gitdir: {git}\n", encoding="utf-8")
    ran = lem("task", "open", "other", "--ask", "add a gift note", cwd=worktree)
    assert result(ran)["folder"] == str(where.state / "tasks" / "other")


def test_two_opens_at_one_moment_one_takes_the_ticket(tmp_path: Path) -> None:
    where = workspace(tmp_path, LINEAR)
    codes: list[str] = []

    def one(slug: str) -> None:
        try:
            opened(where, slug, ticket="MBZ-12")
            codes.append("opened")
        except Refusal as refused:
            codes.append(refused.code)

    both = [threading.Thread(target=one, args=(slug,)) for slug in ("first", "second")]
    for thread in both:
        thread.start()
    for thread in both:
        thread.join(timeout=30)
    assert sorted(codes) == ["opened", "ticket-held"]


def test_a_branch_origin_has_is_refused_before_the_task_is_written(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"one\n"})
    where = workspace(repo.checkout)
    repo.outside_commit("fix/gift-note", {"THEIRS.md": b"x\n"})
    with pytest.raises(Refusal) as refused:
        opened(where)
    assert refused.value.code == "branch-taken"
    with pytest.raises(Refusal) as named:
        opened(where, "other", branch="fix/gift-note")
    assert named.value.code == "branch-taken"
    assert not (where.state / "tasks" / "gift-note").exists()
    assert not (where.state / "tasks" / "other").exists()
    assert opened(where, "gift-card") == "shaping"


@pytest.mark.parametrize("branch", ["main", "release"])
def test_a_branch_that_is_the_base_or_protected_is_refused_at_the_open_with_no_record(
    tmp_path: Path, branch: str
) -> None:
    """Criterion 1 (C063): with no origin, so that origin's check cannot refuse it first."""
    where = workspace(tmp_path, f'{SETTINGS}protected = ["release"]\n')
    with pytest.raises(Refusal) as refused:
        opened(where, branch=branch)
    assert refused.value.code == "protected"
    assert not (where.state / "tasks" / "gift-note").exists()
