"""The last published release reads every task record and the look of what waits as before while
a line of an open waits on record (`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`,
criterion 6; AGENTS.md, "A change of the form of a record takes two releases").

The line is the first write of a new state folder: session S asks "Shape SLUG here or in a new
session? (here/new)" through `shape_place.place`, before any task of the workspace exists, then a
task opens beside the line. A twin workspace holds the same task and no line. The code of the tag
of the release `.claude-plugin/plugin.json` names reads both, in a child Python as
`test_split_read_by_release.py` reads its records: the survey of the records, each record, and
`lem waiting`'s look (`app/owner/listing.told`). The two reads are the same, so the line's record
changes nothing that release shows, and only the new row is missing. The look binds the tag's
ports, whose judge reads the tag's plugin files (`kernel/paths.root`), so the child gets the tag's
`skills` and `agents` beside its `src`, as a checkout of Lem holds them.
"""

import json
import subprocess
import sys
import tarfile
from io import BytesIO
from pathlib import Path

import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import record
from fakes.repo import git_env, run_git
from fakes.terminal import FakeTerminal
from lem.app.sessions import shape_place
from lem.app.sessions.here import Here
from lem.kernel.release import named
from lem.ports.terminal import Pane
from lem.store import places, tasks

ROOT = Path(__file__).resolve().parents[2]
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


def tag_tree(folder: Path) -> Path:
    """The `src`, `skills` and `agents` of the tag of the release `plugin.json` names, extracted
    into `folder`; the `src` it holds."""
    tag = f"v{named(ROOT)}"
    ran = subprocess.run(
        ["git", "-C", str(ROOT), "archive", "--format=tar", tag, *TREE],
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
    src = tag_tree(tmp_path / "tag")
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
    assert without["readable"] == [BESIDE], without
    assert (with_line, on_record) == (without, [f"{SESSION}.{PANE}.json"])
