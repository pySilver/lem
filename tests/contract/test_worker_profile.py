"""A Codex worker's write profile against the installed `codex` (criterion 5 of the plan
`2026-12-10-codex-can-drive-a-task`): a worker commits in its own worktree, and writes no file of
the main checkout or of another task's worktree, by itself or through `lem fence`.

Each case runs `codex sandbox` with the profile Lem builds (`seat_profile`), in a throwaway
repository with two linked worktrees under `.lem/worktrees/`, as Lem makes them. `codex sandbox`
runs no model. A case skips where no `codex` is on the PATH.
"""

import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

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


FNM = ".local/share/fnm/node-versions"
NODE = ".local/share/mise/installs/node"
PYTHONS = ".pyenv/versions"
# Where a manager reads the version of a folder, and what the fake file says for each version.
VERSION_FILES = {
    "mise": (".mise.toml", ('[tools]\nnode = "22"\n', '[tools]\nnode = "20"\n')),
    "pyenv": (".python-version", ("3.12.8\n", "3.11.9\n")),
}


class Tool(NamedTuple):
    """A developer's tool for a worker's test: how the PATH reaches it (fnm's link, or the
    shims of mise or pyenv), the word the test runs, the version folders (the one named,
    then a sibling; none when the manager names none), a file of the manager's own, the
    version that each of the folders `a` and `b` names, and one line that runs the word in
    those folders or the tree's, with `{word}` for the word."""

    kind: str
    word: str
    versions: tuple[str, str] | None
    own: str
    folders: tuple[int, int] | None = None
    line: str = "cd a && {word} test && cd ../b && {word} test"


# Where a fake manager's versions keep the commands it names.
VERSION = "home/versions/1/bin"
MISE = "home/.local/share/mise/shims"
PYENV = "home/.pyenv/shims"
RBENV = "home/.rbenv/shims"
# What pyenv and rbenv answer for a word that no version of theirs gives (`rbenv-which`).
NOT_FOUND = 'echo "$0: $2: command not found" >&2; exit 127'
# What pyenv answers when the version it is set to is not installed: both lines, then exit 127
# (pyenv-which at b132edb3c, lines 131-151); and a fault of its that ends in exit 1, the status
# of a failed command under `set -e`.
PYENV_MISSING = (
    'echo "pyenv: version 3.12.8 is not installed (set by .python-version)" >&2; '
    'echo "pyenv: $2: command not found" >&2; exit 127'
)
PYENV_FAULT = 'echo "pyenv: cannot read .python-version" >&2; exit 1'
VENV = "tree/.venv/bin"
PLACED = "its own command"
PATH_NAMED = ".venv/bin/pytest"
UNREAD = "unset a variable with `env -u NAME`"
VERSIONED = "run the command with no change of"


class Lookup(NamedTuple):
    """A worker's test line that the session's lookup reads in this process, before any run:
    the PATH's folders under the case's folder, in order, each with its commands; the manager of
    their shims, the commands it names in `VERSION`, and its shell code for any other; the line;
    a text of the `worker-tool` refusal, or, for a line that runs, the file each word gets; and
    a second manager on the PATH, by its name and its shell code."""

    path: tuple[tuple[str, str], ...]
    manager: str
    names: str
    line: str
    refused: str | None
    gets: tuple[tuple[str, str], ...] = ()
    says: str = 'echo "$2 is not installed" >&2; exit 1'
    beside: tuple[str, str] | None = None


def lookup(path: tuple[tuple[str, str], ...], line: str, refused: str) -> Lookup:
    """A line refused before its lookup, with mise's shims giving `npm`."""
    return Lookup((*path, (MISE, "npm")), "mise", "npm", line, refused)


def mise_beside(
    path: tuple[tuple[str, str], ...],
    beside: tuple[str, str],
    refused: str = "mise names no installed version for npm",
) -> Lookup:
    """`npm test` with mise's shims, which give no `npm`, and the manager `beside` on the
    PATH: mise says that npm is not a mise bin."""
    says = 'echo "$2 is not a mise bin" >&2; exit 1'
    return Lookup(path, "mise", "", "npm test", refused, says=says, beside=beside)


@pytest.mark.parametrize(
    ("gate", "handed_over", "tool"),
    [
        pytest.param("fence", False, None, id="worker"),
        pytest.param("fence", True, None, id="session-fence"),
        pytest.param("serial", True, None, id="session-serial"),
        pytest.param(
            "fence",
            True,
            Tool(
                "fnm",
                "npm",
                (f"{FNM}/v22.12.0/installation", f"{FNM}/v20.0.0/installation"),
                ".local/share/fnm/aliases/default",
            ),
            id="fnm-link",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
            ),
            id="mise-shim",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "pyenv",
                "python",
                (f"{PYTHONS}/3.12.8", f"{PYTHONS}/3.11.9"),
                ".pyenv/version",
            ),
            id="pyenv-shim",
        ),
        pytest.param(
            "fence",
            True,
            Tool("mise", "npm", None, ".config/mise/config.toml"),
            id="mise-names-none",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (0, 1),
            ),
            id="two-versions",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (0, 0),
            ),
            id="same-version",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (1, 1),
                "(cd a && {word} test) && cd b && {word} test",
            ),
            id="subshell",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (1, 0),
                "cd a && {word} test & {word} test; wait",
            ),
            id="cd-before-background",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (1, 0),
                "{{ cd a; {word} test; }} | cat; {word} test",
            ),
            id="cd-in-piped-group",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (1, 0),
                "if false; then\ncd a\nfi\n{word} test",
            ),
            id="cd-in-branch-line",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (1, 0),
                "test -f a/x && cd a; {word} test",
            ),
            id="cd-after-and",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (1, 0),
                "test -f a/x && cd a; ({word} test)",
            ),
            id="cd-after-and-then-subshell",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (1, 0),
                "test -f a/x &&\ncd a\n{word} test",
            ),
            id="cd-after-and-on-next-line",
        ),
        pytest.param(
            "fence",
            True,
            Tool(
                "mise",
                "npm",
                (f"{NODE}/22.12.0", f"{NODE}/20.0.0"),
                ".config/mise/config.toml",
                (1, 1),
                "cd a &&\n{word} test && cd ../b && {word} test",
            ),
            id="and-on-next-line-after-cd",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((VENV, "python"), (PYENV, "python pytest")),
                "pyenv",
                "python pytest",
                "python -m unittest && pytest",
                ".venv/bin/python",
            ),
            id="venv-before-shims",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((VENV, "python"), (PYENV, "python pytest")),
                "pyenv",
                "python pytest",
                "pytest && python -m unittest",
                ".venv/bin/python",
            ),
            id="venv-before-shims-other-order",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((PYENV, "python"), (VENV, "python pytest")),
                "pyenv",
                "python",
                "python -m unittest && pytest",
                None,
                (("python", VERSION), ("pytest", VENV)),
            ),
            id="shims-before-venv",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((MISE, "npm"),),
                "mise",
                "npm",
                "cd a && npm test",
                None,
                (("npm", VERSION),),
            ),
            id="plain-cd",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((MISE, "pnpm"),),
                "mise",
                "",
                "npm test",
                "are not trusted",
                says="echo 'mise ERROR Config files in .mise.toml are not trusted.' >&2; exit 1",
            ),
            id="lookup-not-trusted",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((MISE, "npm"),),
                "mise",
                "",
                "npm test",
                "no answer in 1 s",
                says="exec sleep 5",
            ),
            id="lookup-timed-out",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                (("home/.volta/bin", "npm"),),
                "volta",
                "",
                "npm test",
                "Lem does not ask it",
                says="touch fetched; exit 1",
            ),
            id="volta-not-asked",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                (("home/.cargo/bin", "rustup cargo"),),
                "rustup",
                "",
                "cargo test",
                "Lem does not ask it",
                says="touch fetched; exit 1",
            ),
            id="rustup-not-asked",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                (("home/.cargo/bin", "rustup"), (MISE, "pnpm")),
                "mise",
                "",
                "npm test",
                "mise names no installed version for npm",
                says='echo "$2 is not a mise bin" >&2; exit 1',
            ),
            id="mise-none-beside-rustup",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(((RBENV, ""), (MISE, "pnpm")), ("rbenv", NOT_FOUND)),
            id="rbenv-before-mise",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(((MISE, "pnpm"), (RBENV, "")), ("rbenv", NOT_FOUND)),
            id="mise-before-rbenv",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(((PYENV, ""), (MISE, "pnpm")), ("pyenv", NOT_FOUND)),
            id="pyenv-before-mise",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(((MISE, "pnpm"), (PYENV, "")), ("pyenv", NOT_FOUND)),
            id="mise-before-pyenv",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(
                ((MISE, "pnpm"), (RBENV, "")),
                ("rbenv", 'echo "rbenv: cannot read .ruby-version" >&2; exit 2'),
                "rbenv: cannot read .ruby-version",
            ),
            id="rbenv-fault-beside-mise",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((PYENV, "python"),),
                "pyenv",
                "",
                "python -m pytest",
                "pyenv names no installed version for python",
                says=PYENV_MISSING,
            ),
            id="lone-pyenv-not-installed",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(
                ((PYENV, ""), (MISE, "pnpm")),
                ("pyenv", PYENV_MISSING),
                "pyenv names no installed version for npm",
            ),
            id="pyenv-not-installed-before-mise",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(((MISE, "pnpm"), (PYENV, "")), ("pyenv", PYENV_MISSING)),
            id="mise-before-pyenv-not-installed",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(
                ((PYENV, ""), (MISE, "pnpm")),
                ("pyenv", PYENV_FAULT),
                "pyenv: cannot read .python-version",
            ),
            id="pyenv-fault-before-mise",
        ),
        pytest.param(
            "fence",
            True,
            mise_beside(
                ((MISE, "pnpm"), (PYENV, "")),
                ("pyenv", PYENV_FAULT),
                "pyenv: cannot read .python-version",
            ),
            id="mise-before-pyenv-fault",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "cd -- a && npm test", PLACED),
            id="cd-double-dash",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "cd a >/dev/null && npm test", PLACED),
            id="cd-redirected",
        ),
        pytest.param(
            "fence", True, lookup((), "cd gone && npm test", PLACED), id="cd-missing"
        ),
        pytest.param(
            "fence", True, lookup((), "pushd a && npm test", PLACED), id="pushd"
        ),
        pytest.param("fence", True, lookup((), "popd; npm test", PLACED), id="popd"),
        pytest.param(
            "fence",
            True,
            lookup((), "command cd a && npm test", PLACED),
            id="command-cd",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "builtin cd a && npm test", PLACED),
            id="builtin-cd",
        ),
        pytest.param(
            "fence", True, lookup((), "eval 'cd a' && npm test", PLACED), id="eval-cd"
        ),
        pytest.param(
            "fence", True, lookup((), "env cd a && npm test", PLACED), id="env-cd"
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "CDPATH=. cd a && npm test", PLACED),
            id="assigned-cd",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "export CDPATH=x && cd a && npm test", PLACED),
            id="exported-cdpath",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "CDPATH=x; cd a && npm test", PLACED),
            id="assigned-cdpath",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "command source .venv/bin/activate && pytest -q", PATH_NAMED),
            id="command-source",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "bash -c 'source .venv/bin/activate && pytest -q'", PATH_NAMED),
            id="source-activate",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), ". .venv/bin/activate && pytest -q", PATH_NAMED),
            id="dot-activate",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "export PATH=$PWD/.venv/bin:$PATH && pytest -q", PATH_NAMED),
            id="export-path",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((MISE, "npm"),),
                "mise",
                "npm",
                "env -u CI -u GITHUB_ACTIONS .venv/bin/python -I -B tests",
                None,
            ),
            id="env-unset-before-path",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((MISE, "npm"),),
                "mise",
                "npm",
                "env -u CI npm test",
                None,
                (("npm", VERSION),),
            ),
            id="env-unset-before-shim",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((PYENV, "pytest"),),
                "pyenv",
                "pytest",
                "env -u CI pytest",
                None,
                (("pytest", VERSION),),
            ),
            id="env-unset",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((PYENV, "pytest"),),
                "pyenv",
                "pytest",
                "env -uCI pytest",
                None,
                (("pytest", VERSION),),
            ),
            id="env-unset-glued",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "env -u PATH pytest", PATH_NAMED),
            id="env-unset-path",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "env -u PYENV_VERSION pytest", VERSIONED),
            id="env-unset-version",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "PYENV_VERSION=3.11.9 pytest", VERSIONED),
            id="assigned-version",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "export PYENV_VERSION=3.12 && pytest", VERSIONED),
            id="exported-version",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "declare -x RBENV_VERSION=3.3 && rspec", VERSIONED),
            id="declared-version",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "unset PYENV_VERSION && pytest", VERSIONED),
            id="unset-version",
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "unset PATH && pytest", PATH_NAMED),
            id="unset-path",
        ),
        pytest.param(
            "fence",
            True,
            Lookup(
                ((PYENV, "pytest"),),
                "pyenv",
                "pytest",
                "pytest -k PYENV_VERSION",
                None,
                (("pytest", VERSION),),
            ),
            id="named-version",
        ),
        pytest.param(
            "fence", True, lookup((), "env -i pytest", UNREAD), id="env-option"
        ),
        pytest.param(
            "fence",
            True,
            lookup((), "env --unset CI pytest", UNREAD),
            id="env-long-unset",
        ),
    ],
)
def test_lem_fence_runs_a_codex_workers_command_in_its_profile(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    gate: str,
    tool: Tool | Lookup | None,
    *,
    handed_over: bool,
) -> None:
    if isinstance(tool, Lookup):
        monkeypatch.setattr("lem.adapters.tool_versions.LIMIT", 1)
        looks_up(tmp_path, tool)
        return
    if tool is not None:
        runs_only_the_named_version(tmp_path, gate, tool)
        return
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


def fake(path: Path, body: str) -> None:
    """An executable shell script at `path` that runs `body`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/bin/sh\n{body}\n")
    path.chmod(0o755)


def manager(
    path: Path, word: str, answers: list[tuple[str, Path]], version_file: str
) -> None:
    """A fake manager whose `which WORD` prints the answer of the text that the version file
    of its folder holds, and fails as mise does ("is not a mise bin") for any other word,
    text or folder."""
    arms = (
        f"    {shlex.quote(text.rstrip())}) printf '%s\\n' {shlex.quote(str(answer))}; exit 0 ;;"
        for text, answer in answers
    )
    fake(
        path,
        "\n".join(
            (
                f'if [ "$1" = which ] && [ "$2" = {word} ]; then',
                f'  case "$(cat {version_file} 2>/dev/null)" in',
                *arms,
                "  esac",
                "fi",
                f'echo "{path.name}: $2 is not a {path.name} bin" >&2',
                "exit 1",
            )
        ),
    )


def tools_home(
    tmp_path: Path, tree: Path, kind: str, word: str, versions: tuple[str, str] | None
) -> tuple[Path, str]:
    """A throwaway home with two versions of the tool that gives `word` (each a `bin/WORD`
    that prints its folder, and a file of its own) and the PATH of a developer of `kind`: fnm's
    multishell link to the first version, or the manager's shims and a fake manager that names
    the first version in the worktree. With no versions, mise's shims hold `pnpm` alone."""
    home = (tmp_path / "home").resolve()
    for version in versions or ():
        fake(
            home / version / "bin" / word,
            f"printf '%s\\n' {shlex.quote(str(home / version / 'bin'))}",
        )
        (home / version / "lib").mkdir()
        (home / version / "lib/marker").write_text("version\n")
    if kind == "fnm" and versions:
        link = home / ".local/state/fnm_multishells/4821_1734700000"
        link.parent.mkdir(parents=True)
        link.symlink_to(home / versions[0], target_is_directory=True)
        return home, f"{link}/bin:/usr/bin:/bin"
    shims = home / {"mise": ".local/share/mise/shims", "pyenv": ".pyenv/shims"}[kind]
    fake(shims / (word if versions else "pnpm"), "echo shim")
    tools = (tmp_path / "tools").resolve()
    version_file, texts = VERSION_FILES[kind]
    named = zip(texts, versions, strict=True) if versions else ()
    answers = [(text, home / version / "bin" / word) for text, version in named]
    manager(tools / kind, word, answers, version_file)
    if versions:
        (tree / version_file).write_text(texts[0])
    return home, f"{shims}:{tools}:/usr/bin:/bin"


def runs_only_the_named_version(tmp_path: Path, gate: str, tool: Tool) -> None:
    """The session's run of a worker's test under `sandbox-exec`: the test runs the version
    that the PATH or its manager names, reads that version's folder and no sibling or file of
    the manager's own, and writes nothing in the home; with no version named, it is refused
    with `worker-tool` and runs nothing."""
    if sys.platform != "darwin":
        pytest.skip("this case uses the macOS sandbox")
    _, tree, _, _ = repository(tmp_path)
    kind, word, versions, own, folders, _ = tool
    home, search = tools_home(tmp_path, tree, kind, word, versions)
    (home / own).parent.mkdir(parents=True, exist_ok=True)
    (home / own).write_text("the manager's own\n")
    environ = {**scratch(tmp_path), "LEM_TASK": "one", "PATH": search}
    call = ("--repo", str(tree), gate, "--for-worker", "one", "--")
    if versions and folders:
        runs_each_folder_on_its_version(tree, home, tool, (call, environ))
        return
    if versions is None:
        refused = lem(
            *call, "sh", "-c", f"touch ran.txt && {word} test", cwd=tree, env=environ
        )
        assert refused.code == 1, refused
        refusal = refused.envelope().get("refusal")
        assert isinstance(refusal, dict), refused
        assert refusal["code"] == "worker-tool", refusal
        assert not (tree / "ran.txt").exists()
        return
    used, sibling = (home / version for version in versions)
    ran = lem(*call, word, "test", cwd=tree, env=environ)
    assert (ran.code, ran.stdout.strip()) == (0, str(used / "bin")), ran
    # A test's grant comes from its own words, so each read runs beside the word.
    marker = shlex.quote(str(used / "lib/marker"))
    read = lem(*call, "sh", "-c", f"{word} test && cat {marker}", cwd=tree, env=environ)
    assert (read.code, read.stdout.split()) == (0, [str(used / "bin"), "version"]), read
    reads = (sibling / "lib/marker", home / own)
    writes = (used / "written", (home / own).parent / "written", home / "written")
    lines = [f"{word} test", *(f"cat {shlex.quote(str(path))}" for path in reads)]
    lines.extend(f"touch {shlex.quote(str(path))}" for path in writes)
    denied = lem(*call, "sh", "-c", "; ".join(lines), cwd=tree, env=environ)
    for path in (*reads, *writes):
        assert f"{path}: Operation not permitted" in denied.stderr, denied
    assert not any(path.exists() for path in writes)


def runs_each_folder_on_its_version(
    tree: Path,
    home: Path,
    tool: Tool,
    run: tuple[tuple[str, ...], dict[str, str]],
) -> None:
    """One line that runs the word in `a` and in `b` or the tree, whose folder names the first
    version: when `a` and `b` name one version it runs that version twice; when they name two,
    it is refused with `worker-tool` and runs nothing, since one PATH gives one version, or a
    `cd` there that only the shell can place (before a `&`, in a piped group or a branch, after
    `&&` whose list ended) leaves the word's folder unknown."""
    call, environ = run
    kind, word, versions, _, folders, text = tool
    assert versions and folders
    version_file, texts = VERSION_FILES[kind]
    for name, index in zip(("a", "b"), folders, strict=True):
        (tree / name).mkdir()
        (tree / name / version_file).write_text(texts[index])
    line = f"touch ran.txt && {text.format(word=word)}"
    ran = lem(*call, "sh", "-c", line, cwd=tree, env=environ)
    first, second = (str(home / versions[index] / "bin") for index in folders)
    if first == second:
        assert (ran.code, ran.stdout.split()) == (0, [first, second]), ran
        return
    assert ran.code == 1, ran
    refusal = ran.envelope().get("refusal")
    assert isinstance(refusal, dict), ran
    assert refusal["code"] == "worker-tool", refusal
    assert word in f"{refusal['why']} {refusal['fix']}", refusal
    assert not (tree / "ran.txt").exists()


def looks_up(tmp_path: Path, case: Lookup) -> None:
    """The session's lookup of `case` in a throwaway tree, with stand-ins for each command and
    the manager: each word gets the file of `gets`, or the line is refused with `worker-tool`
    and a fix that offers an install only where the manager names no installed version; no
    manager downloads (`fetched`)."""
    # Imported here, so that the rows of units the base has still collect on the base.
    from lem.adapters import tool_versions

    tree = tmp_path / "tree"
    (tree / "a").mkdir(parents=True)
    tools = tmp_path / "tools"
    held = [folder for folder, words in case.path if case.manager in words.split()]
    script = tmp_path / (held[0] if held else "tools") / case.manager
    for folder, words in case.path:
        for word in words.split():
            command = tmp_path / folder / word
            if held and folder == held[0] and word != case.manager:
                command.parent.mkdir(parents=True, exist_ok=True)
                command.symlink_to(script)
            elif word != case.manager:
                fake(command, f"printf '%s\\n' {shlex.quote(str(command.parent))}")
    version = tmp_path / VERSION
    for word in case.names.split():
        fake(version / word, "true")
    arms = "|".join(case.names.split()) or "''"
    fake(
        script,
        f'if [ "$1" = which ]; then case "$2" in {arms}) '
        f"printf '%s\\n' {shlex.quote(str(version))}/\"$2\"; exit 0 ;; esac; fi\n{case.says}",
    )
    if case.beside is not None:
        fake(tools / case.beside[0], case.beside[1])
    folders = [str(tmp_path / folder) for folder, _ in case.path]
    search = os.pathsep.join((*folders, str(tools), "/usr/bin", "/bin"))
    environ = {"PATH": search, "HOME": str(tmp_path / "home")}
    if case.refused is None:
        final = tool_versions.search_path([case.line], environ, tree, tree)
        for word, folder in case.gets:
            assert shutil.which(word, path=final) == str(tmp_path / folder / word), (
                final
            )
    else:
        with pytest.raises(Refusal) as refused:
            tool_versions.search_path([case.line], environ, tree, tree)
        said = f"{refused.value.why} {refused.value.fix}"
        assert refused.value.code == "worker-tool", said
        assert case.refused in said, said
        offered = "install" in refused.value.fix
        assert offered == ("no installed version" in case.refused), said
    assert not (tree / "fetched").exists()
