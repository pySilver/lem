"""The release before reads what a start again of this change writes
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`, task 4, criterion 10; AGENTS.md, "A
change of the form of a record takes two releases"): the breaker's stored question with its three
answers, the old task's record, dropped with its line, and the new task's record, which names the
old one and holds the owner's word as its first decision.

The owner starts `gift-note-export` again after its breaker 2, through `lem task again` on real
git and the forge, as `tests/contract/test_task_again.py` does it. A third task, `wrap-export`,
holds the question of its breaker 1 as a resume asks it again (`breaker_question.renewed`). Then
the code of the tag of `BEFORE` (`tests/unit/store/before.py`) reads the state folder, as
`test_split_read_by_release.py` reads its records: `tests/unit/store/before_tree.py` gives the
tag's `src` by `git archive`, and a child Python of the same `.venv` reads with it first on its
path. On the code before the change, `lem task again` is no command, and the stored question has
two answers.
"""

import json
import subprocess
import sys
from typing import TYPE_CHECKING

from msgspec.structs import replace

from contract.test_task_again import NEW, OLD, shop, started
from fakes.records import MOMENT, record
from lem.model.task import breaker_question
from lem.records.holds import BreakerHold
from lem.store import tasks
from unit.store.before_tree import tree

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

WRAPPED = "wrap-export"
# The child: what the tag's own store reads of each task; it stops when the `lem` it imported is
# not the tag's.
CHILD = """
import json
import sys
from pathlib import Path

src, state, *slugs = sys.argv[1:]
sys.path.insert(0, src)
import lem
from lem.store import tasks

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
shown = {}
for slug in slugs:
    found = tasks.read(Path(state), slug)
    task = found.task
    lines = [entry.line for entry in found.journal if hasattr(entry, "line")]
    first = task.decisions[0] if task.decisions else None
    shown[slug] = {
        "status": task.status,
        "line": lines[-1] if lines else None,
        "resumed_from": task.resumed_from,
        "first": [type(first).__name__, getattr(first, "by", None)] if first else None,
        "proof": getattr(getattr(first, "proof", None), "source", None),
        "options": [list(one.options) for one in task.questions],
    }
print(json.dumps(shown))
"""


def test_criterion_10_the_release_before_reads_the_three_answers_and_both_tasks(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    made = shop(tmp_path, monkeypatch)
    started(capsys, made)
    hold = BreakerHold(number=1, since=MOMENT)
    held = record(WRAPPED, ask="wrap the export", status="building")
    task = breaker_question.renewed(held.task, hold, MOMENT)
    tasks.create(made.space.state, replace(held, task=task))
    src = tree(tmp_path / "tag", ("src",)) / "src"
    slugs = (OLD, NEW, WRAPPED)
    ran = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            "-c",
            CHILD,
            str(src),
            str(made.space.state),
            *slugs,
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 0, ran.stderr
    shown = json.loads(ran.stdout)
    old, new, wrapped = (shown[slug] for slug in slugs)
    assert (old["status"], old["line"]) == ("dropped", f"started again as {NEW}"), old
    assert (new["status"], new["resumed_from"]) == ("shaping", OLD), new
    assert (new["first"], new["proof"]) == (["Taken", "owner"], "typed"), new
    assert wrapped["options"] == [["help", "again", "drop"]], wrapped
