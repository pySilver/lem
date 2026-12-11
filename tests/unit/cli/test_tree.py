"""The command tree of `lem`: its help, its two tables, each leaf's words against its `Call`,
the exit codes of the envelope, `lem version`, and the tree as `tree.json` holds it.

A case that sends a call to a leaf puts a stand-in in the place of `run`.
"""

import os
from typing import TYPE_CHECKING

import pytest

from fakes import command

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("argv", "code"),
    [
        (("--repo", ".", "help"), 0),
        (("--repo", ".", "version"), 0),
        (("--repo", ".", "doctor", "--help"), 0),
        (("--repo=.", "doctor", "--help"), 0),
        (("help",), 0),
        (("--repo", ".", "land", "start", "x"), 1),
        (("--repo", ".", "land", "start", "--help"), 1),
    ],
    ids=lambda value: " ".join(value) if isinstance(value, tuple) else str(value),
)
def test_the_version_check_lets_help_version_and_doctor_through_past_repo(
    tmp_path: Path, argv: tuple[str, ...], code: int
) -> None:
    plugin = tmp_path / "plugin"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text('{"version": "999.0.0"}')
    env = {**os.environ, "LEM_PLUGIN_ROOT": str(plugin)}
    ran = command.lem(*argv, cwd=tmp_path, env=env)
    assert ran.code == code, ran
    if code == 1:
        refusal = ran.envelope()["refusal"]
        assert isinstance(refusal, dict)
        assert refusal["code"] == "version"
        assert "is behind Lem's plugin 999.0.0" in refusal["why"]
