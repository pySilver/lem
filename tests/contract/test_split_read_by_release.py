"""The last published release reads what a split of this change writes
(`docs/plans/2026-12-12-split-names-what-each-part-needs.md`, criterion 7; AGENTS.md, "A change
of the form of a record takes two releases"): after the split of `saved-items`, whose
android-saved-list names save-endpoint and not the heading just above it, that release still
reads the feature queued after its three parts, and android-saved-list queued after save-endpoint.

The release is the one `.claude-plugin/plugin.json` names, which is the last published one
between two releases. The case writes the records with this checkout's split, then reads them
with the code of that release's tag: `git archive` gives the tag's `src` (no checkout, no
worktree, no branch), and a child Python of the same `.venv` reads with that `src` first on its
path, as `tests/unit/store/move_before.py` does. A child, and never an import here: pytest has
imported this checkout's `lem` already."""

import json
import subprocess
import sys
import tarfile
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path

import pytest

from fakes.records import record
from fakes.repo import git_env
from lem.kernel.release import named
from lem.model.criteria import digest
from lem.model.criteria.read import sheet_of
from lem.model.task import part_carry, part_record, parts, split_records
from lem.records.approvals import Approval
from lem.records.criteria import Criteria
from lem.records.task import Shape
from lem.store import places, tasks

ROOT = Path(__file__).resolve().parents[2]
FEATURE = "saved-items"
NOW = datetime(2026, 12, 12, 10, 0, tzinfo=UTC)
SHAPE = Shape(type="feat", why="a new feature", track="full", then="interview")
SIZE = "Size: full, because the server, the iOS app and the Android app save items."
PAGE = f"""## Acceptance criteria

{SIZE}

### save-endpoint: the server saves an item (independent)

1. The server saves an item: a POST of item 7 answers 201, and item 7 is saved.

### ios-save-button: the iOS app saves the item it shows (after save-endpoint)

2. The iOS app saves the item it shows: a tap on Save of item 7 saves item 7.

### android-saved-list: the Android app lists the saved items (after save-endpoint)

3. The Android app lists the saved items: items 7 and 9 saved show 2 rows.
"""
SLUGS = (FEATURE, "save-endpoint", "ios-save-button", "android-saved-list")
# The child: the status and the `after` of each task, as the tag's own store reads them; it
# stops when the `lem` it imported is not the tag's.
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
    found = tasks.read(Path(state), slug).task
    shown[slug] = [found.status, list(found.after)]
print(json.dumps(shown))
"""


def written(state: Path) -> None:
    """The records of the split of `saved-items` that the owner approved as PAGE: the feature
    queued after its parts, then each part, as `lem task split` writes them."""
    criteria = sheet_of(PAGE, "criteria.md").criteria
    approval = Approval(
        number=1,
        at=NOW,
        by="owner",
        size="full",
        why=SIZE,
        digest=digest.of_texts("full", criteria),
        criteria=criteria,
    )
    kept = Criteria(
        size="full",
        why=SIZE,
        criteria=criteria,
        digest=digest.of_tests("full", criteria),
        approvals=(approval,),
    )
    feature = record(
        FEATURE, ask="items can be saved", status="building", shape=SHAPE, criteria=kept
    )
    found = parts.parts_of(FEATURE, criteria)
    queued = split_records.queued(feature, found=found, now=NOW)
    tasks.create(state, queued)
    for part in found:
        carried = part_carry.carried(queued.task, approval, part.criteria)
        tasks.create(state, part_record.part_record(queued.task, part, carried, NOW))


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
            f"git archive {tag} src failed in {ROOT}: {said}; run `git fetch --tags` there, "
            "then run the case again",
            pytrace=False,
        )
    with tarfile.open(fileobj=BytesIO(ran.stdout)) as archive:
        archive.extractall(folder, filter="data")
    return folder / "src"


def test_the_release_before_reads_the_parts_queued_after_the_parts_their_marks_name(
    tmp_path: Path,
) -> None:
    checkout = tmp_path / "checkout"
    (checkout / ".lem").mkdir(parents=True)
    state = places.state_of(checkout)
    written(state)
    src = tag_src(tmp_path / "tag")
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, str(src), str(state), *SLUGS],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 0, ran.stderr
    shown = json.loads(ran.stdout)
    assert (shown[FEATURE], shown["android-saved-list"]) == (
        ["queued", ["save-endpoint", "ios-save-button", "android-saved-list"]],
        ["queued", ["save-endpoint"]],
    )
