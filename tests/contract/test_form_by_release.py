"""The newest release tag, the release a Mac goes back to with `lem use release`, never drops a key
of a task's record that this release wrote (AGENTS.md, "A change of the form of a record takes two
releases").

Each row writes a record with this checkout's store, then runs the code of the newest tag that
`HEAD` holds (`before_tree.newest`) in a child Python on it, as
`test_mockup_read_by_release.py` does. The child reads and lists the task, and writes it once.
Its write either refuses with `record-form` and leaves the record's bytes as they were, or keeps
each key path with its value: today the tag refuses; once the newest tag knows the form and each
key, it keeps them, and the row stays green. The record is `records/before-rich.json` with a value
at each key path that `records/before-shape.json` does not hold, or at two of them alone (a
replay of PR 309), or at none, which the tag writes as before. Each key new since the tag, and not
in `MAY_DROP`, needs a form of `forms.NEEDS` above the highest form the tag writes.
"""

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

import msgspec
import pytest

from lem.records.record import Record
from lem.store import forms, places, tasks
from unit.store.before_tree import newest, tree
from unit.store.release_shape import shape
from unit.store.test_release_pair import at, covers, leaves, may_drop, outermost

if TYPE_CHECKING:
    from collections.abc import Callable

    from unit.store.release_shape import Shape

SLUG = "export-notes"
RECORDS = Path(__file__).resolve().parents[1] / "unit" / "store" / "records"
# What a tag's code needs beside its `src`: `kernel/paths.py:root` finds the plugin's files by
# the skill, and `kernel/release.py:running` reads the manifest there.
NAMES = ("src", "skills/lem/SKILL.md", ".claude-plugin/plugin.json")
# The two keys that a no-op write of 0.4.35 dropped on a copy of PR 309 (Astra's replay).
DIGEST_AND_EVIDENCE = (
    "task.criteria.red.tests[].branch_digest",
    "landing.reviews[].proof[].output_evidence",
)
# A step of a key path: a key, `[]` for each item of an array, and a tag that picks the items.
STEP = re.compile(
    r"^(?P<key>[^\[<{]+)(?P<items>\[\])?(?:<(?P<field>[^=]+)=(?P<tag>[^>]+)>)?$"
)
HEX = "^[0-9a-f]{40}$"
# The child: the tag's read and list of the task, its write once (a move to the status given, or
# no change), and the refusal's code; it stops when the `lem` it imported is not the tag's.
CHILD = """
import json
import sys
from pathlib import Path

src, state, slug, status = sys.argv[1:]
sys.path.insert(0, src)
import lem
import msgspec
from lem.kernel.errors import Refusal
from lem.store import tasks

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
state = Path(state)
read = tasks.read(state, slug)
listed = [one.task.slug for one in tasks.every(state)]


def change(record):
    if not status:
        return record
    task = msgspec.structs.replace(record.task, status=status)
    return msgspec.structs.replace(record, task=task)


try:
    tasks.update(state, slug, change, read.revision)
except Refusal as refused:
    code = refused.code
else:
    code = None
print(json.dumps({"read": read.task.slug, "listed": listed, "refused": code}))
"""
# The child: the highest form the tag writes, `forms.NEWEST` where it has it, else `SCHEMA`, and
# the shape of the tag's `Record` by this checkout's `release_shape.py`, as `move_before.py` takes
# it.
FORM_CHILD = """
import json
import sys
from pathlib import Path

src, here = sys.argv[1:]
sys.path[0:0] = [src, here]
import lem
from lem.records.record import SCHEMA, Record
from lem.store import forms
from release_shape import shape

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
print(json.dumps({"form": getattr(forms, "NEWEST", SCHEMA), "shape": shape(Record)}))
"""


@pytest.fixture(scope="module")
def newest_src(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The `src` of the newest release tag, with the files its release needs, once a module."""
    return tree(tmp_path_factory.mktemp("newest"), NAMES, newest()) / "src"


def new_paths() -> tuple[str, ...]:
    """Each key path of the current `Record` that `BEFORE`'s snapshot does not hold, nor
    `MAY_DROP`, and whose key holds no other such path."""
    before = cast(
        "Shape", json.loads((RECORDS / "before-shape.json").read_bytes())["shape"]
    )
    dropped = may_drop(before)
    fresh = [
        path
        for path in shape(Record)
        if path not in before and not any(covers(one, path) for one in dropped)
    ]
    return tuple(
        path
        for path in fresh
        if not path.endswith("[]")
        and not any(
            path.startswith((f"{one}.", f"{one}[]", f"{one}<")) for one in fresh
        )
    )


def made(path: str, now: Shape) -> object:
    """A value of the key at `path` other than its default, with a value at each key under it."""
    atoms = cast("list[str]", now[path]["type"])
    struct = next((one for one in atoms if one.startswith("struct")), None)
    if struct is not None:
        return made_struct(path, struct, now)
    if "vartuple" in atoms:
        return [made(f"{path}[]", now)]
    return made_atom(path, atoms)


def made_struct(path: str, struct: str, now: Shape) -> dict[str, object]:
    """A struct at `path` with a value at each of its keys, and its tag when it has one."""
    found = STEP.match(f"key{struct.removeprefix('struct')}")
    assert found is not None, struct
    tag = f"<{found['field']}={found['tag']}>" if found["field"] else ""
    value: dict[str, object] = {found["field"]: found["tag"]} if tag else {}
    under = f"{path}{tag}."
    for key in now:
        rest = key.removeprefix(under)
        if key.startswith(under) and not re.search(r"[.\[<{]", rest):
            value[rest] = made(key, now)
    return value


def made_atom(path: str, atoms: list[str]) -> object:
    """A value of a key that is no struct and no array."""
    literal = next((one for one in atoms if one.startswith("literal=")), None)
    if "datetime tz=True" in atoms:
        return "2026-12-19T10:00:00Z"
    if literal is not None:
        return json.loads(literal.removeprefix("literal="))
    if f"str pattern={HEX}" in atoms:
        return "5" * 40
    if "str" in atoms:
        return f"kept at {path}"
    if "int" in atoms:
        return 3
    assert "bool" in atoms, f"no value made for {path}: {atoms}"
    return True


def put(node: object, steps: list[str], prefix: str, value: object, now: Shape) -> int:
    """Set `value` at the key path `steps` under `node`, an item made for each array on the way
    that has none; the count of places set."""
    found = STEP.match(steps[0])
    assert found is not None and isinstance(node, dict), steps
    holder = cast("dict[str, object]", node)
    key, path = found["key"], f"{prefix}{steps[0]}"
    if len(steps) == 1:
        holder[key] = value
        return 1
    if not found["items"]:
        if holder.get(key) is None:
            holder[key] = made(path, now)
        return put(holder[key], steps[1:], f"{path}.", value, now)
    items = cast("list[object]", holder.get(key) or [])
    if not items and not found["field"]:
        items.append(made(f"{prefix}{key}[]", now))
    holder[key] = items
    picked = [
        one
        for one in items
        if not found["field"]
        or cast("dict[str, object]", one).get(found["field"]) == found["tag"]
    ]
    return sum(put(one, steps[1:], f"{path}.", value, now) for one in picked)


def written(state: Path, began: str, status: str, paths: tuple[str, ...]) -> bytes:
    """The rich record of `BEFORE`, begun on `began`, at `status`, with a value at each of
    `paths`, as this checkout's store writes it; its bytes."""
    body = json.loads((RECORDS / "before-rich.json").read_bytes())
    body["release"] = body["went_on"] = began
    body["task"]["status"] = status
    now = shape(Record)
    for path in paths:
        set_at = put(body, path.split("."), "", made(path, now), now)
        assert set_at, f"records/before-rich.json holds no place for {path}"
    tasks.create(state, msgspec.json.decode(json.dumps(body), type=Record))
    return (places.task_folder(state, SLUG) / tasks.RECORD).read_bytes()


def by_tag(src: Path, state: Path, status: str = "") -> dict[str, object]:
    """What the tag's code read, listed and refused, in a child Python."""
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, str(src), str(state), SLUG, status],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 0, ran.stderr
    return cast("dict[str, object]", json.loads(ran.stdout))


def state_in(tmp_path: Path) -> Path:
    """The state folder of a checkout with no task."""
    checkout = tmp_path / "checkout"
    (checkout / ".lem").mkdir(parents=True)
    return places.state_of(checkout)


def refused_or_kept(tmp_path: Path, src: Path, paths: tuple[str, ...]) -> None:
    """Criteria 1 and 2: the tag reads and lists the task, and its write refuses with
    `record-form` and keeps the bytes, or keeps each key path with its value."""
    state = state_in(tmp_path)
    before = written(state, newest().removeprefix("v"), "building", paths)
    said = by_tag(src, state)
    assert (said["read"], said["listed"]) == (SLUG, [SLUG])
    after = (places.task_folder(state, SLUG) / tasks.RECORD).read_bytes()
    if said["refused"] is not None:
        assert (said["refused"], after) == ("record-form", before)
        return
    was, now = json.loads(before), json.loads(after)
    lost = {
        path: (value, at(now, path))
        for path, value in leaves(was)
        if path != ("revision",) and at(now, path) != value
    }
    assert lost == {}


def row_c1_a_record_with_each_new_key_is_refused_or_kept_by_the_newest_tag(
    tmp_path: Path, src: Path
) -> None:
    refused_or_kept(tmp_path, src, new_paths())


def row_c1_a_record_with_only_the_digest_and_the_evidence_is_refused_or_kept(
    tmp_path: Path, src: Path
) -> None:
    refused_or_kept(tmp_path, src, DIGEST_AND_EVIDENCE)


def row_c3_a_record_with_no_new_key_moves_to_building_on_the_newest_tag(
    tmp_path: Path, src: Path
) -> None:
    state = state_in(tmp_path)
    written(state, newest().removeprefix("v"), "shaping", ())
    said = by_tag(src, state, "building")
    assert (said["read"], said["listed"], said["refused"]) == (SLUG, [SLUG], None)
    assert tasks.read(state, SLUG).task.status == "building"


def of_tag(src: Path) -> tuple[int, Shape]:
    """The highest form the tag whose `src` is `src` writes, and the shape of its `Record`."""
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", FORM_CHILD, str(src), str(RECORDS.parent)],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 0, ran.stderr
    said = json.loads(ran.stdout)
    return int(said["form"]), cast("Shape", said["shape"])


def row_the_newest_form_is_not_below_the_newest_tags(tmp_path: Path, src: Path) -> None:
    form, _ = of_tag(src)
    assert form <= forms.NEWEST


def row_c5_each_key_new_since_the_newest_tag_needs_a_form_above_the_tags(
    tmp_path: Path, src: Path
) -> None:
    written_up_to, held = of_tag(src)
    dropped = may_drop(held)
    cheap: list[str] = []
    for path in outermost([path for path in shape(Record) if path not in held]):
        if any(covers(one, path) for one in dropped):
            continue
        priced = (form for entry, form in forms.NEEDS.items() if covers(entry, path))
        form = max(priced, default=None)
        if form is None or form <= written_up_to:
            cheap.append(
                f"{path}: new since {newest()}, which writes the forms up to "
                f"{written_up_to}, and its form in src/lem/store/forms.py is {form}; "
                "give it a form above, or name it in tests/unit/store/test_release_pair.py "
                "with the reason if that release may lose it"
            )
    assert cheap == []


ROWS: tuple[Callable[[Path, Path], None], ...] = (
    row_c1_a_record_with_each_new_key_is_refused_or_kept_by_the_newest_tag,
    row_c1_a_record_with_only_the_digest_and_the_evidence_is_refused_or_kept,
    row_c3_a_record_with_no_new_key_moves_to_building_on_the_newest_tag,
    row_the_newest_form_is_not_below_the_newest_tags,
    row_c5_each_key_new_since_the_newest_tag_needs_a_form_above_the_tags,
)


@pytest.mark.parametrize(
    "row", ROWS, ids=[one.__name__.removeprefix("row_") for one in ROWS]
)
def test_the_newest_tag_keeps_or_refuses(
    row: Callable[[Path, Path], None], tmp_path: Path, newest_src: Path
) -> None:
    row(tmp_path, newest_src)
