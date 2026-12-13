"""The last published release reads the records of the night, the retro and the scan that this
release writes with its review (`docs/plans/2026-12-13-repository-review-one-message.md`,
criterion 7; AGENTS.md, "A change of the form of a record takes two releases").

A day of lem: two runs of the night, one of which proposes nothing, a retro whose read ends with
its count of builder decisions, and a scan's proposal filed in lem. The judge passes one proposal
of each kind with its harm and refutes one, the retro's step 7 sends the review with its explainer
page, and the next day's retro, which proposes nothing, sends its count alone. Each record is
written by this checkout's own add, verdict, review and tell (`adding.added`,
`verdicting.judged`, `review_due.reviewed`, `telling.told`), on the fake Inbox.

Then the code of the release's tag reads that state folder, as `test_split_read_by_release.py`
reads its records: `git archive` gives the tag's `src`, and a child Python of the same `.venv` reads
with it first on its path. It reads each day record with no refusal; its list gives no proposal
waiting for a verdict, so its judge judges none again, and each pass as one whose item is not
there (decision 1 of the plan of the whole), since no pass wrote an item; its tell finds every run
told, so it sends no message of its own; and it reads each told file's receipt.
"""

import datetime as dt
import json
import subprocess
import sys
import tarfile
from io import BytesIO
from pathlib import Path

import pytest

from fakes.plannotator import FakePlannotator
from fakes.repo import git_env
from lem.addons.proposals import adding, review_due, telling, verdicting, verdicts
from lem.addons.proposals.given import Given, RunGiven
from lem.kernel.release import named
from unit.task.spaces import workspace

ROOT = Path(__file__).resolve().parents[2]
MON = dt.date(2026, 12, 14)
TUE = dt.date(2026, 12, 15)
COUNT = "builder decisions the plan did not take: 7 in 2 tasks (gift-note 4, export 3)"
# The child: what the tag's own code reads of the state folder; it stops when the `lem` it
# imported is not the tag's.
CHILD = """
import json
import sys
from pathlib import Path

src, state = sys.argv[1:]
sys.path.insert(0, src)
import lem
from lem.addons.proposals import days, listing, notes_open, told_plan

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
state = Path(state)
read = listing.listed(state)
sends, _ = told_plan.planned(state)
print(json.dumps({
    "records": sorted(f"{kind} of {record.date}" for kind, _, record in days.every(state)),
    "undecided": [one.name for one in read.undecided],
    "passed": sorted([one.name, one.there] for one in read.passed),
    "sends": [path.name for _, path in sends],
    "receipts": len(notes_open.receipts_of(state)),
}))
"""


def tag_src(folder: Path) -> Path:
    """The `src` of the tag of the release `plugin.json` names, extracted into `folder`."""
    tag = f"v{named(ROOT)}"
    ran = subprocess.run(
        ["git", "-C", str(ROOT), "archive", "--format=tar", tag, "src"],
        capture_output=True,
        env=git_env(),
        check=False,
        timeout=120,
    )
    if ran.returncode:
        said = ran.stderr.decode(errors="replace").strip()
        pytest.fail(
            f"git archive {tag} failed in {ROOT}: {said}; run `git fetch --tags` there, "
            "then run the case again",
            pytrace=False,
        )
    with tarfile.open(fileobj=BytesIO(ran.stdout)) as archive:
        archive.extractall(folder, filter="data")
    return folder / "src"


def proposed(moves: tuple[str, ...], read: str = "the code") -> RunGiven:
    """A run that proposes `moves`, after its read `read`."""
    given = tuple(
        Given(
            area="tests",
            move=move,
            body=f"Why: {move.lower()}",
            source="the records",
            where="tests/serve.py",
        )
        for move in moves
    )
    return RunGiven(read=read, proposals=given)


def at(day: dt.date, hour: int) -> dt.datetime:
    """The moment `hour` o'clock of `day`."""
    return dt.datetime.combine(day, dt.time(hour), tzinfo=dt.UTC)


def passed(name: str, harm: int) -> verdicts.VerdictGiven:
    """The judge's pass of `name` with the harm `harm`."""
    return verdicts.VerdictGiven(
        proposal=name, passed="tests", harm=harm, why=f"{name} costs a run"
    )


def step_seven(
    inbox: FakePlannotator, checkout: Path, state: Path, day: dt.date
) -> str:
    """The retro's step 7 on `day`: `lem proposals review`, then one `lem proposals tell`, with
    an explainer page that names each chosen finding when a review is due; what went."""
    due = review_due.reviewed(state, checkout, day)
    page = None
    if due.due == "review":
        path = checkout.parent / f"page-{day}.html"
        names = "".join(f"<li>{one.name}</li>" for one in due.findings)
        path.write_text(f"<html><body><ul>{names}</ul></body></html>", "utf-8")
        page = str(path)
    return telling.told(inbox, checkout, state, at(day, 7), page).went


def test_the_release_before_reads_the_records_of_the_review_with_no_refusal(
    tmp_path: Path,
) -> None:
    space = workspace(tmp_path / "lem")
    state = space.state
    adding.added(state, "night", MON, proposed(("Wait", "Retry")), at(MON, 3))
    adding.added(state, "night", MON, proposed(()), at(MON, 4))
    retro = proposed(("Time",), f"the tasks since the last retro\n{COUNT}")
    adding.added(state, "retro", MON, retro, at(MON, 6))
    adding.added(state, "scan", MON, proposed(("Name",)), at(MON, 5))
    given = verdicts.VerdictsGiven(
        verdicts=(
            passed("night of 2026-12-14 #1", 4),
            verdicts.VerdictGiven(proposal="night of 2026-12-14 #2", refuted="no"),
            passed("retro of 2026-12-14 #1", 3),
            passed("scan of 2026-12-14 #1", 2),
        )
    )
    verdicting.judged(state, given, MON)
    inbox = FakePlannotator()
    monday = step_seven(inbox, space.checkout, state, MON)
    tuesday = proposed((), f"the tasks since the last retro\n{COUNT}")
    adding.added(state, "retro", TUE, tuesday, at(TUE, 6))
    went = (monday, step_seven(inbox, space.checkout, state, TUE))
    assert went == ("review", "count"), went
    src = tag_src(tmp_path / "tag")

    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, str(src), str(state)],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )

    assert ran.returncode == 0, ran.stderr
    read = json.loads(ran.stdout)
    assert read["records"] == [
        "night of 2026-12-14",
        "retro of 2026-12-14",
        "retro of 2026-12-15",
        "scan of 2026-12-14",
    ]
    assert read["undecided"] == []
    assert read["passed"] == [
        ["night of 2026-12-14 #1", False],
        ["retro of 2026-12-14 #1", False],
        ["scan of 2026-12-14 #1", False],
    ]
    assert read["sends"] == []
    assert read["receipts"] == 3
