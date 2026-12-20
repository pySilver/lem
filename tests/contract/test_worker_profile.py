"""A Codex worker's write profile against the installed `codex` (criterion 5 of the plan
`2026-12-10-codex-can-drive-a-task`): a worker commits in its own worktree, and writes no file of
the main checkout or of another task's worktree, by itself or through `lem fence`.

Each case runs `codex sandbox` with the profile Lem builds (`seat_profile`), in a throwaway
repository with two linked worktrees under `.lem/worktrees/`, as Lem makes them. `codex sandbox`
runs no model. A case skips where no `codex` is on the PATH.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from fakes.command import lem
from fakes.repo import RealRepo, git_env, run_git
from lem.adapters import seat_profile
from lem.cli.seat import run as seat_cli
from lem.kernel.errors import Refusal
from lem.store import places


def repository(tmp_path: Path) -> tuple[RealRepo, Path, Path, seat_profile.Reach]:
    """A repository whose state is Lem's, the task's worktree and a second task's, and the
    task's reach; the task's branch packed, so its loose ref has no folder until Lem makes one."""
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"base\n"})
    trees = repo.checkout / ".lem/worktrees"
    run_git(
        repo.checkout, "worktree", "add", "-q", "-b", "feat/one", str(trees / "one")
    )
    run_git(
        repo.checkout, "worktree", "add", "-q", "-b", "feat/two", str(trees / "two")
    )
    run_git(repo.checkout, "pack-refs", "--all")
    task = places.state_of(repo.checkout) / "tasks/one"
    task.mkdir(parents=True)
    reach = seat_profile.reach_of(trees / "one", task, git_env())
    return repo, trees / "one", trees / "two", seat_profile.prepared(reach)


def scratch(tmp_path: Path) -> dict[str, str]:
    """The environment of a worker: its own temporary folder, as `seat_process.run` gives it,
    and no ancestor of the repository, which the run's TMPDIR is."""
    folder = tmp_path / "scratch"
    folder.mkdir(exist_ok=True)
    return {**git_env(), "TMPDIR": str(folder)}


def sandboxed(reach: seat_profile.Reach, cwd: Path, *argv: str) -> int:
    """The exit of `argv` in `codex sandbox` with the worker's profile, in a worker's
    environment (`scratch`) beside the repository's folder."""
    table = seat_profile.filesystem(reach)
    words = ["codex", "sandbox", "-P", seat_profile.NAME]
    words.extend(seat_profile.config(table, network=False))
    ran = subprocess.run(
        [*words, "-C", str(cwd), "--", *argv],
        cwd=cwd,
        env=scratch(Path(reach.common).parents[2]),
        capture_output=True,
        check=False,
        timeout=120,
    )
    return ran.returncode


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("one.probe-1", id="own"),
        pytest.param("two.probe-1", id="other-task"),
        pytest.param("one.probe-2", id="symlink"),
        pytest.param("one.probe-3", id="plain-folder"),
        pytest.param("one.probe-4", id="on-branch"),
        pytest.param("one.probe-1/../two", id="parent"),
    ],
)
def test_a_codex_worker_commits_in_its_worktree_and_writes_nothing_of_the_checkout(
    tmp_path: Path,
    name: str,
) -> None:
    repo, tree, other, reach = repository(tmp_path)
    probe = tree.parent / "one.probe-1"
    run_git(tree, "worktree", "add", "--detach", str(probe))
    run_git(tree, "worktree", "add", "--detach", str(tree.parent / "two.probe-1"))
    (tree.parent / "one.probe-2").symlink_to(other, target_is_directory=True)
    (tree.parent / "one.probe-3").mkdir()
    run_git(tree, "worktree", "add", "-b", "third", str(tree.parent / "one.probe-4"))
    call = seat_cli.Call(slug="one", role="tester", brief="test", probe=name)
    if name != probe.name:
        with pytest.raises(Refusal, match="probe"):
            seat_cli.access_of(call, tree, Path(reach.task))
        return
    access = seat_cli.access_of(call, tree, Path(reach.task))
    assert access.reach
    if not shutil.which("codex"):
        pytest.skip("this case uses the Codex sandbox")
    assert sandboxed(access.reach, tree, "touch", str(probe / "src.py")) == 0
    assert sandboxed(access.reach, tree, "git", "-C", str(probe), "add", "src.py") != 0
    for folder in (repo.checkout, other, tree.parent / "two.probe-1"):
        assert sandboxed(access.reach, tree, "touch", str(folder / "src.py")) != 0
    assert sandboxed(reach, tree, "touch", str(probe / "src.py")) != 0
    (tree / "README.md").write_text("changed\n")
    assert sandboxed(reach, tree, "git", "commit", "-q", "-am", "worker") == 0
    assert run_git(tree, "log", "-1", "--format=%s", "feat/one") == "worker"
    assert sandboxed(reach, tree, "sh", "-c", f"echo x >> {reach.task}/report.md") == 0
    for target in (repo.checkout / "README.md", other / "README.md"):
        assert sandboxed(reach, tree, "sh", "-c", f"echo x >> {target}") != 0
        assert target.read_text() == "base\n"
    moved = sandboxed(reach, tree, "git", "update-ref", "refs/heads/feat/two", "HEAD")
    assert moved != 0
    assert run_git(repo.checkout, "rev-parse", "feat/two") == run_git(
        repo.checkout, "rev-parse", "main"
    )


@pytest.mark.parametrize(
    ("gate", "handed_over"),
    [
        pytest.param("fence", False, id="worker"),
        pytest.param("fence", True, id="session-fence"),
        pytest.param("serial", True, id="session-serial"),
    ],
)
def test_lem_fence_runs_a_codex_workers_command_in_its_profile(
    tmp_path: Path, gate: str, *, handed_over: bool
) -> None:
    if not shutil.which("codex") and not (handed_over and sys.platform == "darwin"):
        pytest.skip("this case uses the Codex sandbox")
    repo, tree, other, reach = repository(tmp_path)
    environ = {**scratch(tmp_path), "LEM_TASK": "one", "FAKE_SECRET": "fixture"}
    call = ["--repo", str(tree), gate]
    if handed_over:
        call.extend(("--for-worker", "one"))
        if sys.platform == "darwin":
            environ["PATH"] = "/usr/bin:/bin"
    else:
        environ[seat_profile.ENV] = seat_profile.filesystem(reach)
    hidden = lem(
        *call, "--", "sh", "-c", 'test -z "$FAKE_SECRET"', cwd=tree, env=environ
    )
    assert hidden.code == 0, hidden
    failed = lem(*call, "--", "sh", "-c", "exit 7", cwd=tree, env=environ)
    assert failed.code == 7, failed
    readme = repo.checkout / "README.md"
    refused = lem(*call, "--", "sh", "-c", f"echo x >> {readme}", cwd=tree, env=environ)
    assert refused.code != 0
    assert readme.read_text() == "base\n"
    wrote = lem(*call, "--", "sh", "-c", "echo x >> fenced.txt", cwd=tree, env=environ)
    assert wrote.code == 0, wrote
    assert (tree / "fenced.txt").read_text() == "x\n"
    if sys.platform == "darwin":
        denied = lem(*call, "--", "cat", str(readme), cwd=tree, env=environ)
        assert denied.code != 0 and "Operation not permitted" in denied.stderr
    if handed_over:
        wrong = lem(*call, "--", "touch", "wrong", cwd=other, env=environ)
        assert wrong.code == 1
        assert not (other / "wrong").exists()
