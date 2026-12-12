"""A session in a repository without Lem: `session-start`, through the manifest's line, only
keeps the plugin's folder for the session's commands (`export LEM_PLUGIN_ROOT=...`), says
nothing, writes nothing into the repository and starts no `lem`; and `serve`, called in this
process, starts no server there.

The serve half runs in this process with `serve.start` stood in, so that no detached child can
write after the assert."""

from typing import TYPE_CHECKING

from hooks.claude_code import ROOT, files_of, hooked, stand_in, started
from lem.hooks import raw, serve

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_outside_a_lem_repo_the_start_only_exports_the_loaded_root(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    env_file = tmp_path / "env"
    hook, calls = stand_in(tmp_path / "test")
    ran = hooked(
        "session-start",
        started(repo),
        LEM_HOOK_BIN=str(hook),
        LEM_TASK="",
        CLAUDE_ENV_FILE=str(env_file),
        CLAUDE_PROJECT_DIR=str(repo),
        PATH=f"{hook.parent}:/usr/bin:/bin",
    )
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
