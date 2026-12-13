"""The release before reads every task record and the look of what waits as before while a line
of an open waits on record (`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`,
criterion 6; AGENTS.md, "A change of the form of a record takes two releases").

The line is the first write of a new state folder: session S asks "Shape SLUG here or in a new
session? (here/new)" through `shape_place.place`, before any task of the workspace exists, then a
task opens beside the line. A twin workspace holds the same task and no line. The code of the tag
of the release `BEFORE` of `tests/unit/store/before.py` names reads both, in a child Python as
`test_split_read_by_release.py` reads its records: the survey of the records, each record, and
`lem waiting`'s look (`app/owner/listing.told`). The look binds the tag's ports, whose judge reads
the tag's plugin files (`kernel/paths.root`), so the child gets the tag's `skills` and `agents`
beside its `src`, as a checkout of Lem holds them (`tests/unit/store/before_tree.py`).

Each read stands on its own: one task, export-notes, in `shaping`, no record unread, and the plain
look's export-notes row with no session. The two looks then differ by the line's own row and
nothing else (`docs/plans/2026-12-13-release-before-test-reads-before.md`, criterion 2). A release
that knows no line (0.4.31) gives the two the same look. A release that shows the line (0.4.32
and later) gives the lined look one row of `lines`, S's, a `count` one higher and a `say` whose
first line is the line's own (`said.said` puts each line's sentence before the rows and the
warnings); every other key of the look is the plain one's. The row shows in the child because its
terminal gets no agterm socket (`tests/conftest.py` clears each `AGTERM_` variable), and with no
list of agterm's every line shows (`line_looks.name_of` at v0.4.32): a release that hides the row
there fails on the one row, and does not pass as an equal look.
"""

import json
import subprocess
import sys
from typing import TYPE_CHECKING, Any

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import record
from fakes.repo import run_git
from fakes.terminal import FakeTerminal
from lem.app.sessions import shape_place
from lem.app.sessions.here import Here
from lem.ports.terminal import Pane
from lem.store import places, tasks
from unit.store.before_tree import tree

if TYPE_CHECKING:
    from pathlib import Path

# What of the tag the child reads: its code, and the plugin files its ports read.
TREE = ("src", "skills", "agents")
SLUG = "plan-limit-chip-fits-the-card"
# The task that opens beside the line, and waits for the owner with no session.
BESIDE = "export-notes"
# Session S, as agterm names it, and the stable token of the pane that asks (`AGTERM_PANE_ID`).
SESSION = "9C1E4B7A-2D3F-4A5B-8C6D-7E8F9A0B1C2D"
PANE = "7F3A9C2E-0B1D-4E8F-9A6C-5D2B1E0F4A37"
ASKS = Pane(id=SESSION, name="releases talk", workspace="W-1")
NOW = "2026-12-13T10:00:00+00:00"
# What the child shows of one workspace, as its JSON reads.
type Look = dict[str, Any]
# The child: what the tag's own code reads of each workspace, the survey, each record's status
# and the look of what waits; it stops when the `lem` it imported is not the tag's.
CHILD = """
import json
import sys
from datetime import datetime
from pathlib import Path

src, now, *checkouts = sys.argv[1:]
sys.path.insert(0, src)
import lem
import msgspec
from lem.app.owner import listing
from lem.store import survey, tasks

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
shown = []
for checkout in checkouts:
    state = Path(checkout) / ".lem" / "state"
    read = survey.records(state)
    slugs = sorted(found.task.slug for found in read.readable)
    told = listing.told(Path(checkout), None, datetime.fromisoformat(now), None)
    shown.append({
        "readable": slugs,
        "unread": list(read.unread),
        "statuses": [tasks.read(state, slug).task.status for slug in slugs],
        "waiting": msgspec.to_builtins(told.waiting),
        "say": told.say,
    })
print(json.dumps(shown))
"""


def workspace(checkout: Path) -> Here:
    """A repository with Lem set up and no state folder yet, whose command runs in the pane of
    session S."""
    checkout.mkdir(parents=True)
    run_git(checkout, "init", "--quiet", "--initial-branch=main")
    (checkout / ".lem").mkdir()
    git = ModelGit(checkout=checkout)
    terminal = FakeTerminal(panes={SESSION: ASKS}, caller=SESSION)
    ports = fake_ports(git, LocalForge(remote=git), terminal)
    where = places.workspace(checkout)
    return Here(where=where, ports=ports, caller=SESSION, home=checkout.parent / "home")


def environ_of(home: Path) -> dict[str, str]:
    """The environment of the agent in S's pane."""
    return {
        "HOME": str(home),
        "AGTERM_SESSION_ID": SESSION,
        "AGTERM_PANE": "left",
        "AGTERM_PANE_ID": PANE,
    }


def line_apart(with_line: Look, without: Look) -> None:
    """The look of the lined workspace is the plain one's with S's line beside it, and nothing
    else: the same look where the release before knows no line; where it shows lines, one row of
    `lines`, S's, a `count` one higher, a first line of `say` that is the line's own before every
    line of the plain `say`, and every other key the plain one's."""
    lined, plain = with_line["waiting"], without["waiting"]
    if "lines" not in lined:
        assert with_line == without
        return
    rows = [(row["session"], row["pane"], row["request"]) for row in lined["lines"]]
    first, *rest = with_line["say"].split("\n")
    assert (rows, plain["lines"]) == ([(SESSION, PANE, SLUG)], []), lined["lines"]
    assert lined["count"] == plain["count"] + 1, (lined["count"], plain["count"])
    assert first.startswith(f"{SLUG}: "), with_line["say"]
    assert rest == without["say"].split("\n"), (with_line["say"], without["say"])
    others = set(lined) - {"lines", "count"}
    assert {key: lined[key] for key in others} == {
        key: plain[key] for key in set(plain) - {"lines", "count"}
    }


def test_the_release_before_reads_the_records_and_what_waits_beside_a_line_of_an_open(
    tmp_path: Path,
) -> None:
    lined = workspace(tmp_path / "lined" / "checkout")
    placed = shape_place.place(lined, SLUG, environ_of(tmp_path / "lined"))
    assert placed.asks is True
    tasks.create(lined.where.state, record(BESIDE, status="shaping"))
    plain = workspace(tmp_path / "plain" / "checkout")
    tasks.create(
        places.state_of(plain.where.checkout), record(BESIDE, status="shaping")
    )
    lines = lined.where.state / "lines"
    on_record = sorted(path.name for path in lines.iterdir()) if lines.is_dir() else []
    src = tree(tmp_path / "tag", TREE) / "src"
    checkouts = (str(lined.where.checkout), str(plain.where.checkout))
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, str(src), NOW, *checkouts],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 0, ran.stderr
    with_line, without = json.loads(ran.stdout)
    assert on_record == [f"{SESSION}.{PANE}.json"]
    for shown in (with_line, without):
        read = (shown["readable"], shown["unread"], shown["statuses"])
        assert read == ([BESIDE], [], ["shaping"]), shown
    no_session = without["waiting"]["no_session"]
    assert [row["task"] for row in no_session] == [BESIDE], without
    line_apart(with_line, without)
