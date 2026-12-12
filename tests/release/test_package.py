"""The archives a release builds: the sdist and the wheel built from it carry the plugin's files
(its manifest, its hooks, each skill and each agent; under `lem/data/` in the wheel), and the
wheel installs the two commands, `lem` and `lem-hook`, which `hooks/run` finds an installed app
by.

The build runs `uv`, the tool the release level runs under; a machine with no `uv` is a fault
of the machine, with its install line."""

import configparser
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
INSTALL_UV = "curl -LsSf https://astral.sh/uv/install.sh | sh"
# The plugin's files beside its skills and agents.
PLUGIN_FILES = (".claude-plugin/plugin.json", "hooks/hooks.json", "hooks/run")
# The two commands the wheel installs and their targets, written here and never read from
# pyproject.toml, the file the wheel is built from: a move of an entry point edits both.
COMMANDS = {"lem": "lem.launch:lem", "lem-hook": "lem.launch:hook"}


def built(folder: Path) -> tuple[Path, Path]:
    """The wheel and the sdist of the checkout, built into `folder`."""
    uv = shutil.which("uv")
    if uv is None:
        pytest.fail(
            f"uv is missing. Run {INSTALL_UV}, then run the release level again."
        )
    subprocess.run(
        [
            uv,
            "build",
            "--offline",
            "--no-build-isolation",
            "--python",
            sys.executable,
            "--out-dir",
            str(folder),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        timeout=300,
    )
    (wheel,) = folder.glob("*.whl")
    (sdist,) = folder.glob("*.tar.gz")
    return wheel, sdist


def plugin_files() -> list[str]:
    """The plugin's files of the checkout, by their paths in it: its manifest, its hooks, and
    each file of its skills and agents that git tracks, as the build takes them."""
    tracked = subprocess.run(
        ["git", "ls-files", "-z", "--", "skills", "agents"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        timeout=60,
    ).stdout
    shipped = (name.decode() for name in tracked.split(b"\0") if name)
    return sorted([*PLUGIN_FILES, *shipped])


def test_both_archives_contain_the_plugin_files_and_the_wheel_its_commands(
    tmp_path: Path,
) -> None:
    wheel, sdist = built(tmp_path)
    folder = sdist.name.removesuffix(".tar.gz")
    names = plugin_files()
    assert {"skills/lem/SKILL.md", "agents/lem-builder.md"} <= set(names)
    with zipfile.ZipFile(wheel) as wheel_files, tarfile.open(sdist) as sdist_files:
        for name in names:
            expected = (ROOT / name).read_bytes()
            assert wheel_files.read(f"lem/data/{name}") == expected, name
            archived = sdist_files.extractfile(f"{folder}/{name}")
            assert archived is not None, name
            assert archived.read() == expected, name
        (entry_points,) = [
            name
            for name in wheel_files.namelist()
            if name.endswith(".dist-info/entry_points.txt")
        ]
        points = configparser.ConfigParser()
        points.read_string(wheel_files.read(entry_points).decode())
    assert dict(points["console_scripts"]) == COMMANDS
