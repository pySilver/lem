"""The release before reads a task's record that holds the ask of a version of the mockup, and
this release reads the ask that the release before wrote
(`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, criterion 7; AGENTS.md, "A change
of the form of a record takes two releases").

This release writes the version's name on its ask (`Ask.mockup`), a key the release before does
not have, and the replies of his words on a version that a take read on its question
(`Question.late`) and on the ask (`Ask.handled`), keys both have. The case writes a record with an
ask of the release before's form (`world.OLD_ASK`) and the ask of `mockup-2.html`, answered, with
this checkout's store, then reads it with the code of the release `BEFORE` of
`tests/unit/store/before.py`, and of the newest release `HEAD` holds (0.4.33 while this change is
unreleased, the release a Mac goes back to from `main`), each in a child Python:
`tests/unit/store/before_tree.py` gives the tag's `src` by `git archive`, and the child reads with
that `src` first on its path, as `test_split_read_by_release.py` does (the repair after round 5 of
the task's landing, part 4)."""

import json
import subprocess
import sys
from typing import TYPE_CHECKING

import msgspec

from fakes.records import record
from lem.records.asks import Ask
from lem.store import places, tasks
from unit.asks import world
from unit.store.before_tree import TAG, newest, tree

if TYPE_CHECKING:
    from pathlib import Path

SLUG = world.SLUG
VERSION_ID = "q2-20261214T200000Z"
# The ask of the version `mockup-2.html`, as this release writes it: the old ask's form with the
# version's own question and its name.
VERSION = {
    **world.OLD_ASK,
    "id": VERSION_ID,
    "path": f"ask/{VERSION_ID}/question.md",
    "idempotency_key": f"lem-{SLUG}-{VERSION_ID}",
    "questions": [
        {
            "number": 1,
            "block": "question",
            "prompt": "Is the mockup right?",
            "options": ["Change it", "It is right", "Cancel the task"],
            "key": "q-1",
            "state": "answered",
            "answer": {
                "words": "It is right",
                "picked": ["It is right"],
                "note": "looks good, go on",
                "source": "inbox",
                "at": "2026-12-14T20:05:00Z",
                "reply": "msg_7",
            },
            "late": ["msg_6", "msg_7"],
        }
    ],
    "pages": [],
    "due": [],
    "handled": ["msg_6", "msg_7"],
    "mockup": "mockup-2.html",
}
# The child: each ask of the task, by its id with the state of each question, as the tag's own
# store reads them; it stops when the `lem` it imported is not the tag's.
CHILD = """
import json
import sys
from pathlib import Path

src, state, slug = sys.argv[1:]
sys.path.insert(0, src)
import lem
from lem.store import tasks

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
asks = tasks.read(Path(state), slug).task.asks
print(json.dumps([[one.id, [question.state for question in one.questions]] for one in asks]))
"""


def test_the_release_before_reads_the_ask_of_a_version_and_this_release_the_old_ask(
    tmp_path: Path,
) -> None:
    checkout = tmp_path / "checkout"
    (checkout / ".lem").mkdir(parents=True)
    state = places.state_of(checkout)
    asks = tuple(
        msgspec.json.decode(msgspec.json.encode(one), type=Ask)
        for one in (world.OLD_ASK, VERSION)
    )
    tasks.create(state, record(SLUG, status="shaping", asks=asks))
    written = json.loads((state / "tasks" / SLUG / "task.json").read_bytes())
    old, version = written["task"]["asks"]

    # this release keeps the version's name on its ask, and each key of the old ask
    assert version.get("mockup") == "mockup-2.html"
    assert "mockup" not in old
    assert world.keys_of(world.OLD_ASK) <= world.keys_of(old)
    read = tasks.read(state, SLUG).task.asks
    assert [one.mockup for one in read] == [None, "mockup-2.html"]
    # the release before, and the newest release, read both asks of the record this release
    # wrote
    for tag in dict.fromkeys((TAG, newest())):
        src = tree(tmp_path / tag, ("src",), tag) / "src"
        ran = subprocess.run(
            [sys.executable, "-I", "-B", "-c", CHILD, str(src), str(state), SLUG],
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
        assert ran.returncode == 0, f"{tag}: {ran.stderr}"
        assert json.loads(ran.stdout) == [
            [world.OLD_ASK["id"], ["answered", "open"]],
            [VERSION_ID, ["answered"]],
        ], tag
