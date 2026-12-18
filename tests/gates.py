"""The gates, a case for each tool: `--level gates` runs this file, and so do `full` and `landing`.

Each tool runs from the checkout's .venv at the version of uv.lock, over what pyproject.toml and
.flake8 name, and says nothing when the code holds. A gate whose inputs do not exist is a skip.
The test budget (`tests/budget.py`) and the docstring caps (`tests/docstrings.py`) are no tool:
one case runs both in this process, on the checkout's `tests/` and on the branch's diff.
"""

import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

import budget
import docstrings

if TYPE_CHECKING:
    from collections.abc import Callable

ROOT = Path(__file__).resolve().parents[1]
BIN = Path(sys.executable).parent


def holds(*command: str | Path) -> None:
    """Run one tool at the root of the checkout; fail with what it said when it exits non-zero."""
    ran = subprocess.run(
        [str(part) for part in command],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if ran.returncode:
        pytest.fail(
            f"{ran.stdout}{ran.stderr}\n{Path(command[0]).name} exited {ran.returncode}",
            pytrace=False,
        )


def test_uv_lock_holds_what_pyproject_asks() -> None:
    uv = shutil.which("uv")
    if uv is None:
        pytest.fail("no uv on PATH: install uv (https://docs.astral.sh/uv/)")
    holds(uv, "lock", "--check", "--offline")


@pytest.mark.parametrize(
    "command",
    [
        pytest.param(
            ("ruff", "format", "--check", "--quiet"),
            id="ruff-format-gives-every-python-file-the-one-format",
        ),
        pytest.param(
            ("ruff", "check", "--quiet", "--output-format", "concise"),
            id="ruff-check-finds-no-rule-broken",
        ),
        pytest.param(
            ("pyrefly", "check", "--output-format", "min-text"),
            id="pyrefly-finds-the-types-hold",
        ),
        pytest.param(
            ("flake8", "src/lem"),
            id="wemake-holds-src-lem-to-its-limits",
        ),
        pytest.param(
            ("lint-imports", "--no-cache"),
            id="import-linter-holds-the-layers",
        ),
    ],
)
def test_each_python_tool_of_the_venv_holds(command: tuple[str, ...]) -> None:
    tool, *arguments = command
    holds(BIN / tool, *arguments)


def test_eslint_holds_the_javascript_to_its_style(pytestconfig: pytest.Config) -> None:
    if not (ROOT / "eslint.config.mjs").is_file():
        pytest.skip("no eslint.config.mjs: no JavaScript to hold")
    eslint = ROOT / "node_modules" / ".bin" / "eslint"
    if not eslint.is_file():
        # The orchestrator's decision: a full run, a landing and a release hold the JavaScript
        # (the entry gives each of their levels `full`); a level run alone skips it by name,
        # since the worktree of a step that owns no JavaScript has no node_modules.
        missing = f"no {eslint}: run npm ci at the root of the checkout"
        if pytestconfig.getoption("lem_level") == "full":
            pytest.fail(missing)
        pytest.skip(
            f"{missing}; a worktree of a step that owns no JavaScript has no node_modules, "
            "and a full run or a landing fails here"
        )
    holds(eslint, ".")


@pytest.mark.parametrize(
    ("found", "fix"),
    [
        pytest.param(
            lambda: [budget.finding(ROOT / "tests")],
            "",
            id="test-budget",
        ),
        pytest.param(
            lambda: docstrings.checkout(ROOT),
            docstrings.FIX,
            id="docstring-caps",
        ),
    ],
)
def test_lem_s_suite_holds_its_test_budget_and_its_docstring_caps(
    found: Callable[[], list[str]], fix: str
) -> None:
    said = [line for line in found() if line]
    if said:
        pytest.fail("\n".join([*said, fix]).strip(), pytrace=False)


def test_shellcheck_holds_the_hooks_launcher() -> None:
    # hooks/run is the one shell script of Lem: what Claude Code runs before a hook's Python.
    shellcheck = shutil.which("shellcheck")
    if shellcheck is None:
        pytest.skip("no shellcheck on PATH: brew install shellcheck")
    holds(shellcheck, "hooks/run")
