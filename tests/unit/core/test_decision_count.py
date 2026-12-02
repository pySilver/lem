"""`tools/question_count.py`, run as a person runs it, on a count that the test writes: the
questions of the span by kind, a question of two lines counted once, the waits, the picks by
time, the decisions by level, and a broken line skipped and counted."""

import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from lem.records.counted import Asked, Ended, Settled
from lem.store import count

TOOL = Path(__file__).parents[3] / "tools" / "question_count.py"


def test_the_tool_counts_the_span_and_the_lines_it_skipped(tmp_path: Path) -> None:
    now = datetime.now(UTC).replace(microsecond=0)
    hour = now - timedelta(hours=1)
    old = now - timedelta(days=30)
    lines = (
        Asked(at=old, task="t-0", id="card:P0", on="card", words="Long ago?"),
        Asked(at=hour, task="t-1", id="card:P1", on="card", words="A or B?"),
        Ended(at=now, task="t-1", id="card:P1", on="card", how="taken", waited=1800),
        Asked(at=hour, task="t-2", id="card:P2", on="card", words="C or D?"),
        Ended(at=now, task="t-2", id="card:P2", on="card", how="answered", waited=600),
        Asked(at=hour, task="t-2", id="criteria:1", on="criteria", words="Yes?"),
        Asked(at=hour, task="t-2", id="criteria:1", on="criteria", words="Yes?"),
        Ended(
            at=now,
            task="t-2",
            id="criteria:1",
            on="criteria",
            how="answered",
            waited=7500,
        ),
        Asked(at=hour, task="t-3", id="breaker:1:1", on="breaker", words="Stop?"),
        Settled(at=hour, task="t-1", by="gate", words="Which port?", chose="8080"),
        Settled(at=hour, task="t-2", by="gate", words="Which host?", chose="local"),
        Settled(at=now, task="t-1", by="lem", words="A or B?", chose="A"),
    )
    count.appended(tmp_path, lines)
    with (tmp_path / count.COUNT).open("ab") as file:
        file.write(b'{"kind": "asked", "at": "not a time"}\n')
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
    assert said[1:] == [
        "Questions that reached the owner: 4",
        "  breaker       1 asked,    0 ended, wait: -",
        "  card          2 asked,    2 ended, wait: median 20 min, longest 30 min",
        "  criteria      1 asked,    1 ended, wait: median 2 h 05 min, longest 2 h 05 min",
        "All that ended: median 30 min, longest 2 h 05 min",
        "Taken by time: 1",
        "Decisions settled without the owner: 3",
        "  gate          2",
        "  lem           1",
        "Lines skipped (not readable): 1",
    ]
    assert said[0].startswith(f"{tmp_path / count.COUNT}, ")
    assert said[0].endswith(" UTC (7 days)")
