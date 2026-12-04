"""What a hook costs a session's start: each selector imports only its allowed list of modules, and
takes at most 55 ms at p95 from the installed manifest line (the design's part 5, part 11 item 5),
measured on a quiet machine only: under the load average of `QUIET` when the measure begins, and
with a bare interpreter that starts about as fast as at its best while the measure runs. A
measure over the budget is taken again, up to `MEASURES` in all: the case passes on the first
within it, fails when one over it was quiet, and is skipped, with each measure's reason, when
the machine was busy during every one."""

import json
import math
import os
import subprocess
import sys
import tempfile
import time
from functools import partial
from typing import TYPE_CHECKING

import pytest

from contract.agterm_standin import install
from hooks.claude_code import (
    GUI_PATH,
    ROOT,
    SELECTORS,
    SLUG,
    hooked,
    started,
    workspace,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

# The budget of one selector at p95, in milliseconds, and the runs it is read over.
BUDGET = 55.0
RUNS = 30
# The one-minute load average above which a time is no measure of the hook (the orchestrator's
# decision of 2026-11-25: several builders ran on this Mac, and the same code gave 44 ms at a
# load of 8 and 57 ms at a load of 10). The packaging trial's check P4 measures every selector
# on a quiet machine before the cutover, and is the binding number.
QUIET = 4.0
# How much slower than its fastest start a bare interpreter may be at p95 while the machine still
# counts as quiet during the measure. A guess (2026-12-02): the load average is one minute's, so
# work that begins while the 30 runs go does not move it; on that day a landing's hooks level
# measured `stop` at 82 ms under a load average below 4, while a journeys run of another
# worktree began. The same code measures 44 ms on a quiet machine (the note above).
SLOW = 1.5
# How many measures a selector gets when each is over the budget. Load only adds time to a run, so
# the lowest of a few measures is the one that shows the hook ("the lowest value gives a lower
# bound for how fast your machine can run", Python's `timeit.Timer.repeat`). A hook that is slow
# on a quiet machine is over the budget in each, and fails. On 2026-12-03 a landing's hooks level
# measured `stop` at 56.0 ms under a load average below 4, with a bare interpreter at p95 under
# `SLOW` times its best, and the hooks level alone gave 91 of 91 a minute later.
MEASURES = 3


def imported(code: str, stdin: bytes, **environ: str) -> set[str]:
    """The modules that `python -c CODE` imports, from `-X importtime`. The hook is called
    through `main.run`, not its entry, whose `os._exit` would cut off the last lines."""
    ran = subprocess.run(
        [sys.executable, "-X", "importtime", "-c", code],
        input=stdin,
        env={**os.environ, "PATH": GUI_PATH, **environ},
        cwd=tempfile.gettempdir(),
        capture_output=True,
        timeout=30,
        check=False,
    )
    lines = ran.stderr.decode().splitlines()
    rows = (
        line.rsplit("|", 1)[-1] for line in lines if line.startswith("import time:")
    )
    return {row.strip() for row in rows} - {"package"}


# What `json` brings with it on Python 3.14, which every hook that reads an event pays.
JSON = frozenset(
    (
        "json",
        "_json",
        "re",
        "_sre",
        "enum",
        "functools",
        "_functools",
        "collections",
        "_collections",
        "operator",
        "_operator",
        "keyword",
        "reprlib",
        "types",
        "_types",
        "copyreg",
        "itertools",
    )
)
# What each selector may import beyond Python's own start, by its top-level name: an import a
# later change adds (`pathlib`, `subprocess` on the common path, a library) fails here, on any
# machine and at any load, before it shows in the time of a hook.
ALLOWED = {
    "stop": frozenset(("importlib", "io", "select")),
    "session-start": frozenset(("importlib", "io", "select")) | JSON,
    "precompact": frozenset(("importlib", "io", "select")) | JSON,
    "serve": frozenset(("importlib", "io", "select")) | JSON,
    # past the load, at or above the number, it reads the event and the shell line too
    "load-fence": frozenset(
        (
            "importlib",
            "io",
            "select",
            "tomllib",
            "datetime",
            "_datetime",
            "__future__",
            "shlex",
            "itertools",
        )
    )
    | JSON,
    "corrections": frozenset(
        ("importlib", "io", "select", "tomllib", "datetime", "_datetime", "__future__")
    )
    | JSON,
}


@pytest.mark.parametrize("selector", SELECTORS)
def test_a_selector_imports_only_its_allowed_list(
    selector: str, tmp_path: Path
) -> None:
    workspace(tmp_path / "repo")
    event = json.loads(started(tmp_path / "repo"))
    stdin = json.dumps({**event, "prompt": "fix the login"}).encode()
    start = imported("pass", b"")
    call = f"import os; from lem.hooks import main; main.run({selector!r}, os.environ)"
    hook = imported(call, stdin, LEM_TASK=SLUG, CLAUDE_PLUGIN_ROOT=str(ROOT))
    added = hook - start
    outside = {name.split(".")[0] for name in added} - ALLOWED[selector] - {"lem"}
    lem = {name for name in added if name.split(".")[0] == "lem"}
    assert outside == set()
    assert lem <= {"lem", "lem.hooks"} | {
        name for name in lem if name.startswith("lem.hooks.")
    }
    assert "lem.hooks.main" in lem


def bare() -> None:
    """Start a bare interpreter and wait for its end: the control of the measure, which costs
    what the machine costs now and nothing of a hook."""
    subprocess.run(
        [sys.executable, "-I", "-S", "-c", "pass"],
        cwd=tempfile.gettempdir(),
        capture_output=True,
        timeout=30,
        check=False,
    )


def clocked(act: Callable[[], object]) -> float:
    """The milliseconds that `act` takes."""
    began = time.perf_counter()
    act()
    return (time.perf_counter() - began) * 1000


def p95(taken: list[float]) -> float:
    """The 95th percentile of the times `taken`."""
    return sorted(taken)[math.ceil(0.95 * len(taken)) - 1]


def measured(selector: str, stdin: bytes) -> tuple[float, list[float]]:
    """The 95th percentile, in milliseconds, of `RUNS` runs of the manifest's line, and the
    time of a bare interpreter's start after each run, in the same seconds."""
    hooks, bares = [], []
    for _ in range(RUNS):
        hooks.append(clocked(partial(hooked, selector, stdin)))
        bares.append(clocked(bare))
    return p95(hooks), bares


def busy(bares: list[float]) -> str | None:
    """Why the machine was busy during a measure whose bare starts took `bares`: a bare start
    much slower at p95 than at its best, or a load average over `QUIET` at its end; None when
    it was quiet."""
    best, slow = min(bares), p95(bares)
    if slow > SLOW * best:
        return f"a bare interpreter took {slow:.1f} ms at p95 against {best:.1f} ms at its best"
    load = os.getloadavg()[0]
    if load > QUIET:
        return f"the load average rose to {load:.1f}"
    return None


def over_budget(selector: str, stdin: bytes) -> list[tuple[float, str | None]]:
    """Each measure's p95 and why the machine was busy during it, while each is over the
    budget: up to `MEASURES` of them, and none as soon as one measure is within it."""
    found: list[tuple[float, str | None]] = []
    while len(found) < MEASURES:
        took, bares = measured(selector, stdin)
        if took <= BUDGET:
            return []
        found.append((took, busy(bares)))
    return found


@pytest.mark.parametrize("selector", SELECTORS)
def test_a_selector_takes_at_most_55_ms_at_p95(selector: str, tmp_path: Path) -> None:
    load = os.getloadavg()[0]
    if load > QUIET:
        pytest.skip(f"load average {load:.1f} over {QUIET}: not measured")
    workspace(tmp_path / "repo")
    found = over_budget(selector, started(tmp_path / "repo"))
    said = "; ".join(f"p95 {took:.1f} ms ({why or 'quiet'})" for took, why in found)
    if found and all(why is not None for _, why in found):
        pytest.skip(f"the machine was busy during each measure: {said}: not measured")
    assert not found, (
        f"{selector}: over {BUDGET} ms in {len(found)} measures of {RUNS} runs: {said}"
    )


def test_a_session_that_is_no_tasks_reads_no_event_and_imports_no_json(
    tmp_path: Path,
) -> None:
    workspace(tmp_path / "repo")
    call = (
        "import os; from lem.hooks import main; main.run('session-start', os.environ)"
    )
    added = imported(
        call, started(tmp_path / "repo"), CLAUDE_PLUGIN_ROOT=str(ROOT)
    ) - imported("pass", b"")
    assert "json" not in added
    with_task = imported(
        call, started(tmp_path / "repo"), LEM_TASK=SLUG, CLAUDE_PLUGIN_ROOT=str(ROOT)
    )
    assert "json" in with_task


def test_stop_inside_agterm_loads_no_page_server_or_app(tmp_path: Path) -> None:
    agterm = install(tmp_path / "agterm", [{"id": "S-1", "workspace": "W-1"}])
    call = "import os; from lem.hooks import main; main.run('stop', os.environ)"
    loaded = imported(
        call, b"", **agterm.environ(AGTERM_ENABLED="1", AGTERM_SESSION_ID="S-1")
    )
    # With no page of `lem ask page` over the session, the hook asks agterm nothing.
    assert agterm.calls() == []
    assert {"http.server", "webbrowser", "msgspec"}.isdisjoint(loaded)
    assert {
        name for name in loaded if name.startswith(("lem.cli", "lem.app", "lem.board"))
    } == set()
