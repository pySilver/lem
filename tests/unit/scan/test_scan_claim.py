"""`lem scan begin`: the one scan of the Mac reads each repository of the list from where its last
scan stopped, a second scan while one runs writes nothing, and the scan after a dead one takes it
over and finishes its filings (the plan of 2026-12-08, task 2; criterion 1)."""

import datetime as dt
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.addons.proposals import adding, days
from lem.addons.scan import beginning, claims, history
from lem.cli.scan import begin
from lem.kernel.errors import Refusal
from lem.store import places
from unit.scan.world import (
    CLOSED,
    FIRST,
    JOB,
    LATER,
    NEXT,
    SCAN,
    SECOND,
    Mac,
    checkout_of,
    finding,
    run_of,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.given import RunGiven
    from lem.addons.proposals.record import Kind


def snapshot(folder: Path) -> dict[str, bytes]:
    """Every file of the scan's folder, by its path, with its bytes."""
    return {
        str(path): path.read_bytes()
        for path in sorted(folder.rglob("*"))
        if path.is_file() and path.name != claims.LOCK
    }


def test_a_scan_reads_each_repository_from_its_last_scan_or_all_it_keeps(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mac.session(lem, "gift-note", dt.datetime(2026, 12, 6, 12, tzinfo=dt.UTC), "old")
    mac.begin(FIRST)
    mac.end(run_of(), FIRST)
    mac.tell(FIRST)
    mybaze = mac.checkout("mybaze")
    new = mac.session(lem, "gift-note", dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC))
    kept = mac.session(
        mybaze, "refund-total", dt.datetime(2026, 12, 1, 9, tzinfo=dt.UTC)
    )
    claim = mac.begin(SCAN)
    assert claim.at == SCAN
    assert [one.name for one in claim.checkouts] == ["lem", "mybaze"]
    read = checkout_of(claim, lem)
    assert read["since"] == "2026-12-07T03:00:00Z"
    assert read["until"] == "2026-12-08T03:00:00Z"
    assert [one["path"] for one in read["transcripts"]] == [new]
    assert read["transcripts"][0]["task"] == "gift-note"
    first = checkout_of(claim, mybaze)
    assert first["since"] is None
    assert [one["path"] for one in first["transcripts"]] == [kept]


def test_a_second_scan_while_one_runs_says_since_when_and_where_and_writes_nothing(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    mac.checkout("lem")
    mac.begin(SCAN)
    before = snapshot(mac.folder)
    with pytest.raises(Refusal) as second:
        mac.begin(SECOND, session="S-OTHER")
    assert second.value.code == "running"
    assert "since 2026-12-08T03:00Z" in second.value.why
    assert JOB in second.value.why
    assert snapshot(mac.folder) == before


def test_a_scan_that_runs_in_another_window_is_not_taken_over(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    mac.checkout("lem")
    mac.begin(SCAN)
    del mac.terminal.panes[JOB]
    mac.terminal.elsewhere[JOB] = mac.terminal.grounds.pop(JOB)
    before = snapshot(mac.folder)
    with pytest.raises(Refusal) as second:
        mac.begin(SECOND, session="S-OTHER")
    assert second.value.code == "running"
    assert JOB in second.value.why
    assert snapshot(mac.folder) == before


def test_a_transcript_logged_twice_is_read_once(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    path = mac.session(lem, "gift-note", dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC))
    mac.logged(lem, "gift-note", tmp_path / "transcripts" / "gift-note.jsonl")
    mac.logged(lem, "other-task", tmp_path / "transcripts" / "gift-note.jsonl")
    claim = mac.begin(SCAN)
    assert [one["path"] for one in checkout_of(claim, lem)["transcripts"]] == [path]
    done = mac.end(
        run_of(finding(lem, [(lem, path), (lem, path)], "a slow test")), SCAN
    )
    record = history.read(history.path_of(mac.folder, SCAN.date()))
    assert record is not None
    assert record.runs[0].findings[0].counted == 1
    assert done.filed == ()


def test_a_repository_whose_folder_is_gone_is_not_read_and_the_report_names_it(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    mac.checkout("lem")
    gone = mac.checkout("shop")
    for path in sorted(gone.rglob("*"), reverse=True):
        path.rmdir() if path.is_dir() else path.unlink()
    gone.rmdir()
    claim = mac.begin(SCAN)
    assert [one.name for one in claim.checkouts] == ["lem"]
    assert [(one.path, one.why) for one in claim.gone] == [
        (str(gone), "its folder is gone")
    ]
    done = mac.end(run_of(), SCAN)
    report = (tmp_path / done.report).read_text(encoding="utf-8")
    assert f"Not read: `{gone}`, its folder is gone." in report


def test_the_scan_after_a_dead_one_takes_it_over_and_says_so(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    mac.checkout("lem")
    mac.begin(SCAN)
    mac.closed()
    claim = mac.begin(LATER, session="S-NEXT")
    assert claim.took_over is not None
    assert (claim.took_over.session, claim.took_over.at) == (JOB, SCAN)
    assert claims.read(mac.folder) == claim
    assert begin.said(claim).endswith(
        f"It took over the scan of 2026-12-08T03:00Z of the session {JOB}, which had "
        "ended."
    )


def test_a_scan_begun_again_in_its_own_session_takes_its_claim_up_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    at = dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC)
    gift = mac.session(lem, "gift-note", at)
    export = mac.session(lem, "export-order", at)
    mac.begin(SCAN)

    def cut(*_: object) -> adding.Added:
        raise OSError("the owner stopped the agent")

    monkeypatch.setattr(adding, "added", cut)
    with pytest.raises(OSError, match="the owner stopped the agent"):
        mac.end(run_of(finding(lem, [(lem, gift), (lem, export)])), SCAN)
    monkeypatch.undo()
    claim = mac.begin(SECOND)
    assert (claim.session, claim.at, claim.finished) == (JOB, SECOND, (SCAN,))
    assert claim.took_over is not None
    assert (claim.took_over.session, claim.took_over.at) == (JOB, SCAN)
    assert claims.read(mac.folder) == claim
    assert begin.said(claim).endswith(
        "It took over the scan of 2026-12-08T03:00Z that the owner stopped in this "
        "session."
    )
    record = days.read(days.path_of(lem / places.STATE, "scan", SCAN.date()), "scan")
    assert record is not None
    assert [one.move for one in record.proposals] == [
        "Fix: the checks ran from the main checkout"
    ]


def test_a_claim_whose_pane_holds_a_shell_is_dead_but_one_that_starts_is_not(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    mac.checkout("lem")
    mac.begin(SCAN)
    mac.terminal.grounds[JOB] = ()
    with pytest.raises(Refusal) as starting:
        mac.begin(SCAN + dt.timedelta(seconds=30), session="S-NEXT")
    assert starting.value.code == "running"
    claim = mac.begin(CLOSED, session="S-NEXT")
    assert claim.took_over is not None
    assert claim.took_over.session == JOB


def test_a_tree_agterm_cannot_give_takes_over_nothing(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    mac.checkout("lem")
    mac.begin(SCAN)
    before = snapshot(mac.folder)
    mac.terminal.unreadable = "agtermctl gave no answer in 5 s"
    with pytest.raises(Refusal) as unlisted:
        mac.begin(LATER, session="S-NEXT")
    assert unlisted.value.code == "terminal"
    assert snapshot(mac.folder) == before


def test_a_scan_runs_only_in_an_agterm_session(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    mac.checkout("lem")
    with pytest.raises(Refusal) as outside:
        beginning.begun(mac.home, mac.terminal, SCAN)
    assert outside.value.code == "no-session"


def test_only_the_session_that_holds_the_claim_ends_or_tells_its_run(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    mac.checkout("lem")
    mac.begin(SCAN)
    mac.caller("S-OTHER")
    with pytest.raises(Refusal) as other:
        mac.end(run_of(), SCAN)
    assert other.value.code == "not-claimed"
    with pytest.raises(Refusal) as told:
        mac.tell(SCAN)
    assert told.value.code == "not-claimed"


def test_a_takeover_finishes_an_end_that_wrote_one_repository_of_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    at = dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC)
    gift = mac.session(lem, "gift-note", at)
    export = mac.session(lem, "export-order", at)
    refund = mac.session(mybaze, "refund-total", at)
    claim = mac.begin(SCAN)
    assert claim.finished == ()
    real = adding.added

    def cut(
        state: Path, kind: Kind, day: dt.date, run: RunGiven, now: dt.datetime
    ) -> adding.Added:
        if state.parents[1] == mybaze:
            raise OSError("the session died")
        return real(state, kind, day, run, now)

    monkeypatch.setattr(adding, "added", cut)
    findings = run_of(
        finding(lem, [(lem, gift), (lem, export)], "a stage reads a missing file"),
        finding(mybaze, [(lem, gift), (mybaze, refund)]),
    )
    with pytest.raises(OSError, match="the session died"):
        mac.end(findings, SCAN)
    monkeypatch.setattr(adding, "added", real)
    mac.closed()
    taken = mac.begin(LATER, session="S-NEXT")
    assert taken.finished == (SCAN,)
    lem_record = days.read(
        days.path_of(lem / places.STATE, "scan", SCAN.date()), "scan"
    )
    assert lem_record is not None
    assert [run.at for run in lem_record.runs] == [SCAN]
    assert len(lem_record.proposals) == 1
    mybaze_record = days.read(
        days.path_of(mybaze / places.STATE, "scan", SCAN.date()), "scan"
    )
    assert mybaze_record is not None
    assert [run.at for run in mybaze_record.runs] == [SCAN]
    record = history.read(history.path_of(mac.folder, SCAN.date()))
    assert record is not None
    run = record.runs[0]
    assert run.ended == LATER
    assert [one.proposal for one in run.findings] == [
        "scan of 2026-12-08 #1",
        "scan of 2026-12-08 #1",
    ]
    assert [one.checkout for one in run.findings] == [str(lem), str(mybaze)]


def test_a_checkout_not_read_whole_keeps_its_since(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    mac.begin(FIRST)
    mac.end(
        run_of(
            unread=[{"checkout": str(mybaze), "why": "the searches ran out of time"}]
        ),
        FIRST,
    )
    mac.tell(FIRST)
    claim = mac.begin(NEXT)
    assert checkout_of(claim, lem)["since"] == "2026-12-07T03:00:00Z"
    assert checkout_of(claim, mybaze)["since"] is None
    record = history.read(history.path_of(mac.folder, FIRST.date()))
    assert record is not None
    parts = [msgspec.to_builtins(one) for one in record.runs[0].checkouts]
    assert [(one["whole"], one["why"]) for one in parts] == [
        (True, None),
        (False, "the searches ran out of time"),
    ]
