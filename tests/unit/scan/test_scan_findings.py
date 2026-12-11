"""`lem scan end`: the code counts each finding's sessions and files one proposal for a cause that
comes back, in the repository that owns it, and keeps the rest in the report; a cause the scan
filed is filed once while its item waits; Lem's own cause goes to the one copy where the owner
runs Lem's tasks, or stays in the report with an issue link (the plan of 2026-12-08, task 2;
criteria 2 and 3)."""

import datetime as dt
from typing import TYPE_CHECKING

from lem.addons.proposals import days
from lem.addons.scan import history
from lem.store import places
from unit.scan.world import SCAN, Mac, finding, run_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.scan_runs import Finding

AT = dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC)
SCANNED = SCAN.date()


def scans_of(checkout: Path, day: dt.date = SCANNED) -> list[str]:
    """The moves of the scan's proposals of `day` in `checkout`."""
    record = days.read(days.path_of(checkout / places.STATE, "scan", day), "scan")
    return [one.move for one in record.proposals] if record else []


def findings_of(mac: Mac, day: dt.date = SCANNED) -> tuple[Finding, ...]:
    """The findings of the last run of the day's record."""
    record = history.read(history.path_of(mac.folder, day))
    assert record is not None
    return record.runs[-1].findings


def test_a_cause_in_two_repositories_is_one_proposal_where_it_lives(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    gift = mac.session(lem, "gift-note", AT)
    refund = mac.session(mybaze, "refund-total", AT)
    export = mac.session(lem, "export-order", AT)
    mac.begin(SCAN)
    done = mac.end(
        run_of(
            finding(mybaze, [(lem, gift), (mybaze, refund)]),
            finding(lem, [(lem, export)], "a slow test"),
        ),
        SCAN,
    )
    assert [(one.checkout, one.names) for one in done.filed] == [
        (str(mybaze), ("scan of 2026-12-08 #1",))
    ]
    assert scans_of(mybaze) == ["Fix: the checks ran from the main checkout"]
    assert scans_of(lem) == []
    assert not (lem / places.STATE / "scans").exists()
    record = days.read(days.path_of(mybaze / places.STATE, "scan", SCAN.date()), "scan")
    assert record is not None
    source = record.proposals[0].source
    assert str(lem / places.STATE / "tasks" / "gift-note") in source
    assert str(mybaze / places.STATE / "tasks" / "refund-total") in source
    assert refund in source
    slow = findings_of(mac)[1]
    assert (slow.proposal, slow.why) == (None, "seen in one task of one repository")
    assert done.kept == ("scan 2026-12-08 #2",)
    assert (mybaze / places.STATE / ".gitignore").read_text() == "*\n"


def test_two_tasks_of_one_repository_come_back_and_two_sessions_of_one_task_do_not(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", AT)
    again = mac.session(lem, "gift-note", AT, "gift-note-again")
    export = mac.session(lem, "export-order", AT)
    mac.begin(SCAN)
    done = mac.end(
        run_of(
            finding(lem, [(lem, gift), (lem, export)]),
            finding(lem, [(lem, gift), (lem, again)], "a slow test"),
            finding(lem, [(lem, export)], "a lost note"),
        ),
        SCAN,
    )
    assert [one.names for one in done.filed] == [("scan of 2026-12-08 #1",)]
    assert done.kept == ("scan 2026-12-08 #2", "scan 2026-12-08 #3")
    found = [(one.counted, one.repositories, one.why) for one in findings_of(mac)]
    assert found == [
        (2, 1, None),
        (2, 1, "seen in one task of one repository"),
        (1, 1, "seen in one task of one repository"),
    ]
