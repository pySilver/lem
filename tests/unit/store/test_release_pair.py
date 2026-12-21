"""The release pair, one row of the table for each rule. This release reads a rich record that
`BEFORE` wrote, and its write keeps each key path of it (C084). A record of `BEFORE` with the
keys of the features that leave now, `mode: "alone"`, a `Parked` hold and `went_on`, still
decodes (X024 checks that read alone). The record types keep each key, tag and default of the
types of `BEFORE` (C085), so that `BEFORE` reads what this release writes (AGENTS.md, "a change
of the form of a record takes two releases").

The three files of `records/` are `BEFORE`'s, made with the types and the code of its tag, never
with this release's, and each names the release it was made at. A release that moves `BEFORE`
takes the three again with `.venv/bin/python -I -B tests/unit/store/move_before.py RELEASE`,
which runs the code of the tag `vRELEASE` in a child Python (its docstring says how):

- `before-rich.json` and `before-leaving.json` are records that `store/tasks.py:encode` of the tag
  wrote. The rich one holds every key path it held when it was made, one journal entry of each
  kind, and no value for a key that a later tag added: the command decodes it with
  `records/record.py:Record` of the new tag and writes it with that tag's `encode`, which adds
  nothing. The other holds the keys of the features that leave now. The command sets `release`
  and `went_on` of each to `BEFORE`, to model a task begun and carried on in the same release.
- `before-shape.json` is `release_shape.py:shape` of the tag's `Record`, one key path on a line,
  as `{"release": BEFORE, "shape": ...}`.

A tag or a literal value that this release reads and `BEFORE` does not passes C085 only through
`READ_NOW`, with the line of the change that reads it: `BEFORE`'s reader refuses a tag or a value
it does not know (a closed union of msgspec, as `records/journal/entry.py:Entry`), so this release
may read it but writes it only from the next release on. Each entry must be absent from the
snapshot, so the list empties when `BEFORE` moves past it.
"""

import json
from pathlib import Path
from typing import TYPE_CHECKING, cast

import msgspec
import pytest

from lem.records.record import Record
from lem.store import forms, guard, tasks
from unit.store.before import BEFORE
from unit.store.release_shape import shape

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from unit.store.release_shape import Shape

SLUG = "export-notes"
RECORDS = Path(__file__).resolve().parent / "records"
# Each tag or literal value this release reads and writes only from the next release: its key
# path, its atom as `release_shape.py` writes it, and the line of the change that reads it.
READ_NOW: tuple[tuple[str, str, str], ...] = ()
# Each key path new since `BEFORE` that the release before may drop, with the reason: a write of
# that release loses it with no refusal, since `store/forms.py:NEEDS` does not name it. An entry
# covers the paths under it; one whose path the snapshot holds, or whose reason is blank, covers
# nothing.
MAY_DROP: tuple[tuple[str, str], ...] = (
    (
        "task.again_heard",
        (
            "the note of each reply to a start again's question that a session listed: a note "
            "counts only while `lem ask show` still lists its reply, whatever kept the reply "
            "open (no intent, no spent word and no newer question ended it, as a refusal at a "
            "newer breaker's question or at `again-base` spends nothing, and the task did not "
            "end); without it, the server may wake the live session once more for each such "
            "reply and that session lists it once more, which costs one more wake and, for a "
            "pick of Start again, one more run of it, which says its refusal once more in his "
            "thread or, for a pick on the newest question whose refusal's cause is gone, "
            "starts the task again on his own pick, as its next listing would with the note; "
            "for his other words, one more answer in his thread"
        ),
    ),
)
# A key path of a JSON value: its keys and its indexes.
type KeyPath = tuple[str | int, ...]


def state_of(tmp_path: Path) -> Path:
    """A state folder of this Lem's form, with no task."""
    state = tmp_path / "checkout" / ".lem" / "state"
    state.mkdir(parents=True)
    guard.writable(state)
    return state


def leaves(value: object, path: KeyPath = ()) -> Iterator[tuple[KeyPath, object]]:
    """Each leaf of a JSON value with its key path; an empty object or array is a leaf."""
    if isinstance(value, dict) and value:
        for key, inner in cast("dict[str, object]", value).items():
            yield from leaves(inner, (*path, key))
    elif isinstance(value, list) and value:
        for index, inner in enumerate(cast("list[object]", value)):
            yield from leaves(inner, (*path, index))
    else:
        yield path, value


def at(value: object, path: KeyPath) -> object:
    """The value at `path`, or the text `missing` when the path is not there."""
    for step in path:
        if isinstance(value, dict) and step in value:
            value = cast("dict[str, object]", value)[cast("str", step)]
        elif isinstance(value, list) and isinstance(step, int) and step < len(value):
            value = cast("list[object]", value)[step]
        else:
            return "missing"
    return value


def placed(tmp_path: Path, name: str) -> Path:
    """A state folder whose task export-notes is the record `name` of `BEFORE`; fails when the
    file is a record of another release."""
    body = (RECORDS / name).read_bytes()
    release = json.loads(body)["release"]
    assert release == BEFORE, (
        f"records/{name} is a record of {release}, and BEFORE is {BEFORE}: "
        f"run .venv/bin/python -I -B tests/unit/store/move_before.py {BEFORE}"
    )
    state = state_of(tmp_path)
    folder = state / "tasks" / SLUG
    folder.mkdir(parents=True)
    (folder / "task.json").write_bytes(body)
    return state


def kept_on_a_write(tmp_path: Path, name: str) -> None:
    """The record `name` of `BEFORE` reads, and a write of it by this release keeps each key
    path with its value; only its revision moves on."""
    state = placed(tmp_path, name)
    before = json.loads((RECORDS / name).read_bytes())
    read = tasks.read(state, SLUG)
    tasks.update(state, SLUG, lambda record: record, read.revision)
    written = json.loads((state / "tasks" / SLUG / "task.json").read_bytes())
    assert written["revision"] == before["revision"] + 1
    lost = {
        path: (value, at(written, path))
        for path, value in leaves(before)
        if path != ("revision",) and at(written, path) != value
    }
    assert lost == {}


def row_c084_a_rich_record_of_before_reads_and_a_write_keeps_each_key_path(
    tmp_path: Path,
) -> None:
    kept_on_a_write(tmp_path, "before-rich.json")


def row_x024_a_record_of_before_with_the_keys_of_the_features_that_leave_now_still_decodes(
    tmp_path: Path,
) -> None:
    before = json.loads((RECORDS / "before-leaving.json").read_bytes())
    assert (before["task"]["mode"], before["task"]["hold"]["kind"]) == (
        "alone",
        "parked",
    )
    assert before["went_on"] == BEFORE
    state = placed(tmp_path, "before-leaving.json")
    read = tasks.read(state, SLUG)
    assert (read.task.slug, read.release, read.revision) == (
        SLUG,
        BEFORE,
        before["revision"],
    )


def snapshot() -> Shape:
    """The shape of the record types at `BEFORE`; fails when the file was taken at another
    release."""
    taken = json.loads((RECORDS / "before-shape.json").read_bytes())
    assert taken["release"] == BEFORE, (
        f"records/before-shape.json was taken at {taken['release']}, and BEFORE is {BEFORE}: "
        f"run .venv/bin/python -I -B tests/unit/store/move_before.py {BEFORE}"
    )
    return cast("Shape", taken["shape"])


def atoms(entry: dict[str, object]) -> set[str]:
    """The atoms of a key's type."""
    return set(cast("list[str]", entry["type"]))


def changed(
    path: str, was: dict[str, object], now: dict[str, object] | None
) -> list[str]:
    """What `BEFORE`'s key at `path` lost or changed now: the key itself, whether it is
    required, its default, an atom of its type, or one more atom that `READ_NOW` does not name."""
    if now is None:
        return [f"{path}: removed"]
    found = [
        f"{path}: {part} was {was.get(part)}, is {now.get(part)}"
        for part in ("required", "default")
        if was.get(part) != now.get(part)
    ]
    found.extend(f"{path}: {atom} removed" for atom in sorted(atoms(was) - atoms(now)))
    listed = {atom for at_path, atom, _ in READ_NOW if at_path == path}
    found.extend(
        f"{path}: {atom} added, which BEFORE does not read"
        for atom in sorted(atoms(now) - atoms(was) - listed)
    )
    return found


def required_new(before: Shape, now: Shape) -> list[str]:
    """Each key now required in a struct that `BEFORE` had: its record has no such key."""
    found: list[str] = []
    for path, entry in now.items():
        if path in before or not entry.get("required"):
            continue
        parent = path.rpartition(".")[0]
        if not parent or any(one.startswith(f"{parent}.") for one in before):
            found.append(f"{path}: a new key with no default")
    return found


def row_c085_the_record_types_keep_each_key_tag_and_default_of_before(
    tmp_path: Path,
) -> None:
    before, now = snapshot(), shape(Record)
    broken = [
        line
        for path, was in before.items()
        for line in changed(path, was, now.get(path))
    ]
    broken.extend(required_new(before, now))
    assert broken == []


def row_c085_each_tag_read_now_is_new_since_before_and_read_now(tmp_path: Path) -> None:
    before, now = snapshot(), shape(Record)
    stale = [
        (path, atom, line)
        for path, atom, line in READ_NOW
        if atom in atoms(before.get(path, {"type": []}))
        or atom not in atoms(now.get(path, {"type": []}))
    ]
    assert stale == []


def covers(entry: str, path: str) -> bool:
    """Whether the key path `entry` is `path` or holds it: a key, an item or a member under it."""
    return path == entry or path.startswith(
        (f"{entry}.", f"{entry}[", f"{entry}<", f"{entry}{{")
    )


def outermost(paths: list[str]) -> list[str]:
    """Each of `paths` that no other of them holds."""
    return [
        path
        for path in paths
        if not any(one != path and covers(one, path) for one in paths)
    ]


def may_drop(held: Shape) -> tuple[str, ...]:
    """Each path of `MAY_DROP` with a reason that the shape `held` does not hold: only those
    cover a path, so a blank reason lets no write of the release before drop a key."""
    return tuple(
        path for path, reason in MAY_DROP if reason.strip() and path not in held
    )


def row_c5_each_key_new_since_before_is_in_the_table_or_may_drop(
    tmp_path: Path,
) -> None:
    before = snapshot()
    named = (*forms.NEEDS, *may_drop(before))
    open_paths = [
        path
        for path in shape(Record)
        if path not in before and not any(covers(one, path) for one in named)
    ]
    unsorted = [
        f"{path}: new since {BEFORE}; name it in src/lem/store/forms.py if the release "
        "before must not lose it, or in tests/unit/store/test_release_pair.py with the "
        "reason if it may"
        for path in outermost(open_paths)
    ]
    assert unsorted == []


# A moment as the records of `BEFORE` write it.
AT = "2026-11-26T10:00:00Z"
# `again.json` of `BEFORE`, a value at each of its key paths.
AGAIN_BEFORE: dict[str, object] = {
    "asks": [
        {"at": AT, "thread_id": "t-1", "message_id": "m-1", "key": "q-1"},
        {"at": AT},
    ],
    "intent": {
        "new": f"{SLUG}-2",
        "branch": f"feat/{SLUG}-2",
        "start": "a" * 40,
        "said": "the fetch did not run",
        "word": {
            "source": "reply",
            "quote": "Start again",
            "message": "Start again",
            "at": AT,
            "standing": True,
            "session": "c-1",
            "thread": "t-1",
            "reply": "r-1",
        },
        "at": AT,
    },
    "learned": True,
    "done": True,
}
# The board server's record of the Inbox of `BEFORE`, a value at each of its key paths.
WAIT_BEFORE: dict[str, object] = {
    "key": f"breaker:{SLUG}",
    "task": SLUG,
    "kind": "breaker",
    "since": AT,
    "asks": True,
    "session": "c-asked",
    "tip": "b" * 40,
    "review_digest": "d-1",
    "summary_digest": "d-2",
    "takes": "help",
    "stop_round": 2,
}
INBOX_BEFORE: dict[str, object] = {
    "door": {
        "running": True,
        "url": "http://127.0.0.1:19080",
        "tailnet_url": "https://mac.example.ts.net",
        "why": "w",
        "said": "s",
    },
    "entries": [
        {
            "wait": WAIT_BEFORE,
            "key": "k-1",
            "payload": {
                "body": "Help, park or drop?",
                "idempotency_key": "k-1",
                "project_path": "/shop",
                "thread": SLUG,
                "subject": "s",
                "attachments": ["a.png"],
                "reply_to": "m-0",
                "supersedes": ["m-0/q-1"],
            },
            "sent": {"message_id": "m-1", "thread_id": "t-1", "url": "/thread/1"},
            "woke": ["r-1"],
            "woke_to": "c-live",
            "kept": True,
            "held": WAIT_BEFORE,
        }
    ],
    "problem": "p",
    "looked": AT,
    "unreached": ["k-0"],
    "taken": [{"thread": "t-1", "message": "m-0"}],
}


def lost_of(before: object, written: object) -> dict[KeyPath, tuple[object, object]]:
    """Each leaf of `before` that `written` does not hold at its key path, with both values."""
    return {
        path: (value, at(written, path))
        for path, value in leaves(before)
        if at(written, path) != value
    }


def row_again_json_of_before_keeps_each_key_when_this_release_asks_again(
    tmp_path: Path,
) -> None:
    """`again.json` of `BEFORE` reads, and the write of one more ask keeps each key path with
    its value; the new ask holds each key of an ask of `BEFORE`, its `to` beside them."""
    from lem.app.tasks import again_file
    from lem.records.again import Asked
    from lem.store import places

    state = state_of(tmp_path)
    folder = state / "tasks" / SLUG
    folder.mkdir(parents=True)
    path = folder / "again.json"
    path.write_text(json.dumps(AGAIN_BEFORE), encoding="utf-8")
    where = places.Workspace(
        checkout=state.parent.parent, lem=state.parent, state=state
    )
    old = cast("list[dict[str, object]]", AGAIN_BEFORE["asks"])[0]
    new = {**old, "message_id": "m-2", "to": "c-live"}
    again_file.asked(where, SLUG, msgspec.convert(new, Asked))
    written = json.loads(path.read_bytes())
    assert lost_of(AGAIN_BEFORE, written) == {}
    assert written["asks"][2] == new


def row_inbox_record_of_before_keeps_each_key_beside_this_releases_wakes(
    tmp_path: Path,
) -> None:
    """The board server's record of the Inbox of `BEFORE` reads, and this release's write of it
    with the sessions an entry woke and a wake for his pick of Start again keeps each key path
    with its value, but the look's moment, and the new keys beside them."""
    from lem.addons.inbox import store
    from lem.addons.inbox.records import Record as InboxRecord

    state = state_of(tmp_path)
    path = state / store.RECORD
    path.write_text(json.dumps(INBOX_BEFORE), encoding="utf-8")
    saved = store.read(state)
    [entry] = cast("list[dict[str, object]]", INBOX_BEFORE["entries"])
    woke = [{"task": SLUG, "reply": "r-2", "session": "c-new"}]
    sessions = ["c-live", "c-new"]
    new = {
        **INBOX_BEFORE,
        "entries": [{**entry, "woke_sessions": sessions}],
        "again_woke": woke,
    }
    store.write(
        state, saved, msgspec.convert(new, InboxRecord), saved.entries[0].wait.since
    )
    written = json.loads(path.read_bytes())
    assert lost_of({**INBOX_BEFORE, "looked": written["looked"]}, written) == {}
    assert (written["entries"][0].get("woke_sessions"), written.get("again_woke")) == (
        sessions,
        woke,
    )


ROWS: tuple[Callable[[Path], None], ...] = (
    row_again_json_of_before_keeps_each_key_when_this_release_asks_again,
    row_inbox_record_of_before_keeps_each_key_beside_this_releases_wakes,
    row_c084_a_rich_record_of_before_reads_and_a_write_keeps_each_key_path,
    row_x024_a_record_of_before_with_the_keys_of_the_features_that_leave_now_still_decodes,
    row_c085_the_record_types_keep_each_key_tag_and_default_of_before,
    row_c085_each_tag_read_now_is_new_since_before_and_read_now,
    row_c5_each_key_new_since_before_is_in_the_table_or_may_drop,
)


@pytest.mark.parametrize(
    "row", ROWS, ids=[one.__name__.removeprefix("row_") for one in ROWS]
)
def test_release_pair(row: Callable[[Path], None], tmp_path: Path) -> None:
    row(tmp_path)
