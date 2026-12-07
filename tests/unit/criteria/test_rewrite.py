"""A persona's rewrite of a criterion, taken while the criteria wait for the owner's first yes after
the personas' read (criterion 5 of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`,
task 4, and decision 22 of its task): `lem criteria rewrite` writes the record first, then
`criteria.md` with the sentence replaced and the case kept; a run again ends a rewrite that
stopped between the two; and the refusals: a `--was` that is not the sentence now, any call after
an approval, criteria that wait for nothing or that the read did not read. The record keeps the
rewrites in a key beside those of the release before."""

import json
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.app.criteria import approve, change, rewrite, typed
from lem.app.decisions import criterion
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.model.criteria import digest
from lem.model.criteria.read import sheet_of
from lem.model.criteria.rewrite import Asked
from lem.model.decisions.criterion import Asked as CriterionAsked
from lem.records.approvals import PersonaRead, Rewrite
from lem.records.criteria import Criteria
from lem.store import places
from unit.criteria import world
from unit.criteria.asking import ASKING

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

# Criterion 1 runs over two lines, and criterion 2 has a case and a chart.
TEXT = """## Acceptance criteria

Size: full, because the export gets a new column and two readers of it.

1. A CSV export holds the gift note of an order: order 1042 with the note "for Ania" has
   that text in its row.
2. An order with no gift note has an empty
   cell.
   1. The clerk exports the orders of May.
   2. Order 1043 has no note, and its cell is empty.

   ```mermaid
   flowchart TD
     A["order"] --> B["cell"]
   ```
3. The export ends in under a minute.

## The load

40,000 orders a month.
"""
WAS = "An order with no gift note has an empty cell."
NOW = 'An order with no gift note has an empty cell, never the word "None".'
ASKED = Asked(number=2, was=WAS, now=NOW, by="Ania")
# A record of the criteria as Lem 0.4.23 (`BEFORE`) wrote it: no key `rewrites`.
OLD_CRITERIA = (
    b'{"size":"full","why":"a new column","reads":[{"by":"lem",'
    b'"started":"2026-12-05T08:00:00Z","ended":"2026-12-05T08:03:00Z","asked":3,"answered":3,'
    b'"families":["opus"],"criteria":3,"flagged":1,"digest":"0123456789ab"}],'
    b'"changed":["2026-12-05T08:10:00Z"]}'
)


def read_of(text: str = TEXT) -> PersonaRead:
    """A read of the criteria `text` that flagged criterion 2, ended three minutes after EARLY."""
    sheet = sheet_of(text, "criteria.md")
    return PersonaRead(
        by="lem",
        started=world.EARLY,
        ended=world.EARLY + timedelta(minutes=3),
        asked=3,
        answered=3,
        families=("opus",),
        criteria=len(sheet.criteria),
        flagged=1,
        flagged_on=(2,),
        digest=digest.of_texts(sheet.size, sheet.criteria),
    )


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found, hold=world.WAITS, criteria=Criteria(reads=(read_of(),)))
    world.sheet(found, TEXT)
    return found


def sheet_path(checkout: Path) -> Path:
    return places.task_folder(checkout / places.STATE, world.SLUG) / "criteria.md"


def refused(call: Callable[..., object], *args: object) -> Refusal:
    with pytest.raises(Refusal) as caught:
        call(*args)
    return caught.value


class Cut:
    """The files of the rewrite, whose write of `criteria.md` stops."""

    @staticmethod
    def write_whole(path: Path, body: bytes) -> None:
        raise OSError(path, body)


def stopped(checkout: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A rewrite of criterion 2 that stopped after its record and before its file."""
    with monkeypatch.context() as cut, pytest.raises(OSError):
        cut.setattr(rewrite, "files", Cut)
        rewrite.taken(checkout, world.SLUG, ASKED)


def test_the_rewrite_replaces_the_sentence_keeps_the_case_and_is_on_record(
    checkout: Path,
) -> None:
    said = rewrite.taken(checkout, world.SLUG, ASKED)
    text = sheet_path(checkout).read_text(encoding="utf-8")
    assert text == TEXT.replace(
        "2. An order with no gift note has an empty\n   cell.\n", f"2. {NOW}\n"
    )
    before, after = (
        sheet_of(TEXT, "a.md").criteria,
        sheet_of(text, "b.md").criteria,
    )
    assert after[1].text == NOW
    assert (after[1].case, after[1].chart) == (before[1].case, before[1].chart)
    assert (after[0], after[2]) == (before[0], before[2])
    (kept,) = world.read(checkout).task.criteria.rewrites
    assert (kept.number, kept.was, kept.now, kept.by) == (2, WAS, NOW, "Ania")
    assert (said.resumed, said.wrote, said.shown) == (
        False,
        True,
        digest.shown(text.encode()),
    )


def test_the_record_comes_first_and_a_run_again_ends_a_rewrite_that_stopped(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stopped(checkout, monkeypatch)
    assert sheet_path(checkout).read_text(encoding="utf-8") == TEXT
    assert len(world.read(checkout).task.criteria.rewrites) == 1
    revision = world.read(checkout).revision
    ended = rewrite.taken(checkout, world.SLUG, ASKED)
    assert (ended.resumed, ended.wrote) == (True, True)
    assert sheet_of(sheet_path(checkout).read_text(), "x.md").criteria[1].text == NOW
    assert world.read(checkout).revision == revision
    assert len(world.read(checkout).task.criteria.rewrites) == 1


def test_a_run_again_with_the_file_at_the_new_sentence_changes_nothing_and_succeeds(
    checkout: Path,
) -> None:
    rewrite.taken(checkout, world.SLUG, ASKED)
    text = sheet_path(checkout).read_text(encoding="utf-8")
    revision = world.read(checkout).revision
    again = rewrite.taken(checkout, world.SLUG, ASKED)
    assert (again.resumed, again.wrote) == (False, False)
    assert sheet_path(checkout).read_text(encoding="utf-8") == text
    assert world.read(checkout).revision == revision


def test_a_was_that_is_not_the_sentence_now_is_refused_and_nothing_is_written(
    checkout: Path,
) -> None:
    other = Asked(number=2, was="An order has a cell.", now=NOW, by="Ania")
    found = refused(rewrite.taken, checkout, world.SLUG, other)
    assert found.code == "rewrite-was"
    assert WAS in found.why
    assert world.read(checkout).task.criteria.rewrites == ()
    assert sheet_path(checkout).read_text(encoding="utf-8") == TEXT


def test_after_an_approval_a_rewrite_and_its_run_again_are_refused(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stopped(checkout, monkeypatch)
    rewrite.taken(checkout, world.SLUG, ASKED)
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner"))
    again = refused(rewrite.taken, checkout, world.SLUG, ASKED)
    other = Asked(
        number=3, was="The export ends in under a minute.", now="x y", by="Ola"
    )
    fresh = refused(rewrite.taken, checkout, world.SLUG, other)
    assert (again.code, fresh.code) == ("approved", "approved")
    assert "lem decisions criterion" in fresh.fix


def test_a_rewrite_with_no_read_of_this_text_is_refused(tmp_path: Path) -> None:
    checkout = world.workspace(tmp_path / "shop")
    other_read = read_of(TEXT.replace("under a minute", "under two minutes"))
    world.task(checkout, hold=world.WAITS, criteria=Criteria(reads=(other_read,)))
    world.sheet(checkout, TEXT)
    assert refused(rewrite.taken, checkout, world.SLUG, ASKED).code == "not-read"
    world.task(checkout, "unread", hold=world.WAITS)
    world.sheet(checkout, TEXT, "unread")
    assert refused(rewrite.taken, checkout, "unread", ASKED).code == "not-read"
    assert sheet_path(checkout).read_text(encoding="utf-8") == TEXT


def test_after_his_change_the_read_is_of_the_text_before_and_a_rewrite_is_refused(
    checkout: Path,
) -> None:
    typed.typed(checkout, world.SLUG, "criterion 3: two minutes")
    path = checkout / "criteria-change.md"
    path.write_text(
        TEXT.replace("under a minute", "under two minutes"), encoding="utf-8"
    )
    change.changed(checkout, world.SLUG, path, "criterion 3: two minutes")
    assert refused(rewrite.taken, checkout, world.SLUG, ASKED).code == "not-read"


def test_after_his_change_back_a_run_again_of_the_rewrite_is_refused_and_writes_nothing(
    checkout: Path,
) -> None:
    """Review 1, should 4: his change after a rewrite ends it, so the same command again is a
    new rewrite, refused for want of a read, and his words stay in `criteria.md`."""
    rewrite.taken(checkout, world.SLUG, ASKED)
    typed.typed(checkout, world.SLUG, "criterion 2: as it was")
    path = checkout / "criteria-change.md"
    path.write_text(TEXT, encoding="utf-8")
    change.changed(checkout, world.SLUG, path, "criterion 2: as it was")
    assert refused(rewrite.taken, checkout, world.SLUG, ASKED).code == "not-read"
    assert sheet_path(checkout).read_text(encoding="utf-8") == TEXT


def test_criteria_that_wait_for_no_yes_take_no_rewrite(tmp_path: Path) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout, criteria=Criteria(reads=(read_of(),)))
    world.sheet(checkout, TEXT)
    assert refused(rewrite.taken, checkout, world.SLUG, ASKED).code == "not-waiting"


@pytest.mark.parametrize(
    ("asked", "code"),
    [
        (Asked(number=2, was=WAS, now=f" {WAS} ", by="Ania"), "rewrite-words"),
        (Asked(number=2, was=WAS, now="one\ntwo", by="Ania"), "rewrite-words"),
        (Asked(number=2, was=WAS, now=NOW, by=" "), "rewrite-words"),
        (Asked(number=7, was=WAS, now=NOW, by="Ania"), "no-criterion"),
    ],
)
def test_words_that_give_no_rewrite_are_refused(
    checkout: Path, asked: Asked, code: str
) -> None:
    assert refused(rewrite.taken, checkout, world.SLUG, asked).code == code
    assert world.read(checkout).task.criteria.rewrites == ()


def test_a_sentence_that_runs_past_a_blank_line_takes_no_rewrite(
    tmp_path: Path,
) -> None:
    text = TEXT.replace(
        "3. The export ends in under a minute.\n",
        "3. The export ends\n\n   in under a minute.\n",
    )
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout, hold=world.WAITS, criteria=Criteria(reads=(read_of(text),)))
    world.sheet(checkout, text)
    asked = Asked(
        number=3,
        was="The export ends in under a minute.",
        now="It ends fast.",
        by="Ola",
    )
    assert refused(rewrite.taken, checkout, world.SLUG, asked).code == "rewrite-form"
    assert sheet_path(checkout).read_text(encoding="utf-8") == text


def test_the_mark_his_wait_shows_moves_to_the_rewritten_text_and_his_yes_approves_it(
    checkout: Path,
) -> None:
    """After his No that changed no criterion the wait shows the mark of the file; the rewrite
    moves it, so his yes to the rewritten text is no text that moved under his page."""
    typed.typed(checkout, world.SLUG, "why under a minute?")
    typed.unchanged(checkout, world.SLUG)
    said = rewrite.taken(checkout, world.SLUG, ASKED)
    made = approve.approved(
        checkout, world.SLUG, approve.Asked(by="owner", shown=said.shown)
    )
    assert made.criteria[1].text == NOW


def test_lem_criteria_rewrite_prints_the_rewrite_in_the_envelope(
    checkout: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    words = ("--number", "2", "--was", WAS, "--now", NOW, "--by", "Ania")
    code = lazy.main(
        ["--repo", str(checkout), "criteria", "rewrite", world.SLUG, *words]
    )
    said = json.loads(capsys.readouterr().out)
    assert code == 0
    assert (
        said["result"]["number"],
        said["result"]["now"],
        said["result"]["wrote"],
    ) == (
        2,
        NOW,
        True,
    )


def test_a_record_of_the_old_form_reads_and_each_old_key_stays_in_the_one_the_new_code_writes() -> (
    None
):
    old = msgspec.json.decode(OLD_CRITERIA, type=Criteria)
    assert old.rewrites == ()
    taken = Rewrite(number=2, was="a", now="b", by="Ania", at=old.reads[0].started)
    new = msgspec.structs.replace(old, rewrites=(taken,))
    written = msgspec.json.decode(msgspec.json.encode(new))
    assert written.pop("rewrites") == [
        {
            "number": 2,
            "was": "a",
            "now": "b",
            "by": "Ania",
            "at": "2026-12-05T08:00:00Z",
        }
    ]
    assert written == msgspec.json.decode(OLD_CRITERIA)


def test_after_a_change_of_the_build_his_approval_of_the_criteria_it_changed_meets_no_rewrite(
    checkout: Path,
) -> None:
    """Review 2, must-fix 2: a change of the build is a decision, not one of his notes, and the
    rewrite before his first yes no longer binds the text he approves after it."""
    rewrite.taken(checkout, world.SLUG, ASKED)
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner"))
    later = "An order with no gift note has an empty cell, and no dash."
    case = (
        "\n1. The clerk exports the orders of May."
        "\n2. Order 1043 has no note, and its cell is empty."
    )
    asked = CriterionAsked(
        how="changed",
        number=2,
        was=f"{NOW}{case}",
        now=f"{later}{case}",
        why="the build",
        by="lead",
    )
    criterion.recorded(checkout, world.SLUG, asked, ASKING)
    text = sheet_path(checkout).read_text(encoding="utf-8")
    world.sheet(checkout, text.replace(NOW, later))
    made = approve.approved(checkout, world.SLUG, approve.Asked(by="owner"))
    assert made.criteria[1].text == later
