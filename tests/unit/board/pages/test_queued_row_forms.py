"""The queued count crosses machines in the row record of each workspace
(`docs/plans/2026-12-10-unreachable-board-card-queue-count.md`, task 1; criterion 8), so the
change takes two releases (AGENTS.md): a row of an older Lem, with no `queued` key, reads and
says no queued part; and a row this Lem writes, through `GET /api/workspaces` or the
`Lem-Spaces` header, reads with the row of the older Lem and keeps each of its keys."""

import json

import msgspec

from lem.addons.peers import rows
from lem.board.pages import spaces
from lem.records.workspace import Row

MINI = "silvers-mac-mini"
# A row of lem-scratch as Lem 0.4.27 on the Mac mini sends it: no queued count.
OLD_JSON = (
    b'[{"name":"lem-scratch","path":"/Users/silver/lem-scratch","host":"silvers-mac-mini",'
    b'"url":"/silvers-mac-mini/lem-scratch/","waits":0,"building":1,"checks":0,"running":1}]'
)


class OldRow(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """The row record of Lem 0.4.27, which reads past a key it does not know."""

    name: str
    path: str = ""
    host: str = ""
    url: str = ""
    waits: int | None = None
    building: int | None = None
    checks: int | None = None
    running: int | None = None
    problem: str | None = None
    reachable: bool | None = None
    answered: int | None = None
    said: str = ""


THIS = Row(
    name="lem",
    path="/Users/silver/Projects/lem",
    host="studio",
    url="/studio/lem/",
    waits=16,
    building=7,
    queued=2,
    checks=0,
    running=7,
    answered=1_765_400_000_000,
)


def test_criterion_8_an_older_lems_row_says_no_queued_part_where_this_lems_says_0() -> (
    None
):
    (old,) = msgspec.json.decode(OLD_JSON, type=tuple[Row, ...])
    assert old.queued is None
    assert spaces.says(old) == "0 wait for you · 1 building · 0 in checks and review"
    written = msgspec.structs.replace(old, queued=0)
    assert spaces.says(written) == (
        "0 wait for you · 1 building · 0 queued · 0 in checks and review"
    )


def test_criterion_8_an_older_lem_reads_this_lems_rows_with_each_old_key() -> None:
    sent = msgspec.json.encode((THIS,))
    (read,) = msgspec.json.decode(sent, type=tuple[OldRow, ...])
    old_keys = msgspec.to_builtins(read)
    new_keys = msgspec.to_builtins(THIS)
    assert new_keys["queued"] == 2
    assert old_keys == {
        key: value for key, value in new_keys.items() if key != "queued"
    }


def test_criterion_8_the_spaces_header_carries_the_queued_count_beside_the_old_keys() -> (
    None
):
    header = rows.header((THIS,))
    assert header is not None
    assert json.loads(header)[0]["queued"] == 2
    (read,) = msgspec.json.decode(header, type=tuple[OldRow, ...])
    assert (read.waits, read.building, read.checks, read.running) == (16, 7, 0, 7)
    (back,) = rows.from_header(header)
    assert back.queued == 2


def test_a_machine_that_does_not_answer_keeps_no_queued_count() -> None:
    grayed = rows.gray(THIS, answered=THIS.answered, said="no answer in time")
    assert grayed.queued is None
    assert grayed.building is None
