"""The personas' read names the criteria it flagged and those the families answered differently,
by their numbers (`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, task 3, and
the plan's decision on the read's two keys), so that the criteria's ask can ask a card for each:
`lem criteria read SLUG done --flagged-on N --split-on N`, checked against the counts, and kept
in two keys beside those of the release before."""

import json
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.cli import lazy
from lem.records.approvals import PersonaRead
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

DIGEST = "0" * 12
DONE = (
    "criteria",
    "read",
    world.SLUG,
    "done",
    "--by",
    "lem",
    "--asked",
    "3",
    "--answered",
    "3",
    "--family",
    "opus",
    "--criteria",
    "5",
    "--digest",
    DIGEST,
)
# A read as Lem 0.4.23 (`BEFORE`) wrote it: the counts, and no numbers.
OLD_READ = (
    b'{"by":"lem","started":"2026-12-05T08:00:00Z","ended":"2026-12-05T08:03:00Z","asked":3,'
    b'"answered":3,"families":["opus","sol"],"criteria":5,"flagged":1,"split":true,'
    b'"digest":"' + DIGEST.encode() + b'","changes":1}'
)


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found, hold=world.WAITS)
    return found


def lem(
    checkout: Path, capsys: pytest.CaptureFixture[str], *words: str
) -> tuple[int, dict[str, object]]:
    code = lazy.main(["--repo", str(checkout), *DONE, *words])
    out = capsys.readouterr().out
    return code, json.loads(out) if out.strip() else {}


def test_the_read_keeps_the_numbers_of_the_criteria_flagged_and_split(
    checkout: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    words = ("--family", "sol", "--flagged", "1", "--flagged-on", "3", "--split")
    code, _ = lem(checkout, capsys, *words, "--split-on", "3", "--split-on", "5")
    assert code == 0
    (read,) = world.read(checkout).task.criteria.reads
    assert (read.flagged, read.flagged_on, read.split, read.split_on) == (
        1,
        (3,),
        True,
        (3, 5),
    )


@pytest.mark.parametrize(
    ("words", "why"),
    [
        (
            ("--flagged", "2", "--flagged-on", "3"),
            "--flagged counts the criteria --flagged-on names",
        ),
        (
            ("--flagged", "1", "--flagged-on", "6"),
            "--flagged-on and --split-on name criteria read, 1 to --criteria",
        ),
        (
            ("--flagged", "2", "--flagged-on", "3", "--flagged-on", "3"),
            "--flagged-on and --split-on name each criterion once",
        ),
        (("--flagged", "0", "--split-on", "3"), "--split-on goes with --split"),
        (
            ("--family", "sol", "--flagged", "2", "--split", "--split-on", "3"),
            "--flagged counts the criteria --flagged-on names",
        ),
        (
            ("--family", "sol", "--flagged", "0", "--split"),
            "--split names each criterion the families answered differently with --split-on",
        ),
    ],
)
def test_numbers_that_do_not_add_up_are_refused_and_nothing_is_written(
    checkout: Path, capsys: pytest.CaptureFixture[str], words: tuple[str, ...], why: str
) -> None:
    code, said = lem(checkout, capsys, *words)
    assert code == 1
    assert said["refusal"] == {
        "code": "criteria-read",
        "why": why,
        "fix": (
            "lem criteria read SLUG done --by lem|lead --asked N --answered N [--family F]... "
            '[--silent "PERSONA, FAMILY: WHY"]... --criteria N --flagged N [--flagged-on N]... '
            "[--split] [--split-on N]... --digest D"
        ),
    }
    assert world.read(checkout).task.criteria.reads == ()


def test_a_read_of_the_old_form_reads_and_each_old_key_stays_in_the_one_the_new_code_writes() -> (
    None
):
    old = msgspec.json.decode(OLD_READ, type=PersonaRead)
    assert (old.flagged_on, old.split_on) == ((), ())
    new = msgspec.structs.replace(old, flagged_on=(3,), split_on=(3,))
    written = msgspec.json.decode(msgspec.json.encode(new))
    assert (written.pop("flagged_on"), written.pop("split_on")) == ([3], [3])
    assert written == msgspec.json.decode(OLD_READ)
