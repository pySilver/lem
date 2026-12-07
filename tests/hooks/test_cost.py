"""What a hook costs a session's start: each selector imports only its allowed list of modules
(the design's part 5, part 11 item 5), read with `-X importtime`, which gives the same answer on
any machine at any load. No case here bounds the time of a hook: the comment where that case
stood says why."""

import json
import os
import subprocess
import sys
import tempfile
from typing import TYPE_CHECKING

import pytest

from contract.agterm_standin import install
from hooks.claude_code import (
    GUI_PATH,
    ROOT,
    SELECTORS,
    SLUG,
    started,
    workspace,
)

if TYPE_CHECKING:
    from pathlib import Path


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


# A case here bounded each selector at 55 ms at p95 from the manifest line, and was deleted (task
# flaky-checks-fixed-not-rerun, 2026-12-07, the owner's choice on its breaker): on a busy machine
# no fixed limit tells a hook that is 40 ms slower from an unchanged one. On this Mac, at a load
# of 7.7 to 27.5 on 10 cores, an unchanged `corrections` took 79.6 ms at p95 over a bare Python
# start, while a `stop` with 40 ms more work took 62.1 ms over it; with 100 runs a measure, the
# two sides were only 6.1 ms apart. The gap of a hook grows with the load faster than a bare
# start's, so a limit set at one load is crossed at another. The case above still fails a new
# import, the usual way a hook gets slower, on any machine at any load; a hook that gets slower
# with no new import is caught by nothing.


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
