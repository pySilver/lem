"""A real `lem fence` that waits under two shells, as a background command of an agent starts it:
when the outer shell ends and the inner one, the fence's parent, still waits for it, the fence
leaves the line of the load gate and runs nothing, and a landing's look no longer finds it
(criterion 3 of `docs/plans/2026-11-30-load-fence-on-test-commands.md`, question 3 of its talk).

The fence waits behind a landing that this process holds in the line, so that its wait does not
depend on the machine's load. Its child process looks again every fifth of a second, not every
15 seconds, through a runner that sets the gate's `LOOK` before the tree runs.
"""

import contextlib
import os
import signal
import subprocess
import sys
import time
from typing import TYPE_CHECKING

import psutil

from lem.app.landing import checks_gate, checks_queue, checks_wanted
from lem.kernel import locks
from lem.model.landing import checks_line

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

# How long the case waits for the child to reach a point, in seconds: it starts two shells and
# Python on a machine other builders load (unmeasured estimate, with room).
REACH = 60.0
RUNNER = (
    "import sys\n"
    "from lem.app.landing import checks_gate\n"
    "from lem.cli import lazy\n"
    "checks_gate.LOOK = 0.2\n"
    "sys.exit(lazy.main(sys.argv[1:]))\n"
)
# The agent's background command: an outer shell, an inner one that waits for the fence, and the
# fence of a test that would run ten minutes.
OUTER = 'sh -c "$0 -I -B $1 fence -- sleep 600; true"; true'


def reached(found: Callable[[], object], what: str) -> None:
    """Wait until `found` gives something true, else fail naming `what`."""
    deadline = time.monotonic() + REACH
    while not found():
        assert time.monotonic() < deadline, f"the case did not reach {what}"
        time.sleep(0.05)


def others(folder: Path, own: checks_queue.Own) -> list[Path]:
    """The files of the line of every run but the one this process holds."""
    return [path for path in folder.glob("*.json") if path != own.path]


def test_a_fence_whose_outer_shell_is_killed_leaves_the_line_and_runs_nothing(
    tmp_path: Path, own_home: Path
) -> None:
    (own_home / "machine.toml").write_text("[load]\nstart = 100000\n")
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    runner = tmp_path / "fence_runner.py"
    runner.write_text(RUNNER)
    folder = own_home / checks_gate.LINE
    entry = checks_line.Entry(task="gift-note", repo=str(repo), since=time.time())
    landing = checks_queue.joined(folder, entry, 93001)
    outer = subprocess.Popen(
        ["sh", "-c", OUTER, sys.executable, str(runner)],
        cwd=repo,
        env={**os.environ, "LEM_TASK": "export-notes"},
    )
    fence: int | None = None
    try:
        reached(lambda: others(folder, landing), "the fence's place in the line")
        fence = int(others(folder, landing)[0].stem)
        inner = psutil.Process(fence).parent()
        assert inner is not None
        assert inner.pid != outer.pid
        outer.kill()
        outer.wait(timeout=REACH)
        reached(lambda: not psutil.pid_exists(fence), "the fence's end")
        assert others(folder, landing) == []
        reached(lambda: not inner.is_running(), "the inner shell's end")
        with locks.held(own_home / checks_gate.LOCK) as stream:
            stream.seek(0)
            assert stream.read() == "", "the fence started its command"
            look = checks_wanted.seen(
                stream, folder, landing, (31.0, 40.0), time.time()
            ).look
        assert (look.go, look.after) == (True, None)
    finally:
        checks_queue.leave(landing)
        with contextlib.suppress(ProcessLookupError):
            outer.kill()
        if fence is not None:
            with contextlib.suppress(ProcessLookupError):
                os.kill(fence, signal.SIGTERM)
        outer.wait(timeout=REACH)
