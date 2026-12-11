"""`lem task open`: the first record, the owner's words written once, the ticket in its one form
and its claim, the backlog item's claim, the night, the queue, and the dropped task a new one goes
on from."""

import threading
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.command import lem
from fakes.records import MOMENT
from fakes.repo import RealRepo, run_git
from lem.app.tasks import open as opening
from lem.app.tasks.opening import Asked
from lem.kernel.errors import Refusal
from lem.records.tickets import Ticket, TicketStep
from lem.store import tasks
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


def test_a_task_opens_shaping_with_his_words_and_its_release(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    assert opened(where) == "shaping"
    task = read(where, "gift-note").task
    assert (task.ask, task.status, task.mode) == (
        "add a gift note",
        "shaping",
        "with-owner",
    )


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


def test_a_folder_left_before_its_first_record_is_an_empty_slot(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    folder = where.state / "tasks/half-made"
    folder.mkdir(parents=True)
    (folder / "task.lock").touch()
    (folder / ".task.json.x1y2").write_text("{")

    listed = lem("task", "list", cwd=where.checkout)

    assert (listed.code, rows(listed), listed.stderr) == (0, [], "")
    assert opened(where) == "shaping"


def test_a_tasks_folder_lem_cannot_list_refuses_with_its_repair(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    opened(where)
    folder = where.state / "tasks"
    folder.chmod(0)
    try:
        claimed = lem("task", "open", "third", "--ask", "fix type", cwd=where.checkout)
    finally:
        folder.chmod(0o755)

    found = refusal(claimed)
    assert found["code"] == "unread-task-record"
    assert str(folder) in found["why"]
    assert str(folder) in found["fix"]
    assert not (folder / "third").exists()


def test_an_unknown_task_points_to_the_list_and_board_needs_a_session(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    opened(where)
    opened(where, "fix-export")

    missing = refusal(lem("task", "show", "unknown", cwd=tmp_path))
    assert missing == {
        "code": "no-task",
        "why": "no task unknown here",
        "fix": "lem task list names the tasks",
    }
    assert {task["slug"] for task in rows(lem("task", "list", cwd=tmp_path))} == {
        "gift-note",
        "fix-export",
    }
    board = refusal(lem("board", cwd=tmp_path))
    assert board["code"] == "no-session"
    assert "no companion can open" in board["why"]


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


def test_empty_words_are_refused(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    with pytest.raises(Refusal) as refused:
        opening.opened(where.checkout, Asked(slug="gift-note", ask="  "))
    assert refused.value.code == "ask"


@pytest.mark.parametrize(
    "slug", ["Gift-note", "gift_note", "gift--note", "../gift-note"]
)
def test_an_invalid_slug_opens_no_task(tmp_path: Path, slug: str) -> None:
    where = workspace(tmp_path)
    ran = lem("task", "open", slug, "--ask", "add a gift note", cwd=where.checkout)
    found = refusal(ran)
    assert found["code"] == "slug"
    assert "joined by hyphens" in found["fix"]
    assert tasks.every(where.state) == ()


def test_a_project_with_no_tracker_takes_no_ticket_and_says_how_to_add_one(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    with pytest.raises(Refusal) as refused:
        opened(where, ticket="MBZ-12")
    assert refused.value.code == "no-tracker"
    assert "[tracker]" in refused.value.fix or "[tracker]" in refused.value.why


@pytest.mark.parametrize("given", ["42", "#42", "#042"])
def test_an_issue_is_its_number_after_a_hash_in_one_saved_form(
    tmp_path: Path, given: str
) -> None:
    where = workspace(tmp_path, GITHUB)
    opened(where, ticket=given, ticket_repo="owner/project")
    ticket = read(where, "gift-note").task.ticket
    assert ticket == Ticket(tracker="github", id="#42", repo="owner/project")


@pytest.mark.parametrize("given", ["MBZ-12", "0", "#0", "forty"])
def test_github_refuses_a_linear_id_and_no_number(tmp_path: Path, given: str) -> None:
    where = workspace(tmp_path, GITHUB)
    with pytest.raises(Refusal) as refused:
        opened(where, ticket=given, ticket_repo="owner/project")
    assert refused.value.code == "ticket"


def test_an_issue_keeps_its_repository_and_another_tracker_takes_none(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, GITHUB)
    with pytest.raises(Refusal) as missing:
        opened(where, ticket="42")
    with pytest.raises(Refusal) as alone:
        opened(where, ticket_repo="owner/project")
    linear = workspace(tmp_path / "linear", LINEAR)
    with pytest.raises(Refusal) as other:
        opened(linear, ticket="MBZ-12", ticket_repo="owner/project")
    assert {missing.value.code, alone.value.code, other.value.code} == {"ticket-repo"}


def test_linear_refuses_a_number_and_keeps_its_own_form(tmp_path: Path) -> None:
    where = workspace(tmp_path, LINEAR)
    opened(where, ticket="mbz-12")
    assert read(where, "gift-note").task.ticket == Ticket(tracker="linear", id="MBZ-12")
    with pytest.raises(Refusal):
        opened(where, "other", ticket="42")


def test_a_landed_task_keeps_its_ticket_and_the_refusal_names_it(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, LINEAR)
    ticket = Ticket(tracker="linear", id="MBZ-12")
    made(where, "first", status="landed", ticket=ticket)
    with pytest.raises(Refusal) as refused:
        opened(where, ticket="MBZ-12")
    assert refused.value.code == "ticket-landed"
    assert "first" in refused.value.why


def test_an_ended_task_that_still_owes_holds_the_ticket_and_the_refusal_names_the_step(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, GITHUB)
    ticket = Ticket(tracker="github", id="#42", repo="owner/project")
    made(where, "first", status="dropped", ticket=ticket)
    with pytest.raises(Refusal) as refused:
        opened(where, ticket="42", ticket_repo="owner/project")
    assert refused.value.code == "ticket-owed"
    assert "lem issue drop first" in refused.value.fix


def test_a_ticket_given_back_goes_to_the_new_task(tmp_path: Path) -> None:
    where = workspace(tmp_path, LINEAR)
    step = TicketStep(act="dropped", at=MOMENT)
    ticket = Ticket(tracker="linear", id="MBZ-12", steps=(step,))
    made(where, "first", status="dropped", ticket=ticket)
    assert opened(where, ticket="MBZ-12") == "shaping"


def test_an_open_task_holds_its_ticket(tmp_path: Path) -> None:
    where = workspace(tmp_path, LINEAR)
    made(
        where, "first", status="building", ticket=Ticket(tracker="linear", id="MBZ-12")
    )
    with pytest.raises(Refusal) as refused:
        opened(where, ticket="MBZ-12")
    assert refused.value.code == "ticket-held"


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


def test_a_tracked_backlog_link_cannot_claim_its_target(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"# Read me\n"})
    where = workspace(repo.checkout)
    path = "docs/backlog/install.md"
    link = where.checkout / path
    link.parent.mkdir(parents=True)
    link.symlink_to("../../README.md")
    run_git(where.checkout, "add", "--", path)
    run_git(where.checkout, "commit", "-m", "Track the backlog link")

    with pytest.raises(Refusal) as caught:
        opened(where, backlog_item=path)
    assert caught.value.code == "item-path"
    assert (where.checkout / "README.md").read_bytes() == b"# Read me\n"


def test_a_night_task_runs_alone_from_its_opening(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    opened(where, night="2026-11-25")
    task = read(where, "gift-note").task
    assert (task.mode, str(task.night)) == ("alone", "2026-11-25")
    with pytest.raises(Refusal) as refused:
        opened(where, "other", night="25.11.2026")
    assert refused.value.code == "night"


def test_after_queues_the_task_and_plan_only_is_kept(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    assert opened(where, after=("first",), plan_only=True) == "queued"
    task = read(where, "gift-note").task
    assert (task.after, task.plan_only) == (("first",), True)


def test_a_resumed_task_takes_the_ticket_of_the_task_it_goes_on_from_and_no_other(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, LINEAR)
    ticket = Ticket(tracker="linear", id="MBZ-12")
    made(where, "first", status="dropped", ticket=ticket)
    opened(where, "first-2", origin="first")
    assert read(where, "first-2").task.ticket == ticket
    with pytest.raises(Refusal) as again:
        opened(where, "first-3", origin="first")
    with pytest.raises(Refusal) as open_one:
        opened(where, "other", origin="first-2")
    assert (again.value.code, open_one.value.code) == ("resumed", "from")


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


def test_his_words_with_a_line_separator_read_back_as_one_ask(tmp_path: Path) -> None:
    workspace(tmp_path)
    words = "add a gift note\u2028and a card"
    lem("task", "open", "gift-note", "--ask", words, cwd=tmp_path)
    shown = result(lem("task", "show", "gift-note", cwd=tmp_path))
    assert shown["ask"] == words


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


def test_one_issue_is_one_task_whatever_the_case_of_its_repository(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, GITHUB)
    opened(where, "first", ticket="42", ticket_repo="ACME/shop")
    with pytest.raises(Refusal) as refused:
        opened(where, "second", ticket="42", ticket_repo="acme/shop")
    assert refused.value.code == "ticket-held"


def test_the_same_slug_and_words_with_another_ticket_are_no_retry(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, LINEAR)
    opened(where, ticket="MBZ-12")
    assert opened(where, ticket="mbz-12") == "shaping"
    with pytest.raises(Refusal) as refused:
        opened(where, ticket="MBZ-13")
    assert refused.value.code == "task-exists"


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


def test_no_origin_is_said_with_the_fix_and_the_task_opens(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"one\n"})
    where = workspace(repo.checkout)
    run_git(repo.checkout, "remote", "remove", "origin")
    ran = lem(
        "task", "open", "gift-note", "--ask", "add a gift note", cwd=repo.checkout
    )
    assert ran.code == 0
    warning = result(ran)["said"]
    assert "no Git remote named origin" in warning
    assert "git remote add origin URL" in warning
    assert "did not answer" not in warning
    assert read(where, "gift-note").task.status == "shaping"


def test_an_origin_that_does_not_answer_is_said_and_the_task_opens(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"one\n"})
    where = workspace(repo.checkout)
    run_git(repo.checkout, "remote", "set-url", "origin", str(tmp_path / "gone.git"))
    ran = lem(
        "task", "open", "gift-note", "--ask", "add a gift note", cwd=repo.checkout
    )
    assert ran.code == 0
    warning = result(ran)["said"]
    assert "origin did not answer" in warning
    assert "git remote add origin" not in warning
    assert read(where, "gift-note").task.status == "shaping"


def test_a_reviewers_item_as_the_ask_is_claimed_and_a_gone_one_is_refused(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path)
    item = ".lem/state/backlog/gift-note.md"
    (tmp_path / item).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / item).write_text("# Gift note\n", encoding="utf-8")
    opening.opened(where.checkout, Asked(slug="gift-note", ask=item))
    assert read(where, "gift-note").task.backlog_item == item
    gone = ".lem/state/backlog/dropped.md"
    with pytest.raises(Refusal) as refused:
        opening.opened(where.checkout, Asked(slug="other", ask=f"{tmp_path}/{gone}"))
    assert refused.value.code == "item-gone"


def test_only_a_bare_path_claims_a_reviewer_item_from_the_ask(tmp_path: Path) -> None:
    where = workspace(tmp_path)
    item = ".lem/state/backlog/gift-note.md"
    path = where.checkout / item
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# Gift note\n", encoding="utf-8")

    opening.opened(where.checkout, Asked(slug="gift-note", ask=item))
    opening.opened(where.checkout, Asked(slug="discuss-note", ask=f"Discuss {item}"))

    assert read(where, "gift-note").task.backlog_item == item
    assert read(where, "discuss-note").task.backlog_item is None


def test_a_path_outside_the_checkout_or_a_gone_item_cannot_take_a_claim(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    outside = tmp_path / "outside.md"
    outside.write_text("# An item in another place\n")
    absent = "docs/backlog/gone.md"
    for path, code in ((str(outside), "item-path"), (absent, "item-gone")):
        with pytest.raises(Refusal) as refused:
            opening.opened(
                where.checkout, Asked(slug="gift-note", ask=path, backlog_item=path)
            )
        assert refused.value.code == code
        assert tasks.every(where.state) == ()
    opening.opened(where.checkout, Asked(slug="gift-note", ask=absent))
    assert read(where, "gift-note").task.backlog_item is None


@pytest.mark.parametrize(
    ("ask", "held"),
    [
        ("docs/backlog/date.md", "docs/backlog/date.md"),
        (
            "Reject datetime start and end (docs/backlog/date.md)",
            "docs/backlog/date.md",
        ),
        ("like docs/backlog/date.md and docs/backlog/time.md", None),
        ("see docs/other/date.md", None),
        ("fix docs/backlog/gone.md", None),
    ],
    ids=["path-alone", "in-words", "two-items", "not-backlog", "no-file"],
)
def test_the_one_tracked_backlog_item_his_words_name_is_the_tasks_item(
    tmp_path: Path, ask: str, held: str | None
) -> None:
    where = workspace(tmp_path)
    for name in ("docs/backlog/date.md", "docs/backlog/time.md", "docs/other/date.md"):
        (where.checkout / name).parent.mkdir(parents=True, exist_ok=True)
        (where.checkout / name).write_text("# An item\n")
    opened(where, ask=ask)
    assert read(where, "gift-note").task.backlog_item == held


@pytest.mark.parametrize(
    ("ask", "held"),
    [
        ("docs/backlog/fix special cases.md", "docs/backlog/fix special cases.md"),
        ("  docs/backlog/fix special cases.md\n", "docs/backlog/fix special cases.md"),
        ("docs/backlog/the owner's receipt.md", "docs/backlog/the owner's receipt.md"),
        ("docs/backlog/no such item.md", None),
        ("docs/other/fix special cases.md", None),
    ],
    ids=["space", "trimmed", "quote", "no-file", "not-backlog"],
)
def test_an_item_whose_whole_ask_is_its_path_is_the_tasks_item_whatever_its_name(
    tmp_path: Path, ask: str, held: str | None
) -> None:
    """Decision 10 of task board-quirks-copy-mark-and-spacing: the board's start line of an
    item whose name has a space or a quote, run alone, claims that item, where the path among
    words found only its last word (`cases.md`)."""
    where = workspace(tmp_path)
    for name in (
        "docs/backlog/fix special cases.md",
        "docs/backlog/the owner's receipt.md",
        "docs/other/fix special cases.md",
    ):
        (where.checkout / name).parent.mkdir(parents=True, exist_ok=True)
        (where.checkout / name).write_text("# An item\n")
    opened(where, ask=ask)
    assert read(where, "gift-note").task.backlog_item == held
