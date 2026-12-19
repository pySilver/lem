"""The store's write of a task record (`store/tasks.py`, `kernel/files.py`, `store/task_file.py`),
one row of the table for each rule of the merged list: a stale revision is refused and the file
keeps its bytes, and the read, the check of the revision, the change and the write sit under one
hold of the task lock (C077); a second create of one slug is refused (C078); a failed replace keeps
the old bytes, and a folder with only a lock and a temporary file is no task (C079); an artifact
keeps its first bytes (C080); a corrupt record is refused as `record-unread` for its task and stops
a read of every task (C081); a record that would not read back is never written (C082); a record of
a newer release or of a form this release does not write, 0 or one above `forms.NEWEST`, is
refused for writes (C083); a write gives a record the form that a key with a value needs, keeps a
form it may write, and never lowers it, so that a release before refuses the record.

Each row runs on a state folder in the case's own temporary folder, with no thread and no wait:
`flock` refuses a second open of the lock file in the same thread, which is how the spies of C077
see the lock held.
"""

import json
import re
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, noted, record
from lem.kernel import files, locks
from lem.kernel.errors import Fault, Refusal
from lem.records.landing.record import Landing
from lem.records.questions import Answer, OtherNotes, Question
from lem.store import forms, tasks

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.record import Record

SLUG = "export-notes"
OTHER = "gift-note"


def folder_of(state: Path, slug: str = SLUG) -> Path:
    """The folder of task `slug` in `state`."""
    return state / "tasks" / slug


def record_path(state: Path, slug: str = SLUG) -> Path:
    """The record file of task `slug` in `state`."""
    return folder_of(state, slug) / "task.json"


def lock_free(lock: Path) -> bool:
    """Whether a try of the task lock gets it now, as a hook's look would."""
    with locks.tried(lock) as stream:
        return stream is not None


def row_c077_two_writers_read_revision_one_and_the_second_is_refused_as_stale(
    state: Path,
) -> None:
    tasks.create(state, record(SLUG, status="building"))
    first_read = tasks.read(state, SLUG)
    second_read = tasks.read(state, SLUG)
    written = tasks.update(state, SLUG, noted("the first writer"), first_read.revision)
    kept = record_path(state).read_bytes()

    with pytest.raises(Refusal) as refused:
        tasks.update(state, SLUG, noted("the second writer"), second_read.revision)

    assert refused.value.code == "stale"
    assert record_path(state).read_bytes() == kept
    assert tasks.read(state, SLUG) == written


def row_c077_the_read_the_change_and_the_write_hold_the_task_lock(
    state: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tasks.create(state, record(SLUG, status="building"))
    lock = folder_of(state) / "task.lock"
    second_read = tasks.read(state, SLUG)
    seen: list[tuple[str, bool]] = []
    read, write_whole, change = tasks.read, files.write_whole, noted("the first writer")

    def spied_read(at: Path, slug: str) -> Record:
        seen.append(("read", lock_free(lock)))
        return read(at, slug)

    def spied_change(before: Record) -> Record:
        seen.append(("change", lock_free(lock)))
        return change(before)

    def spied_write(path: Path, body: bytes) -> None:
        seen.append((f"write {path.name}", lock_free(lock)))
        write_whole(path, body)

    assert lock_free(lock)
    with monkeypatch.context() as spies:
        spies.setattr(tasks, "read", spied_read)
        spies.setattr(files, "write_whole", spied_write)
        written = tasks.update(state, SLUG, spied_change, second_read.revision)

    assert seen == [("read", False), ("change", False), ("write task.json", False)]
    assert lock_free(lock)
    with pytest.raises(Refusal) as refused:
        tasks.update(state, SLUG, noted("the second writer"), second_read.revision)
    assert refused.value.code == "stale"
    assert tasks.read(state, SLUG) == written


def row_c078_a_second_create_of_one_slug_is_refused_and_the_first_stays_whole(
    state: Path,
) -> None:
    first = tasks.create(state, record(SLUG, ask="export the notes as markdown"))
    kept = record_path(state).read_bytes()

    with pytest.raises(Refusal) as refused:
        tasks.create(state, record(SLUG, ask="drop the notes"))

    assert refused.value.code == "task-exists"
    assert record_path(state).read_bytes() == kept
    assert tasks.read(state, SLUG) == first


def row_c079_a_failed_replace_keeps_the_old_bytes_and_leaves_no_temporary_file(
    state: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = tasks.create(state, record(SLUG, status="building"))
    kept = record_path(state).read_bytes()

    def cut_off(self: Path, target: Path) -> Path:
        raise OSError(f"the power went before {self.name} became {target.name}")

    with monkeypatch.context() as power:
        power.setattr(Path, "replace", cut_off)
        with pytest.raises(OSError, match="the power went"):
            tasks.update(state, SLUG, noted("lost"), before.revision)

    assert record_path(state).read_bytes() == kept
    assert tasks.read(state, SLUG) == before
    names = sorted(path.name for path in folder_of(state).iterdir())
    assert names == ["task.json", "task.lock"]


def row_c079_a_folder_with_only_a_lock_and_a_temporary_file_is_no_task(
    state: Path,
) -> None:
    tasks.create(state, record(OTHER))
    cut = folder_of(state)
    cut.mkdir(parents=True)
    (cut / "task.lock").write_text("")
    (cut / ".task.json.k1ll3d").write_text('{"half": ')

    assert [found.task.slug for found in tasks.every(state)] == [OTHER]
    with pytest.raises(Refusal) as refused:
        tasks.read(state, SLUG)
    assert refused.value.code == "no-task"

    (cut / "task.md").write_text("export the notes\n")
    with pytest.raises(Refusal) as damaged:
        tasks.every(state)
    assert damaged.value.code == "unread-task-record"


def row_c080_an_artifact_keeps_its_first_bytes_and_the_same_bytes_again_pass(
    state: Path,
) -> None:
    path = state / "artifacts" / "review-1.md"
    first = files.publish(path, b"the first review\n")

    with pytest.raises(Fault, match=re.escape(str(path))):
        files.publish(path, b"another review\n")

    assert path.read_bytes() == b"the first review\n"
    assert files.publish(path, b"the first review\n") == first
    assert first == files.digest(b"the first review\n")
    assert sorted(one.name for one in path.parent.iterdir()) == ["review-1.md"]


def row_c081_a_corrupt_record_is_refused_as_unread_and_every_refuses(
    state: Path,
) -> None:
    tasks.create(state, record(OTHER))
    tasks.create(state, record(SLUG))
    whole = record_path(state).read_bytes()
    record_path(state).write_bytes(whole[: len(whole) // 2])

    with pytest.raises(Refusal) as unread:
        tasks.read(state, SLUG)
    assert unread.value.code == "record-unread"
    assert str(record_path(state)) in unread.value.why
    assert tasks.read(state, OTHER).task.slug == OTHER
    with pytest.raises(Refusal) as refused:
        tasks.every(state)
    assert refused.value.code == "unread-task-record"
    assert str(record_path(state)) in refused.value.why


def row_c082_a_short_commit_id_is_a_fault_and_the_record_keeps_its_bytes(
    state: Path,
) -> None:
    before = tasks.create(state, record(SLUG, status="open"))
    kept = record_path(state).read_bytes()

    def abbreviated(found: Record) -> Record:
        return replace(found, landing=Landing(pushed="abc1234"))

    with pytest.raises(Fault, match=r"\$\.landing\.pushed"):
        tasks.update(state, SLUG, abbreviated, before.revision)

    assert record_path(state).read_bytes() == kept


def row_c082_a_naive_time_is_a_fault_and_no_record_is_written(state: Path) -> None:
    made = record(SLUG)
    naive = replace(made, task=replace(made.task, opened=MOMENT.replace(tzinfo=None)))

    with pytest.raises(Fault, match=r"\$\.task\.opened"):
        tasks.create(state, naive)

    assert not record_path(state).exists()
    assert tasks.every(state) == ()


def of_form(state: Path, schema: int) -> str:
    """Export-notes, building, at revision 1, whose file names the form `schema`; its text."""
    tasks.create(state, record(SLUG, status="building"))
    body = record_path(state).read_text()
    body = body.replace('"schema": 1,', f'"schema": {schema},', 1)
    record_path(state).write_text(body)
    return body


def form_of(state: Path, slug: str = SLUG) -> int:
    """The form the record file of `slug` names."""
    return json.loads(record_path(state, slug).read_bytes())["schema"]


def refused_form(state: Path, schema: int) -> None:
    """A record of the form `schema` is refused by `update` and `applied`, and keeps its text."""
    body = of_form(state, schema)

    with pytest.raises(Refusal) as by_update:
        tasks.update(state, SLUG, noted("lost"), 1)
    with pytest.raises(Refusal) as by_applied:
        tasks.applied(state, SLUG, noted("lost"))

    assert (by_update.value.code, by_applied.value.code) == (
        "record-form",
        "record-form",
    )
    assert record_path(state).read_text() == body


def row_c083_a_record_of_form_0_is_refused_for_writes_and_keeps_its_bytes(
    state: Path,
) -> None:
    refused_form(state, 0)


def row_c083_a_record_of_a_form_above_the_newest_is_refused_for_writes_and_keeps_its_bytes(
    state: Path,
) -> None:
    refused_form(state, forms.NEWEST + 1)


def row_c083_no_key_of_the_table_needs_a_form_above_the_newest(state: Path) -> None:
    above = {path: form for path, form in forms.NEEDS.items() if form > forms.NEWEST}
    assert above == {}


def row_c4_update_applied_and_update_held_write_a_record_of_form_2_and_keep_it(
    state: Path,
) -> None:
    of_form(state, 2)
    folder = folder_of(state)

    tasks.update(state, SLUG, noted("by update"), 1)
    tasks.applied(state, SLUG, noted("by applied"))
    with locks.held(folder / tasks.LOCK):
        tasks.update_held(folder, tasks.read(state, SLUG), noted("by update_held"))

    written = tasks.read(state, SLUG)
    lines = [getattr(entry, "line", None) for entry in written.journal]
    assert lines[-3:] == ["by update", "by applied", "by update_held"]
    assert (written.revision, form_of(state)) == (4, 2)


def row_c4_create_writes_the_form_that_a_key_with_a_value_needs(state: Path) -> None:
    made = record(SLUG, status="building")
    tasks.create(state, replace(made, landing=Landing(review_limited=MOMENT)))
    tasks.create(state, record(OTHER, status="building"))

    assert (form_of(state), form_of(state, OTHER)) == (2, 1)


def answered(notes: OtherNotes | None) -> Callable[[Record], Record]:
    """A change that gives the record's one question an answer No with `notes`."""

    def change(before: Record) -> Record:
        answer = Answer(
            option="No", label="No", source="session", at=MOMENT, other_notes=notes
        )
        question = replace(before.task.questions[0], answer=answer)
        return replace(before, task=replace(before.task, questions=(question,)))

    return change


def row_c4_an_empty_other_notes_raises_the_form_and_no_write_lowers_it(
    state: Path,
) -> None:
    asked = Question(
        id="q-1",
        topic="plan",
        question="Is the plan right?",
        options=("Yes", "No"),
        asked=MOMENT,
    )
    tasks.create(state, record(SLUG, status="building", questions=(asked,)))
    assert form_of(state) == 1

    tasks.update(state, SLUG, answered(OtherNotes()), 1)
    raised = form_of(state)
    tasks.update(state, SLUG, answered(None), 2)

    assert (raised, form_of(state)) == (2, 2)


def row_c083_a_record_of_a_newer_release_is_refused_for_writes_and_keeps_its_bytes(
    state: Path,
) -> None:
    made = record(SLUG, status="building")
    tasks.create(state, replace(made, release="99.0.0"))
    kept = record_path(state).read_bytes()

    with pytest.raises(Refusal) as refused:
        tasks.update(state, SLUG, noted("lost"), 1)

    assert refused.value.code == "newer-release"
    assert record_path(state).read_bytes() == kept


def plain(row: Callable[[Path], None]) -> Callable[[Path, pytest.MonkeyPatch], None]:
    """A row that needs no monkeypatch, with the table's arguments."""

    def run(state: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        row(state)

    run.__name__ = row.__name__
    return run


ROWS: tuple[Callable[[Path, pytest.MonkeyPatch], None], ...] = (
    plain(row_c077_two_writers_read_revision_one_and_the_second_is_refused_as_stale),
    row_c077_the_read_the_change_and_the_write_hold_the_task_lock,
    plain(row_c078_a_second_create_of_one_slug_is_refused_and_the_first_stays_whole),
    row_c079_a_failed_replace_keeps_the_old_bytes_and_leaves_no_temporary_file,
    plain(row_c079_a_folder_with_only_a_lock_and_a_temporary_file_is_no_task),
    plain(row_c080_an_artifact_keeps_its_first_bytes_and_the_same_bytes_again_pass),
    plain(row_c081_a_corrupt_record_is_refused_as_unread_and_every_refuses),
    plain(row_c082_a_short_commit_id_is_a_fault_and_the_record_keeps_its_bytes),
    plain(row_c082_a_naive_time_is_a_fault_and_no_record_is_written),
    plain(row_c083_a_record_of_form_0_is_refused_for_writes_and_keeps_its_bytes),
    plain(
        row_c083_a_record_of_a_form_above_the_newest_is_refused_for_writes_and_keeps_its_bytes
    ),
    plain(row_c083_no_key_of_the_table_needs_a_form_above_the_newest),
    plain(row_c4_update_applied_and_update_held_write_a_record_of_form_2_and_keep_it),
    plain(row_c4_create_writes_the_form_that_a_key_with_a_value_needs),
    plain(row_c4_an_empty_other_notes_raises_the_form_and_no_write_lowers_it),
    plain(
        row_c083_a_record_of_a_newer_release_is_refused_for_writes_and_keeps_its_bytes
    ),
)


@pytest.mark.parametrize(
    "row", ROWS, ids=[one.__name__.removeprefix("row_") for one in ROWS]
)
def test_store(
    row: Callable[[Path, pytest.MonkeyPatch], None],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    row(tmp_path / "state", monkeypatch)
