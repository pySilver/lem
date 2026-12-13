"""The command tree of `lem` in a session whose plugin is newer than the app (the plan
live-sessions-take-a-new-release-without-a-stop, task 1): past `--repo`, `help`, `version`,
`doctor` and every command the app has answer, and only a word the app lacks is refused, as
Click's usage error with the line that names the app behind and its update command.
"""

import os
from typing import TYPE_CHECKING

import pytest

from fakes import command
from lem.hooks import versions

if TYPE_CHECKING:
    from pathlib import Path

PLUGIN = "999.0.0"


@pytest.mark.parametrize(
    ("argv", "code"),
    [
        (("--repo", ".", "help"), 0),
        (("--repo", ".", "version"), 0),
        (("--repo", ".", "doctor", "--help"), 0),
        (("--repo=.", "doctor", "--help"), 0),
        (("help",), 0),
        (("--repo", ".", "land", "start", "--help"), 0),
        (("--repo", ".", "land", "no-such-verb", "x"), 2),
    ],
    ids=lambda value: " ".join(value) if isinstance(value, tuple) else str(value),
)
def test_a_newer_plugin_stops_no_command_past_repo_and_a_lacked_word_names_the_app(
    tmp_path: Path, argv: tuple[str, ...], code: int
) -> None:
    plugin = tmp_path / "plugin"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text(f'{{"version": "{PLUGIN}"}}')
    env = {**os.environ, "LEM_PLUGIN_ROOT": str(plugin)}
    env.pop("LEM_TASK", None)
    ran = command.lem(*argv, cwd=tmp_path, env=env)
    assert ran.code == code, ran
    if code == 2:
        assert PLUGIN in ran.stderr, ran
        assert versions.APP_UPDATE in ran.stderr, ran
