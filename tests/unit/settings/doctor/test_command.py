"""`lem doctor` as the owner runs it: its words, its envelope on a machine that has what Lem
requires and on one that lacks git."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.command import lem
from lem.cli.doctor.browser import CHROME
from lem.cli.doctor.rows import gathered
from lem.kernel import paths
from lem.settings import show
from lem.settings.load import settings_of
from unit.settings.doctor.stage import Stage, names, script

if TYPE_CHECKING:
    from collections.abc import Mapping

# What no leaf may load when it is imported (tests/unit/cli/test_tree.py).
HEAVY = ("starlette", "uvicorn", "jinja2", "httpx", "tomlkit", "psutil")
TOOLS = (
    "git",
    "revmux",
    "agtermctl",
    "gh",
    "plannotator-tui",
    "codex",
    "claude",
    "mailbox-chat.py",
    "cronn",
)
SKILLS = (
    "revmux",
    "agterm",
    "agdoc",
    "backlog",
    "mailbox-chat",
    "plannotator-visual-explainer",
)
# The line of the machine's count of places, and the one of the load number that sets no start.
LOAD_SLOTS = "lem settings set load.slots N --machine"
LOAD_START = "lem settings set load.start"
# What a call must not take from the environment of the test's own shell.
OWN = ("CRONN_", "JEV_", "AGTERM_", "CLAUDE_", "LEM_PLUGIN_ROOT", "LEM_HOOK_BIN")


def furnished(stage: Stage) -> Stage:
    """Every tool, Plannotator with its Inbox, every skill in the home, Lem's plugin for the user
    (its manifest and its hooks, as the app has them, and its builder, tester, writer and persona
    agent), and
    Plannotator's plugin."""
    for name in TOOLS:
        stage.tool(name)
    stage.plannotator()
    for name in SKILLS:
        stage.write(f"home/.claude/skills/{name}/SKILL.md", "x")
    script(stage.apps / CHROME, "Google Chrome 157.0.8103.51")
    stage.mailbox_settings()
    plugin = stage.lem_plugin()
    for part in (".claude-plugin", "hooks"):
        shutil.copytree(paths.root() / part, plugin / part)
    stage.plugins(
        {
            "plugins": {
                "lem@lem": [{"scope": "user", "installPath": str(plugin)}],
                "plannotator@plannotator": [
                    {"scope": "user", "installPath": str(stage.root / "y")}
                ],
            }
        }
    )
    return stage


def environment(stage: Stage, **given: str) -> Mapping[str, str]:
    """The environment of a call: the test's own, with no tool of the shell that started the
    test, the stand-ins and this checkout's .venv on the PATH, and its lem-hook for hooks/run."""
    kept = {
        name: value for name, value in os.environ.items() if not name.startswith(OWN)
    }
    venv = Path(sys.executable).parent
    return {
        **kept,
        "HOME": str(stage.home),
        "XDG_CONFIG_HOME": str(stage.config),
        "PATH": f"{stage.bin}:{venv}",
        "LEM_HOOK_BIN": str(venv / "lem-hook"),
        "LEM_APPS": str(stage.apps),
        **given,
    }


def test_lem_doctor_help_prints_its_usage_and_a_word_more_is_a_wrong_call(
    tmp_path: Path,
) -> None:
    helped = lem("doctor", "--help", cwd=tmp_path)
    assert (helped.code, helped.stdout.startswith("Usage: lem doctor")) == (0, True)
    wrong = lem("doctor", "now", cwd=tmp_path)
    assert (wrong.code, wrong.stdout) == (2, "")
    assert "Usage: lem doctor" in wrong.stderr


def test_a_machine_with_what_lem_requires_passes_with_every_row(tmp_path: Path) -> None:
    stage = furnished(Stage(tmp_path))
    ran = lem("doctor", cwd=stage.work, env=environment(stage))
    assert ran.code == 0, ran
    found = ran.envelope()
    assert found["ok"] is True
    assert "refusal" not in found
    result = ran.result()
    assert isinstance(result, dict)
    assert result["ok"] is True
    rows = {row["name"]: row for row in result["rows"]}
    assert not [
        row for row in rows.values() if row["need"] == "required" and not row["found"]
    ]
    assert result["brew"] == []
    for name in (
        "mailbox-chat",
        "Lem's versions",
        "lem on PATH",
        "hooks/run finds lem-hook",
        "folders of Lem 0.3",
    ):
        assert rows[name]["found"] is True, rows[name]


def test_doctor_refuses_an_installed_mailbox_with_no_waiter(tmp_path: Path) -> None:
    stage = furnished(Stage(tmp_path))
    stage.write("home/.claude/settings.json", "{}")
    ran = lem("doctor", cwd=stage.work, env=environment(stage))
    assert ran.code == 1, ran
    refusal = ran.envelope()["refusal"]
    assert isinstance(refusal, dict)
    assert refusal["why"] == "this machine lacks what Lem requires: mailbox-chat"
    assert "`mailbox-chat.py claude-hook` with `asyncRewake: true`" in ran.stdout


def test_without_git_the_check_exits_1_with_its_rows_and_the_refusal_that_names_git(
    tmp_path: Path,
) -> None:
    stage = furnished(Stage(tmp_path))
    (stage.bin / "git").unlink()
    ran = lem("doctor", cwd=stage.work, env=environment(stage))
    assert ran.code == 1, ran
    found = ran.envelope()
    assert found["ok"] is False
    refusal = found["refusal"]
    assert isinstance(refusal, dict)
    assert (refusal["code"], refusal["why"]) == (
        "doctor",
        "this machine lacks what Lem requires: git",
    )
    result = ran.result()
    assert isinstance(result, dict)
    assert result["ok"] is False
    names = [row["name"] for row in result["rows"]]
    assert {"git", "revmux", "claude", "cronn", "board server"} <= set(names)
    assert list(result) == ["ok", "rows", "brew"]
    assert result["brew"] == ["brew install git"]
    assert "brew lines install the absent programs" in refusal["fix"]
    said = ran.stdout.lower()
    assert "question page" not in said
    assert "lem jev" not in said
    assert not [name for name in names if name.startswith(("ask", "lem-ask"))]


@pytest.mark.parametrize("word", ["lem settings set load.slots", "lem serve ensure"])
def test_the_rows_name_the_commands_of_this_lem(tmp_path: Path, word: str) -> None:
    stage = furnished(Stage(tmp_path))
    said = str(gathered(stage.look()))
    assert word in said
    for old in (
        "lem settings set load.start",
        "lem project load",
        "lem project handoff",
        "serve --ensure",
        "--push-test",
        "lem serve push-test",
    ):
        assert old not in said


def test_a_machine_file_that_still_names_a_start_loads_and_show_and_the_rows_name_the_count(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Criterion 5 of docs/plans/2026-12-12-fewer-test-runs-at-once.md, at a load of 55.
    monkeypatch.setattr(os, "getloadavg", lambda: (55.0, 0.0, 0.0))
    stage = furnished(Stage(tmp_path))
    stage.write("config/lem/machine.toml", "[load]\nstart = 40\nslots = 3\n")
    look = stage.look()
    assert settings_of(None, look.environ).settings.load.slots == 3
    load = msgspec.to_builtins(show.shown(None, look.environ).load)
    assert load.get("gate") is None, load
    assert load["places"] == 3
    rows = gathered(look)
    assert "load gate" not in names(rows)
    assert f"{LOAD_START} N --machine" not in [row.line for row in rows]
    [counted] = [row for row in rows if row.line == LOAD_SLOTS]
    detail = (counted.detail or "").replace(str(stage.root), "")
    assert re.search(r"\b3\b", detail), detail
    assert not re.search(r"\b40\b", detail), detail


def test_the_leaf_loads_no_heavy_library_and_no_other_noun() -> None:
    probe = (
        "import sys; from lem.cli import lazy; lazy.main(['doctor', '--help']); "
        "print(' '.join(sorted(sys.modules)))"
    )
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", probe],
        capture_output=True,
        text=True,
        check=True,
    )
    loaded = ran.stdout.splitlines()[-1].split()
    assert [name for name in loaded if name.split(".")[0] in HEAVY] == []
    nouns = {name.split(".")[2] for name in loaded if name.startswith("lem.cli.")}
    allowed = {"doctor", "lazy", "nouns", "output", "place", "group", "listing"}
    assert nouns <= allowed, nouns
