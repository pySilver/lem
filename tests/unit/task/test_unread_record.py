"""A record that this Lem cannot read, and its repair by the task's own session
(`docs/plans/2026-12-08-a-release-stops-no-task.md`, criteria 3, 4 and 5): a command refuses
with what it could not read and changes nothing, `lem task repair` writes the changes the session
names and keeps the old body, and a repair that lost a part of the record holds the task until
the owner's go on."""

from typing import TYPE_CHECKING, Any, cast

import msgspec
import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import MOMENT, record
from lem.app.tasks import repair
from lem.kernel import release
from lem.kernel.errors import Refusal
from lem.model.owner import waiting
from lem.model.owner.looks import Look
from lem.model.task import repairs
from lem.records.base import Slug
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.decisions import Taken
from lem.records.holds import Blocked
from lem.records.landing.record import Landing
from lem.records.record import Record
from lem.store import places, tasks
from unit.task.spaces import read, refusal, result, rows, workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "export-notes"
BEGAN = "0.4.25"
SHORT = "57b1fc8"
FULL = "57b1fc8" + "0" * 33
WHY = "the landing's pushed head was an abbreviated commit; it is now the full id"
LOST = (
    "the approval of the criteria, the decisions and the journal are gone; the criteria's "
    "text is rebuilt from the plan"
)
type Json = dict[str, Any]


def path_of(where: places.Workspace) -> Path:
    """The record's file of export-notes."""
    return places.task_folder(where.state, SLUG) / tasks.RECORD


def stored(where: places.Workspace, *, revision: int = 7, **task: object) -> Json:
    """Export-notes, begun on Lem 0.4.25, building, at `revision`, with `task` over it and a
    landing whose pushed head is a full commit, as its file holds it: plain JSON."""
    made = replace(
        record(SLUG, status="building", owner_review=MOMENT, **task),
        release=BEGAN,
        landing=Landing(pushed=FULL),
    )
    tasks.create(where.state, made)
    body = cast("Json", msgspec.json.decode(path_of(where).read_bytes()))
    body["revision"] = revision
    return body


def written(where: places.Workspace, body: Json) -> bytes:
    """Write `body` as the record's file, as Lem writes it; its bytes."""
    data = msgspec.json.format(msgspec.json.encode(body), indent=2) + b"\n"
    path_of(where).write_bytes(data)
    return data


def unread(where: places.Workspace) -> bytes:
    """Export-notes at revision 7, whose landing holds an abbreviated commit."""
    body = stored(where)
    body["landing"]["pushed"] = SHORT
    return written(where, body)


def repair_file(
    where: places.Workspace, name: str = "repair.json", **fields: object
) -> str:
    """A repair's file that sets the pushed head to its full id, with `fields` over it."""
    asked: Json = {
        "task": SLUG,
        "release": BEGAN,
        "revision": 7,
        "changes": [{"at": "/landing/pushed", "to": FULL}],
        **fields,
    }
    path = where.checkout / name
    path.write_bytes(msgspec.json.encode(asked))
    return str(path)


def test_a_record_with_a_value_this_lem_does_not_know_refuses_and_changes_nothing(
    tmp_path: Path,
) -> None:
    """Criterion 3: the record holds `"mode": "together"`."""
    where = workspace(tmp_path / "shop")
    body = stored(where)
    body["task"]["mode"] = "together"
    before = written(where, body)
    ran = lem("task", "show", SLUG, cwd=where.checkout)
    refused = refusal(ran)
    assert refused["code"] == "record-unread"
    why = refused["why"]
    assert str(path_of(where)) in why
    assert f"began on Lem {BEGAN}" in why
    assert "Invalid enum value 'together' - at `$.task.mode`" in why
    assert f"lem task repair {SLUG} --file FILE --why WHY" in refused["fix"]
    assert path_of(where).read_bytes() == before


def test_a_scan_leaves_an_unread_record_out_and_names_the_repair(
    tmp_path: Path,
) -> None:
    """A scan still catches the fault (`Unread` is one), and the store's refusal of a step
    that needs every record names the repair."""
    where = workspace(tmp_path / "shop")
    unread(where)
    with pytest.raises(Refusal) as refused:
        tasks.every(where.state)
    assert refused.value.code == "unread-task-record"
    assert f"lem task repair {SLUG}" in refused.value.fix


def test_the_repair_writes_the_next_revision_and_keeps_the_old_body(
    tmp_path: Path,
) -> None:
    """Criterion 4: the session reads the full id with git and names it as the one change."""
    where = workspace(tmp_path / "shop")
    old = unread(where)
    asked = repair_file(where)
    ran = lem("task", "repair", SLUG, "--file", asked, "--why", WHY, cwd=where.checkout)
    done = result(ran)
    assert (done["revision"], done["blocked"]) == (8, None)
    kept = path_of(where).with_name("task.json.unread-7")
    assert done["kept"] == str(kept)
    assert kept.read_bytes() == old
    after = read(where, SLUG)
    assert (after.revision, after.release) == (8, BEGAN)
    assert after.landing is not None
    assert after.landing.pushed == FULL
    assert (after.task.owner_review, after.task.hold) == (MOMENT, None)
    listed = rows(lem("decisions", "list", SLUG, cwd=where.checkout))
    decision = listed[-1]["decision"]
    assert decision["by"] == "lem"
    assert decision["why"] == WHY
    assert decision["what"] == (
        f"the record of {SLUG} was brought to the form of Lem {release.running()}"
    )
    assert decision["chose"] == f'/landing/pushed: "{SHORT}" becomes "{FULL}"'


def test_a_value_no_change_names_stays_as_the_old_body_held_it(tmp_path: Path) -> None:
    """The owner's word `alone` is in the old body, and no change names it."""
    where = workspace(tmp_path / "shop")
    body = stored(where, mode="alone")
    body["landing"]["pushed"] = SHORT
    body["task"]["ask"] = "export the notes as CSV"
    written(where, body)
    given = repair.Given(path=repair_file(where), why=WHY)
    repair.repaired(where.checkout, SLUG, given)
    after = read(where, SLUG).task
    assert (after.mode, after.ask) == ("alone", "export the notes as CSV")


def refused_code(where: places.Workspace, given: repair.Given) -> str:
    """The code of the repair's refusal."""
    with pytest.raises(Refusal) as refused:
        repair.repaired(where.checkout, SLUG, given)
    return refused.value.code


@pytest.mark.parametrize(
    ("fields", "code"),
    [
        ({"task": "gift-note"}, "repair-other"),
        ({"release": "0.4.24"}, "repair-other"),
        ({"revision": 6}, "repair-other"),
        ({"changes": [{"at": "/landing/pushed", "to": "57b1fc"}]}, "repair-unread"),
        (
            {
                "changes": [
                    {"at": "/landing/pushed", "to": FULL},
                    {"at": "/task/slug", "to": "gift-note"},
                ]
            },
            "repair-other",
        ),
        ({"changes": [{"at": "/landing/gone/x", "to": 1}]}, "repair-file"),
        ({"changes": []}, "repair-file"),
        ({"changes": [], "record": {"schema": 1}}, "repair-whole"),
        ({"surprise": 1}, "repair-file"),
    ],
)
def test_a_file_that_does_not_apply_is_refused_and_writes_nothing(
    tmp_path: Path, fields: Json, code: str
) -> None:
    """Criterion 4, case 5: another task, release or revision, a result that does not read,
    a place the old body does not hold, and a whole record with no block."""
    where = workspace(tmp_path / "shop")
    old = unread(where)
    given = repair.Given(path=repair_file(where, **fields), why=WHY)
    assert refused_code(where, given) == code
    assert path_of(where).read_bytes() == old
    assert not path_of(where).with_name("task.json.unread-7").exists()


def test_a_file_that_does_not_read_and_a_record_that_reads_are_refused(
    tmp_path: Path,
) -> None:
    """Criterion 4, case 5: each refusal writes nothing."""
    where = workspace(tmp_path / "shop")
    old = unread(where)
    broken = where.checkout / "broken.json"
    broken.write_bytes(b'{"task": "export-notes", ')
    assert refused_code(where, repair.Given(path=str(broken), why=WHY)) == "repair-file"
    assert path_of(where).read_bytes() == old
    reads = workspace(tmp_path / "other")
    readable = written(reads, stored(reads))
    given = repair.Given(path=repair_file(reads), why=WHY)
    assert refused_code(reads, given) == "record-reads"
    assert path_of(reads).read_bytes() == readable


@pytest.mark.parametrize(
    ("schema", "began", "code"),
    [(2, BEGAN, "record-form"), (1, "9.0.0", "newer-release")],
)
def test_an_old_body_of_a_newer_form_or_release_is_refused(
    tmp_path: Path, schema: int, began: str, code: str
) -> None:
    """This Lem would write short a record of a newer form or release: the owner updates."""
    where = workspace(tmp_path / "shop")
    body = stored(where)
    body["landing"]["pushed"] = SHORT
    body["schema"], body["release"] = schema, began
    old = written(where, body)
    given = repair.Given(path=repair_file(where, release=began), why=WHY)
    assert refused_code(where, given) == code
    assert path_of(where).read_bytes() == old


def test_an_old_body_that_does_not_show_its_identity_is_lost(tmp_path: Path) -> None:
    """Its start does not show the form, the release and the revision: the owner's case."""
    where = workspace(tmp_path / "shop")
    stored(where)
    path_of(where).write_bytes(b'{"task": {"slug": "export-notes", "ask": "exp')
    given = repair.Given(path=repair_file(where), why=WHY, blocked=LOST)
    assert refused_code(where, given) == "record-lost"


def cut(where: places.Workspace) -> tuple[bytes, Record]:
    """Export-notes at revision 7, whose file ends in the middle of its criteria; and the
    record the session rebuilds from what it could read and the plan's criteria."""
    criteria = Criteria(
        size="small",
        criteria=(Criterion(number=1, text="the notes export as CSV"),),
    )
    whole = written(where, stored(where, criteria=criteria))
    ended = whole[: whole.index(b'"criteria"') + 20]
    path_of(where).write_bytes(ended)
    rebuilt = msgspec.json.decode(whole, type=Record)
    task = replace(rebuilt.task, decisions=())
    return ended, replace(rebuilt, task=task, journal=())


def whole_file(where: places.Workspace, rebuilt: Record) -> str:
    """The repair's file with the whole rebuilt record."""
    raw = cast("Json", msgspec.json.decode(msgspec.json.encode(rebuilt)))
    path = where.checkout / "repair.json"
    asked = {"task": SLUG, "release": BEGAN, "revision": 7, "record": raw}
    path.write_bytes(msgspec.json.encode(asked))
    return str(path)


def test_a_record_cut_in_its_criteria_is_rebuilt_and_waits_for_the_owner(
    tmp_path: Path,
) -> None:
    """Criterion 5: the session writes what it could read with `--blocked`; the task is held
    blocked with that line, and it waits for him with the fix."""
    where = workspace(tmp_path / "shop")
    ended, rebuilt = cut(where)
    asked = whole_file(where, rebuilt)
    why = "the file ends in the middle of the criteria"
    ran = lem(
        "task",
        "repair",
        SLUG,
        "--file",
        asked,
        "--why",
        why,
        "--blocked",
        LOST,
        cwd=where.checkout,
    )
    assert result(ran)["blocked"] == LOST
    assert path_of(where).with_name("task.json.unread-7").read_bytes() == ended
    after = read(where, SLUG)
    hold = after.task.hold
    assert isinstance(hold, Blocked)
    assert hold == Blocked(why=LOST, fix=repairs.FIX, since=hold.since, repaired=True)
    decision = after.task.decisions[-1]
    assert isinstance(decision, Taken)
    assert (decision.by, decision.why) == ("lem", why)
    found = waiting.rows((Look(record=after),), now=MOMENT)
    assert [(row.kind, row.key) for row in found] == [("blocked", f"blocked:{SLUG}")]


def test_a_whole_record_needs_a_block_and_a_body_that_does_not_parse(
    tmp_path: Path,
) -> None:
    """A whole record over a body whose JSON parses would drop the owner's choices."""
    where = workspace(tmp_path / "shop")
    _, rebuilt = cut(where)
    asked = whole_file(where, rebuilt)
    assert refused_code(where, repair.Given(path=asked, why=WHY)) == "repair-whole"
    other = workspace(tmp_path / "other")
    unread(other)
    over = whole_file(other, rebuilt)
    assert refused_code(other, repair.Given(path=over, why=WHY, blocked=LOST)) == (
        "repair-whole"
    )


def test_the_repairs_block_refuses_every_move_but_a_drop_until_his_go_on(
    tmp_path: Path,
) -> None:
    """Only his go on lifts the block (`--confirmed`); a park passes, and `--confirmed`
    refuses a task with no such block."""
    where = workspace(tmp_path / "shop")
    _, rebuilt = cut(where)
    given = repair.Given(path=whole_file(where, rebuilt), why=WHY, blocked=LOST)
    repair.repaired(where.checkout, SLUG, given)
    moved = lem("task", "move", SLUG, "ready", "--line", "go", cwd=where.checkout)
    assert refusal(moved)["code"] == "repair-blocked"
    ran = lem("task", "repair", SLUG, "--confirmed", cwd=where.checkout)
    assert result(ran)["task"] == SLUG
    after = read(where, SLUG)
    assert after.task.hold is None
    again = lem("task", "repair", SLUG, "--confirmed", cwd=where.checkout)
    assert refusal(again)["code"] == "no-repair-block"
    moved = lem("task", "move", SLUG, "ready", "--line", "go", cwd=where.checkout)
    assert result(moved)["status"] == "ready"


def test_a_repairs_block_may_be_dropped(tmp_path: Path) -> None:
    """A drop passes the block of a repair; no command of this release parks a task."""
    where = workspace(tmp_path / "shop")
    _, rebuilt = cut(where)
    given = repair.Given(path=whole_file(where, rebuilt), why=WHY, blocked=LOST)
    repair.repaired(where.checkout, SLUG, given)
    line = ("--line", "after the sale")
    dropped = lem("task", "move", SLUG, "dropped", *line, cwd=where.checkout)
    assert result(dropped)["status"] == "dropped"


class BlockedBefore(msgspec.Struct, tag="blocked", tag_field="kind", kw_only=True):
    """`Blocked` as the release before reads it: no mark of a repair."""

    why: str
    fix: str
    after: Slug | None = None
    seat: str | None = None


def test_the_release_before_reads_a_repairs_block_as_one_with_no_seat() -> None:
    """The mark is one new key beside the old ones: the release before reads past it, and
    this release reads a block of the old form with no mark."""
    marked = Blocked(why=LOST, fix=repairs.FIX, since=MOMENT, repaired=True)
    before = msgspec.json.decode(msgspec.json.encode(marked), type=BlockedBefore)
    assert (before.why, before.fix, before.seat) == (LOST, repairs.FIX, None)
    old = (
        b'{"kind": "blocked", "why": "a", "fix": "b", "since": "2026-11-25T10:00:00Z"}'
    )
    assert msgspec.json.decode(old, type=Blocked).repaired is False
