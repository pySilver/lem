"""A session in a repository without Lem, with no task or with a task's `LEM_TASK` set:
`session-start`, and `serve` too, through the manifest's lines, only keep the plugin's folder
for the session's commands (`export LEM_PLUGIN_ROOT=...`), say nothing, write nothing into the
repository and start no `lem`; and `serve`, called in this process, starts no server there.

The serve half runs in this process with `serve.start` stood in, so that no detached child can
write after the assert."""

from typing import TYPE_CHECKING

import pytest

from hooks.claude_code import ROOT, files_of, hooked, stand_in, started
from lem.hooks import raw, serve

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("task", "selectors"),
    [
        pytest.param({"LEM_TASK": ""}, ("session-start",), id="no-task"),
        pytest.param({}, ("session-start", "serve"), id="a-task-set-start-and-serve"),
    ],
)
def test_outside_a_lem_repo_the_start_only_exports_the_loaded_root(
    tmp_path: Path, task: dict[str, str], selectors: tuple[str, ...]
) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    env_file = tmp_path / "env"
    hook, calls = stand_in(tmp_path / "test")
    env = {
        "LEM_HOOK_BIN": str(hook),
        "CLAUDE_ENV_FILE": str(env_file),
        "CLAUDE_PROJECT_DIR": str(repo),
        "PATH": f"{hook.parent}:/usr/bin:/bin",
        **task,
    }
    for selector in selectors:
        ran = hooked(selector, started(repo), **env)
        assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")
    kept = env_file.read_text().splitlines() if env_file.exists() else []
    assert kept == [f"export LEM_PLUGIN_ROOT='{ROOT}'"]
    assert files_of(repo) == {}
    assert not calls.exists()


def test_outside_a_lem_repo_the_serve_hook_starts_no_server(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    monkeypatch.setattr(raw, "event", lambda: {"cwd": str(repo)})
    starts: list[tuple[str, str, str | None]] = []
    monkeypatch.setattr(serve, "start", lambda *call: starts.append(call))
    home = {"XDG_CONFIG_HOME": str(tmp_path / "config")}
    assert serve.answer(home, None) == ""
    assert starts == []
