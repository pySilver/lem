"""The scan's report, `scan/DAY.md` in Lem's home folder: what each run read, and each finding with
its repositories, its sessions, and whether it was filed and as which proposal; a run with no
finding writes one too (the plan of 2026-12-08, task 2; criterion 5)."""

import datetime as dt
from typing import TYPE_CHECKING

from lem.addons.scan import history
from lem.records.scan_runs import ScanDay
from unit.scan.world import LATER, SCAN, Mac, finding, run_of

if TYPE_CHECKING:
    from pathlib import Path

AT = dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC)


def test_a_run_with_no_finding_writes_its_report_and_record(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mac.begin(SCAN)
    done = mac.end(run_of(), SCAN)
    report = mac.folder / "2026-12-08.md"
    assert done.report == str(report)
    assert done.record == str(mac.folder / "2026-12-08.json")
    text = report.read_text(encoding="utf-8")
    assert text.startswith("# The scans of 2026-12-08\n\nA proposal is one entry of")
    assert "## The run of 2026-12-08T03:00Z" in text
    assert (
        f"- lem (`{lem}`), from the oldest session kept to 2026-12-08T03:00Z, whole"
        in text
    )
    assert "No finding." in text
    assert history.read(history.path_of(mac.folder, SCAN.date())) is not None


def test_the_report_names_each_findings_repositories_sessions_and_proposal(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    gift = mac.session(lem, "gift-note", AT)
    refund = mac.session(mybaze, "refund-total", AT)
    mac.begin(SCAN)
    mac.end(
        run_of(
            finding(mybaze, [(lem, gift), (mybaze, refund)]),
            finding(lem, [(lem, gift)], "a slow test"),
        ),
        SCAN,
    )
    text = (mac.folder / "2026-12-08.md").read_text(encoding="utf-8")
    assert "### scan 2026-12-08 #1: the checks ran from the main checkout" in text
    assert "2 sessions in 2 repositories." in text
    assert f"- `{lem}`, task gift-note: `{gift}`" in text
    assert f"- `{mybaze}`, task refund-total: `{refund}`" in text
    assert f"Filed as scan of 2026-12-08 #1 in `{mybaze}`." in text
    assert "### scan 2026-12-08 #2: a slow test" in text
    assert "Not filed: seen in one session of one repository." in text


def test_a_second_run_of_the_day_adds_its_part_under_its_own_time(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", AT)
    mac.begin(SCAN)
    mac.end(run_of(finding(lem, [(lem, gift)], "a slow test")), SCAN)
    mac.tell(SCAN)
    mac.begin(LATER, session="S-NEXT")
    mac.end(run_of(), LATER)
    record = history.read(history.path_of(mac.folder, SCAN.date()))
    assert isinstance(record, ScanDay)
    assert [run.at for run in record.runs] == [SCAN, LATER]
    text = (mac.folder / "2026-12-08.md").read_text(encoding="utf-8")
    assert text.index("## The run of 2026-12-08T03:00Z") < text.index(
        "## The run of 2026-12-08T03:20Z"
    )
    assert "### scan 2026-12-08 #1: a slow test" in text
