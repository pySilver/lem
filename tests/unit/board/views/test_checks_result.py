"""The green mark of the checks follows the result of the newest run, not each command alone
(criterion 4 of `docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`, task 1): the board's
mark of red checks (`marks.checks`), the checks tag of the panel (`tags.checks_chip`), its
Checks stat (`stats.checks`), and the overview of the tab Checks and review (`checks/glance.py`,
task 2). The newest `CheckEnd` of the journal gives the result; the commands
of `landing.checked` are its commands only when its `run` is that end's `run`, or, for an end and
a run of the release before with no run id, when their tip, order and outcome agree.

The entries are made from their JSON form, as the store reads them, so that a key the release
before does not know (`run` and `refused` of `CheckEnd`, `exit` of `CommandEnd`) is read past
there as it is in a record, and the case fails on what the board shows."""

from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.landing.checks_kept import end_of
from lem.app.landing.checks_verdict import Verdict
from lem.board.views import marks
from lem.board.views.checks import tab as checks_tab
from lem.board.views.panel import stats, tags
from lem.board.views.world import Seen
from lem.records.journal.landing import CheckEnd
from lem.records.landing.checks import Checked, Outcome
from lem.records.landing.record import Landing
from unit.board.views.small import live, world
from unit.landing import worlds

if TYPE_CHECKING:
    from lem.board.inputs.parts import Chip
    from lem.board.inputs.task.now import Stat
    from lem.records.record import Record

SLUG = "export-notes"
TIP = "d432457145c1bfc2cd53b9433afc530bd73fe5c7"
BASE = "5a10fdebc0e1f2a3b4c5d6e7f8091a2b3c4d5e6f"
TREE = "e" * 40
COMMAND = ".venv/bin/python -I -B tests --level landing"
PASSED_LAST = "total: collected 1942, passed 1942, skipped 0, failed 0"
STOPPED_LAST = "Terminated"
# What the checks refused, in the owner's words (`Verdict.refused`).
REASON = "the tests of criterion 2 pass on the base commit too"
OUTPUT = "checks/landing-1.txt"

type Ending = Literal["passed", "red", "refused", "stopped"]


def at(minutes: int) -> str:
    """The moment `minutes` after the record's moment, as the journal writes it."""
    return msgspec.json.encode(MOMENT + timedelta(minutes=minutes)).decode().strip('"')


def outcome(*, passed: bool, code: int, last: str) -> Outcome:
    """The one command's outcome in `landing.checked`."""
    return Outcome(command=COMMAND, exit=code, last=last, output=OUTPUT, passed=passed)


def checked(kind: Ending, outcomes: tuple[Outcome, ...], run: str | None) -> Checked:
    """The run of the checks the record keeps, on `TIP`, with the run id `run`."""
    return Checked(
        tip=TIP,
        tree=TREE,
        base=BASE,
        inputs="inputs",
        outcome=kind,
        outcomes=outcomes,
        run=run,
        at=MOMENT + timedelta(minutes=4),
    )


def ended(minutes: int, kind: str, **keys: object) -> CheckEnd:
    """A `CheckEnd` from its JSON form: its kind, its moment, the line for the owner and `keys`."""
    said = {
        "passed": f"{SLUG}: the checks passed; nothing for you",
        "refused": f"{SLUG}: the checks refused the change: {REASON}; a builder repairs it",
        "stopped": f"{SLUG}: the checks were stopped; the landing waits for your word",
    }[kind]
    entry: dict[str, object] = {
        "kind": "check-end",
        "at": at(minutes),
        "outcome": kind,
        "say": said,
        "tip": TIP,
        **keys,
    }
    return msgspec.convert(entry, type=CheckEnd)


def command(*, passed: bool, code: int, last: str) -> dict[str, object]:
    """One command of a `CheckEnd` in its JSON form, with its exit."""
    return {
        "name": COMMAND,
        "passed": passed,
        "last": last,
        "output": OUTPUT,
        "exit": code,
    }


def landed(run: Checked, *journal: CheckEnd) -> Record:
    """The task `SLUG` with the run `run` on record and the journal's ends `journal`."""
    made = record(SLUG, status="landing")
    return replace(made, landing=Landing(checked=run), journal=journal)


@dataclass(frozen=True, kw_only=True)
class Row:
    """A record, the reason its board says in view (None for none), and whether the commands of
    `landing.checked` are another run's, which no mark may show."""

    record: Record
    reason: str | None
    stale: bool


PASSED = outcome(passed=True, code=0, last=PASSED_LAST)
ROWS = {
    # The project's command exits 0, and the check of the criteria then refuses the run.
    "refused-with-every-command-passed": Row(
        record=landed(
            checked("refused", (PASSED,), "run-7"),
            ended(
                5,
                "refused",
                run="run-7",
                refused=REASON,
                seconds=233,
                commands=[command(passed=True, code=0, last=PASSED_LAST)],
            ),
        ),
        reason=REASON,
        stale=False,
    ),
    # A pass, then a stop at the gate before the first command: `begin.again` keeps the old
    # pass, and `checks_ready.stopped_before` writes only a stopped end, with no run of its own.
    "stopped-before-the-first-command-after-a-pass": Row(
        record=landed(
            checked("passed", (PASSED,), "run-3"),
            ended(
                5,
                "passed",
                run="run-3",
                seconds=233,
                commands=[command(passed=True, code=0, last=PASSED_LAST)],
            ),
            ended(30, "stopped"),
        ),
        reason=None,
        stale=True,
    ),
    # A run stopped in its command, then a stop at the gate on the same tip: tip, order and
    # outcome agree with the first run, and the run ids do not.
    "stopped-at-the-gate-after-a-run-stopped-in-its-command": Row(
        record=landed(
            checked(
                "stopped",
                (outcome(passed=False, code=143, last=STOPPED_LAST),),
                "run-5",
            ),
            ended(
                5,
                "stopped",
                run="run-5",
                seconds=40,
                commands=[command(passed=False, code=143, last=STOPPED_LAST)],
            ),
            ended(30, "stopped", run="run-6"),
        ),
        reason=None,
        stale=True,
    ),
}


def chip_text(chip: Chip | None) -> str:
    """The words of a chip and its hover, empty for no chip."""
    return "" if chip is None else f"{chip.label}\n{chip.title or ''}"


def stat_text(stat: Stat) -> str:
    """The value of a stat and what it says under it."""
    return f"{stat.shown}\n{stat.said}"


@pytest.mark.parametrize("name", ROWS)
def test_criterion_4_the_result_of_the_newest_run_sets_the_mark_the_tag_the_stat_and_the_overview(
    name: str,
) -> None:
    row = ROWS[name]
    mark = marks.checks(row.record)
    tag = tags.checks_chip(row.record)
    stat = stats.checks(row.record)
    looks = [chip.look for chip in (mark, tag) if chip is not None]
    assert "ok" not in looks, f"{name}: a chip shows the checks green"
    assert stat.look != "ok", f"{name}: the Checks stat shows them green"
    if row.reason is not None:
        assert tag is not None, f"{name}: the panel has no checks tag"
        assert row.reason in chip_text(tag), f"{name}: the tag does not give the reason"
        assert row.reason in stat_text(stat), (
            f"{name}: the stat does not give the reason"
        )
    if row.stale:
        shown = chip_text(mark) + chip_text(tag)
        assert COMMAND not in shown, f"{name}: a chip shows the commands of another run"
    seen = Seen(record=row.record, session=live())
    glance = getattr(checks_tab.checks(world(seen), seen), "glance", None)
    assert glance is not None, f"{name}: the tab Checks and review has no overview"
    assert glance.look != "done", f"{name}: the overview shows the checks green"
    said = "\n".join((glance.verdict, *(flag.said for flag in glance.flags)))
    if row.reason is not None:
        assert row.reason in said, f"{name}: the overview does not give the reason"
    if row.stale:
        assert COMMAND not in said, f"{name}: the overview shows another run's command"


def test_two_releases_an_end_of_the_release_before_reads_and_its_keys_stay_in_a_new_end() -> (
    None
):
    """A refused run of the release before: its `Checked` with no run id, its `CheckEnd` with no
    `run` and no `refused`, its command with no `exit`. They pair by tip, order and outcome, so
    the board shows the run refused, with its reason from the end's line, the slug taken off. An
    end that `checks_kept.end_of` writes keeps each key of the old end and adds the three."""
    old_command = {
        "name": COMMAND,
        "passed": True,
        "last": PASSED_LAST,
        "output": OUTPUT,
    }
    old_end: dict[str, object] = {
        "kind": "check-end",
        "at": at(5),
        "outcome": "refused",
        "say": (
            f"{SLUG}: the checks refused the change: {REASON}; a builder repairs it, "
            "nothing for you"
        ),
        "commands": [old_command],
        "seconds": 233,
        "tip": TIP,
    }
    old = landed(
        checked("refused", (PASSED,), None), msgspec.convert(old_end, type=CheckEnd)
    )
    tag = tags.checks_chip(old)
    stat = stats.checks(old)
    assert tag is not None
    assert tag.look != "ok"
    assert stat.look != "ok"
    assert REASON in chip_text(tag)
    assert REASON in stat_text(stat)

    refused = checked("refused", (PASSED,), "run-9")
    red = checked("red", (outcome(passed=False, code=1, last="1 failed"),), "run-10")
    written = [
        msgspec.to_builtins(
            end_of(
                worlds.task(), worlds.world(), verdict, MOMENT + timedelta(minutes=9)
            )
        )
        for verdict in (
            Verdict(run=refused, refused=REASON, seconds=233),
            Verdict(run=red, seconds=120),
        )
    ]
    for new in written:
        assert set(old_end) <= set(new), f"an old key is missing in {new}"
        assert set(old_command) <= set(new["commands"][0])
    assert written[0].get("run") == "run-9"
    assert written[0].get("refused") == REASON
    assert written[1].get("run") == "run-10"
    assert written[1]["commands"][0].get("exit") == 1
