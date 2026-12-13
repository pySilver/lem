"""The unit level's run of the cases of Lem's hooks module (`hooks/mod/reloader.ts`), which are
TypeScript that Node runs as it is: `node --test tests/unit/hooks/reloader.test.ts`. The checks
run `npm ci` (`checks.setup` of `.lem/settings.toml`), which needs Node already, and a machine
with no `node` on its PATH fails here and names it."""

import shutil
import subprocess
from pathlib import Path

import pytest

CASES = Path(__file__).with_name("reloader.test.ts")
ROOT = Path(__file__).resolve().parents[3]


def test_the_hooks_modules_cases_pass_under_node() -> None:
    node = shutil.which("node")
    if node is None:
        pytest.fail(
            "no node on PATH: install Node, then run npm ci at the checkout's root"
        )
    ran = subprocess.run(
        [node, "--test", str(CASES)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert ran.returncode == 0, f"{ran.stdout}\n{ran.stderr}"
