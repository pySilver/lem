"""The owner's answer "merge with the findings filed" when origin refuses the push of the items,
on real git in a throwaway repository (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`,
task 5; criterion 8, its case): a hook of origin refuses the push of the branch, so nothing
merges, no answer is kept, the stop still holds, and its hold says the push's refusal in git's
words, which the owner reads in his Inbox. Once origin takes pushes again, a second answer
writes no item twice, pushes the commit of the items that is there, and keeps the answer. The
rule's other inputs are unit cases (`tests/unit/landing/test_stop_merge.py`)."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.owner_turns import heard
from fakes.repo import RealRepo, git_env, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.app import wiring
from lem.app.landing import stop_answer
from lem.app.tasks import where
from lem.kernel.errors import Refusal
from lem.model.landing import review_run
from lem.ports.place import Place
from lem.records.holds import Blocked
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.test_review_stop import SLUG, WHY
from unit.landing.test_stop_merge import (
    GREEN_ITEM,
    ITEMS,
    MESSAGE,
    PICTURES_ITEM,
    stopped,
)
from unit.landing.worlds import BRANCH, MOMENT
from unit.task.spaces import SETTINGS, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store.places import Workspace

SAID = "the branch is frozen by a rule of the team"
HOOK = f"#!/bin/sh\necho '{SAID}' >&2\nexit 1\n"
EXISTING = (
    b"---\nworth: later\nwhere: src/lem/model/landing/green.py:changed\n---\n"
    b"# an open change ask does not stop a green pull request\n\n"
    b"changed leaves out every change for which owners_change is true\n"
)


def landed(
    tmp_path: Path, extra: dict[str, bytes] | None = None
) -> tuple[RealRepo, Workspace, str]:
    """A repository whose `main` is on origin, the task's branch one commit over it in its
    worktree, and the task stopped at round 3 with that commit reviewed."""
    files = {
        "login.py": b"enabled = True\n",
        ".lem/settings.toml": SETTINGS.encode(),
        **(extra or {}),
    }
    repo = RealRepo.init(tmp_path / "repo", files)
    space = workspace(repo.checkout)
    path = where.worktree(space, SLUG)
    run_git(
        repo.checkout, "worktree", "add", "--quiet", "-b", BRANCH, str(path), "main"
    )
    write(path, {"login.py": b"enabled = False\n"})
    run_git(path, "commit", "--quiet", "--all", "--message", "fix: the login")
    tip = run_git(path, "rev-parse", "HEAD")
    tasks.create(space.state, stopped(tip))
    return repo, space, tip


def ports_of(repo: RealRepo, home: Path) -> wiring.Ports:
    """Real git over the repository, and the forge over its origin."""
    place = Place(checkout=repo.checkout, home=home, environ=git_env())
    return wiring.Ports(
        git=git_cli.bind(place),
        forge=LocalForge(remote=repo),
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )


def test_criterion_8_a_push_origin_refuses_merges_nothing_and_the_hold_says_gits_words(
    tmp_path: Path,
) -> None:
    repo, space, tip = landed(tmp_path)
    hook = repo.origin / "hooks" / "pre-receive"
    hook.write_text(HOOK)
    hook.chmod(0o755)
    ports = ports_of(repo, tmp_path / "home")
    with pytest.raises(Refusal) as error:
        stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    assert error.value.code == "git-refused"
    assert SAID in error.value.why
    record = tasks.read(space.state, SLUG)
    landing = record.landing or Landing()
    assert repo.head_of(BRANCH) is None
    assert landing.answers == ()
    assert review_run.stop(landing) is not None
    hold = record.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why.startswith(
        f"{WHY}; the answer merge with the findings filed was refused, and nothing merged: "
        f"git refused the push of {BRANCH}: "
    )
    assert SAID in hold.why
    worktree = where.worktree(space, SLUG)
    items = run_git(worktree, "rev-parse", "HEAD")
    assert run_git(worktree, "log", "-1", "--format=%s") == MESSAGE
    assert run_git(worktree, "rev-parse", "HEAD~1") == tip
    listed = run_git(worktree, "diff", "--name-only", tip, items).splitlines()
    assert sorted(listed) == sorted(ITEMS)

    # origin takes pushes again: the second answer pushes the commit that is there
    hook.unlink()
    stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    after = tasks.read(space.state, SLUG)
    landing = after.landing or Landing()
    assert run_git(worktree, "rev-parse", "HEAD") == items
    assert repo.head_of(BRANCH) == items
    assert [(one.round, one.answer, one.tip) for one in landing.answers] == [
        (3, "merge", items)
    ]
    assert after.task.hold is None
    assert [one.path for one in landing.filed] == list(ITEMS)


def refused_push(repo: RealRepo, space: Workspace, ports: wiring.Ports) -> None:
    """Leave the filed items on the branch after origin refuses its push."""
    hook = repo.origin / "hooks" / "pre-receive"
    hook.write_text(HOOK)
    hook.chmod(0o755)
    with pytest.raises(Refusal) as error:
        stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    assert error.value.code == "git-refused"
    hook.unlink()


def commit_nothing(worktree: Path) -> None:
    """Append an empty commit even if the refused item commit left files staged."""
    run_git(
        worktree,
        "commit",
        "--quiet",
        "--only",
        "--allow-empty",
        "-m",
        "test: no change",
    )


@pytest.mark.parametrize("filed", [False, True])
def test_merge_refuses_an_unreviewed_commit_before_it_writes_or_pushes(
    tmp_path: Path, *, filed: bool
) -> None:
    repo, space, _ = landed(tmp_path)
    ports = ports_of(repo, tmp_path / "home")
    if filed:
        refused_push(repo, space, ports)
    worktree = where.worktree(space, SLUG)
    write(worktree, {"login.py": b"enabled = user.is_active\n"})
    run_git(worktree, "commit", "--quiet", "--all", "-m", "fix: require an active user")
    changed = run_git(worktree, "rev-parse", "HEAD")
    with pytest.raises(Refusal) as error:
        stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    assert error.value.code == "stale-tip"
    assert repo.head_of(BRANCH) is None
    assert run_git(worktree, "rev-parse", "HEAD") == changed
    assert all((worktree / item).is_file() == filed for item in ITEMS)
    record = tasks.read(space.state, SLUG)
    assert not (record.landing or Landing()).answers
    assert isinstance(record.task.hold, Blocked)
    assert f"lem land answer {SLUG} --round 3 repair" in error.value.fix


@pytest.mark.parametrize("change", ["none", "edited-item", "empty-commit"])
def test_merge_after_a_commit_hook_refusal_only_accepts_the_items_it_wrote(
    tmp_path: Path, change: str
) -> None:
    from lem.app.landing.world import gather
    from lem.model.landing import checks
    from lem.model.landing.world import Due

    repo, space, _ = landed(tmp_path)
    ports = ports_of(repo, tmp_path / "home")
    hook = repo.checkout / ".git" / "hooks" / "commit-msg"
    hook.write_text(HOOK)
    hook.chmod(0o755)
    with pytest.raises(Refusal) as error:
        stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    assert error.value.code == "commit"
    hook.unlink()
    worktree = where.worktree(space, SLUG)
    if change == "edited-item":
        item = worktree / GREEN_ITEM
        item.write_text(item.read_text() + "\nOther content.\n")
    run_git(
        worktree, "commit", "--quiet", "-m", "docs: file review findings", "--", *ITEMS
    )
    if change == "empty-commit":
        commit_nothing(worktree)
    manual = run_git(worktree, "rev-parse", "HEAD")
    if change != "none":
        with pytest.raises(Refusal) as stale:
            stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
        assert stale.value.code == "stale-tip"
        assert repo.head_of(BRANCH) is None
        return

    stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    assert repo.head_of(BRANCH) == manual
    record = tasks.read(space.state, SLUG)
    checked = (record.landing or Landing()).checked
    assert checked is not None and checked.items_after == ()
    assert isinstance(
        checks.holds(record, gather(ports, space, record, MOMENT, fetch=False)), Due
    )


def test_merge_refuses_rewritten_content_at_a_recorded_item_path(
    tmp_path: Path,
) -> None:
    repo, space, reviewed = landed(tmp_path)
    ports = ports_of(repo, tmp_path / "home")
    refused_push(repo, space, ports)
    worktree = where.worktree(space, SLUG)
    run_git(worktree, "reset", "--soft", reviewed)
    item = worktree / GREEN_ITEM
    item.write_text(item.read_text() + "\nOther content.\n")
    run_git(worktree, "commit", "--quiet", "-m", "docs: replace an item", "--", *ITEMS)

    with pytest.raises(Refusal) as error:
        stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)

    assert error.value.code == "stale-tip"
    assert repo.head_of(BRANCH) is None


@pytest.mark.parametrize("empty_at", ["none", "before", "between", "after"])
def test_repair_after_a_commit_hook_refusal_keeps_the_manually_committed_items(
    tmp_path: Path, empty_at: str
) -> None:
    from lem.app.landing import review_repair
    from lem.app.landing.world import gather
    from lem.model.landing import review_fix

    repo, space, _ = landed(tmp_path)
    ports = ports_of(repo, tmp_path / "home")
    hook = repo.checkout / ".git" / "hooks" / "commit-msg"
    hook.write_text(HOOK)
    hook.chmod(0o755)
    with pytest.raises(Refusal) as error:
        stop_answer.run(space.checkout, SLUG, (3, "merge"), ports, hear=heard)
    assert error.value.code == "commit"
    hook.unlink()
    worktree = where.worktree(space, SLUG)
    remaining = ITEMS
    if empty_at == "between":
        run_git(
            worktree,
            "commit",
            "--quiet",
            "-m",
            "docs: file one finding",
            "--",
            ITEMS[0],
        )
        remaining = ITEMS[1:]
    if empty_at in {"before", "between"}:
        commit_nothing(worktree)
    run_git(
        worktree,
        "commit",
        "--quiet",
        "-m",
        "docs: file review findings",
        "--",
        *remaining,
    )
    if empty_at == "after":
        commit_nothing(worktree)

    said = stop_answer.run(space.checkout, SLUG, (3, "repair"), ports, hear=heard)

    assert repo.head_of(BRANCH) is None
    record = tasks.read(space.state, SLUG)
    landing = record.landing or Landing()
    assert landing.answers[-1].kept_paths == ITEMS
    assert said.following is not None
    assert all(item in (said.following.why or "") for item in ITEMS)
    next_job = review_repair.following(space.state, record)
    assert next_job == said.following
    seen = gather(ports, space, record, MOMENT, fetch=False)
    assert review_fix.holds(record, seen).why == (
        "the owner asked for the fix of review round 3 before another review"
    )


@pytest.mark.parametrize("rebase", [False, True])
def test_repair_after_a_refused_push_still_needs_the_fix_after_no_code_change(
    tmp_path: Path, *, rebase: bool
) -> None:
    from lem.app.landing.world import gather
    from lem.model.landing import review_fix

    repo, space, _ = landed(tmp_path)
    ports = ports_of(repo, tmp_path / "home")
    refused_push(repo, space, ports)
    stop_answer.run(space.checkout, SLUG, (3, "repair"), ports, hear=heard)
    record = tasks.read(space.state, SLUG)
    worktree = where.worktree(space, SLUG)
    if rebase:
        base = repo.outside_commit("main", {"new.py": b"an unrelated base change\n"})
        run_git(worktree, "fetch", "--quiet", "origin")
        run_git(worktree, "rebase", "--quiet", base)
        landing = record.landing or Landing()
        record = replace(
            record,
            landing=replace(
                landing, archived=(*landing.archived, *landing.reviews), reviews=()
            ),
        )
    else:
        run_git(worktree, "commit", "--quiet", "--allow-empty", "-m", "test: no change")

    seen = gather(ports, space, record, MOMENT, fetch=False)
    assert review_fix.holds(record, seen).why == (
        "the owner asked for the fix of review round 3 before another review"
    )
    write(worktree, {"login.py": b"enabled = user.is_active\n"})
    run_git(worktree, "commit", "--quiet", "--all", "-m", "fix: require an active user")
    fixed = gather(ports, space, record, MOMENT, fetch=False)
    assert (
        review_fix.holds(record, fixed).why
        == "the branch changed after the stopped review"
    )


def test_repair_after_a_refused_push_keeps_an_existing_backlog_item(
    tmp_path: Path,
) -> None:
    repo, space, _ = landed(tmp_path, {GREEN_ITEM: EXISTING})
    ports = ports_of(repo, tmp_path / "home")
    refused_push(repo, space, ports)
    said = stop_answer.run(space.checkout, SLUG, (3, "repair"), ports, hear=heard)
    landing = tasks.read(space.state, SLUG).landing or Landing()
    assert landing.answers[-1].kept_paths == (PICTURES_ITEM,)
    assert said.following is not None
    assert GREEN_ITEM not in (said.following.why or "")
    assert GREEN_ITEM not in (said.say or "")
