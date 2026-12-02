"""`tools/decision_count.py`, run as a person runs it, on a count that the test writes: the
decisions of the span by level, the gate's citations counted together, the picks by time, a
line older than the span left out, and a broken line and one after now skipped and counted."""

import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from lem.records.counted import Settled
from lem.store import count

TOOL = Path(__file__).parents[3] / "tools" / "decision_count.py"
RULING = "ruling: the stub's port is 8080"


def test_the_tool_counts_the_span_and_the_lines_it_skipped(tmp_path: Path) -> None:
    now = datetime.now(UTC).replace(microsecond=0)
    hour = now - timedelta(hours=1)
    lines = (
        Settled(
            at=now - timedelta(days=30),
            task="t-0",
            by="gate",
            what="Old?",
            chose="a",
            why="old",
        ),
        Settled(
            at=hour, task="t-1", by="gate", what="Which port?", chose="8080", why=RULING
        ),
        Settled(at=hour, task="t-2", by="gate", what="Port?", chose="8080", why=RULING),
        Settled(
            at=hour,
            task="t-2",
            by="gate",
            what="Host?",
            chose="local",
            why="his answer in t-1",
        ),
        Settled(
            at=hour, task="t-2", by="personas", what="Note?", chose="yes", why="3 of 3"
        ),
        Settled(
            at=hour, task="t-1", by="lem", what="A or B?", chose="A", why="w", waited=31
        ),
        Settled(
            at=now + timedelta(days=1),
            task="t-3",
            by="gate",
            what="Later?",
            chose="b",
            why="x",
        ),
    )
    count.appended(tmp_path, lines)
    with (tmp_path / count.COUNT).open("ab") as file:
        file.write(b'{"kind": "settled", "at": "not a time"}\n')
    run = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            str(TOOL),
            "--state",
            str(tmp_path),
            "--days",
            "7",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    said = run.stdout.splitlines()
    assert said[0].startswith(f"{tmp_path / count.COUNT}, ")
    assert said[0].endswith(" UTC (7 days)")
    assert said[1:-1] == [
        "Decisions settled without the owner: 5",
        "  gate          3",
        f"       2  {RULING}",
        "       1  his answer in t-1",
        "  lem           1",
        "  personas      1",
        "Picks by time: 1",
        "Lines skipped (not readable, or after now): 2",
    ]
    assert said[-1].startswith(
        "The questions that reached the owner are not counted here"
    )
