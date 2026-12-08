"""`lem scan end`: the code counts each finding's sessions and files one proposal for a cause that
comes back, in the repository that owns it, and keeps the rest in the report; a cause the scan
filed is filed once while its item waits; Lem's own cause goes to the one copy where the owner
runs Lem's tasks, or stays in the report with an issue link (the plan of 2026-12-08, task 2;
criteria 2 and 3)."""

import datetime as dt
import json
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, urlsplit

import msgspec
import pytest

from fakes.records import record
from lem.addons.proposals import adding, days, listing
from lem.addons.scan import history
from lem.kernel.errors import Refusal
from lem.store import places, tasks
from unit.addons.flow.runs import judge
from unit.scan.world import FIRST, NEXT, SCAN, Mac, finding, run_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.scan_runs import Finding

AT = dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC)
SCANNED = SCAN.date()
LATE = dt.datetime(2026, 12, 8, 10, tzinfo=dt.UTC)


def scans_of(checkout: Path, day: dt.date = SCANNED) -> list[str]:
    """The moves of the scan's proposals of `day` in `checkout`."""
    record = days.read(days.path_of(checkout / places.STATE, "scan", day), "scan")
    return [one.move for one in record.proposals] if record else []


def findings_of(mac: Mac, day: dt.date = SCANNED) -> tuple[Finding, ...]:
    """The findings of the last run of the day's record."""
    record = history.read(history.path_of(mac.folder, day))
    assert record is not None
    return record.runs[-1].findings


def lem_copy(mac: Mac, name: str = "lem", *, runs_tasks: bool = True) -> Path:
    """A checkout of Lem's own source, where the owner runs Lem's tasks unless `runs_tasks`
    is false."""
    path = mac.checkout(name)
    (path / ".claude-plugin").mkdir()
    (path / ".claude-plugin" / "plugin.json").write_text(
        json.dumps({"name": "lem", "version": "0.4.26"})
    )
    if runs_tasks:
        tasks.create(path / places.STATE, record("lem-task"))
    return path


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


def test_a_held_finding_that_a_second_runs_session_shows_again_is_filed(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    gift = mac.session(lem, "gift-note", dt.datetime(2026, 12, 6, 10, tzinfo=dt.UTC))
    mac.begin(FIRST)
    mac.end(run_of(finding(lem, [(lem, gift)])), FIRST)
    mac.tell(FIRST)
    refund = mac.session(mybaze, "refund-total", AT)
    claim = mac.begin(SCAN)
    assert [(one.name, one.cause) for one in claim.held] == [
        ("scan 2026-12-07 #1", "the checks ran from the main checkout")
    ]
    done = mac.end(
        run_of(finding(mybaze, [(mybaze, refund)], same_as=["scan 2026-12-07 #1"])),
        SCAN,
    )
    assert [one.names for one in done.filed] == [("scan of 2026-12-08 #1",)]
    filed = findings_of(mac)[0]
    assert (filed.counted, filed.repositories) == (2, 2)
    assert mac.tell(SCAN).held
    assert mac.begin(NEXT, session="S-NEXT").held == ()


def test_a_findings_sessions_are_its_own_then_those_of_the_held_findings_it_names(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    old = dt.datetime(2026, 12, 6, 10, tzinfo=dt.UTC)
    gift = mac.session(lem, "gift-note", old)
    again = mac.session(lem, "gift-note", old, "gift-note-again")
    mac.begin(FIRST)
    mac.end(run_of(finding(lem, [(lem, gift), (lem, again)])), FIRST)
    mac.tell(FIRST)
    mac.session(lem, "gift-note", AT, "gift-note-again")
    mac.begin(SCAN)
    mac.end(run_of(finding(lem, [(lem, again)], same_as=["scan 2026-12-07 #1"])), SCAN)
    assert [one.transcript for one in findings_of(mac)[0].sessions] == [again, gift]


def test_a_held_finding_named_only_through_another_is_held_no_more_once_it_files(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", dt.datetime(2026, 12, 6, 10, tzinfo=dt.UTC))
    mac.begin(FIRST)
    mac.end(run_of(finding(lem, [(lem, gift)])), FIRST)
    mac.tell(FIRST)
    again = mac.session(lem, "gift-note", AT, "gift-note-again")
    mac.begin(SCAN)
    mac.end(run_of(finding(lem, [(lem, again)], same_as=["scan 2026-12-07 #1"])), SCAN)
    mac.tell(SCAN)
    refund = mac.session(lem, "refund", LATE)
    claim = mac.begin(NEXT, session="S-NEXT")
    assert [one.name for one in claim.held] == [
        "scan 2026-12-07 #1",
        "scan 2026-12-08 #1",
    ]
    done = mac.end(
        run_of(finding(lem, [(lem, refund)], same_as=["scan 2026-12-08 #1"])), NEXT
    )
    assert [one.names for one in done.filed] == [("scan of 2026-12-09 #1",)]
    filed = findings_of(mac, NEXT.date())[0]
    assert [one.transcript for one in filed.sessions] == [refund, again, gift]
    mac.tell(NEXT)
    after = dt.datetime(2026, 12, 10, 3, 0, tzinfo=dt.UTC)
    assert mac.begin(after, session="S-AFTER").held == ()


def test_a_held_name_or_a_session_begin_did_not_print_is_refused(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", AT)
    mac.begin(SCAN)
    with pytest.raises(Refusal) as held:
        mac.end(
            run_of(finding(lem, [(lem, gift)], same_as=["scan 2026-12-01 #1"])), SCAN
        )
    assert held.value.code == "scan-held"
    with pytest.raises(Refusal) as session:
        mac.end(run_of(finding(lem, [(lem, gift), (lem, "/elsewhere.jsonl")])), SCAN)
    assert session.value.code == "scan-session"
    assert not history.path_of(mac.folder, SCAN.date()).exists()


def passed_cause(mac: Mac, lem: Path, mybaze: Path) -> tuple[str, str]:
    """A first scan that files the cause in `mybaze`, which the reviewer passes; two new
    sessions of the next day."""
    gift = mac.session(lem, "gift-note", dt.datetime(2026, 12, 6, 10, tzinfo=dt.UTC))
    refund = mac.session(
        mybaze, "refund-total", dt.datetime(2026, 12, 6, 11, tzinfo=dt.UTC)
    )
    mac.begin(FIRST)
    mac.end(run_of(finding(mybaze, [(lem, gift), (mybaze, refund)])), FIRST)
    judge(
        mybaze / places.STATE,
        [{"proposal": "scan of 2026-12-07 #1", "passed": "checks"}],
        {"checks": "The checks run in the worktree"},
        today=FIRST.date(),
    )
    mac.tell(FIRST)
    return mac.session(lem, "coupon", AT), mac.session(mybaze, "refund-again", AT)


def test_a_finding_of_a_filed_cause_whose_item_waits_stays_in_the_report(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    coupon, again = passed_cause(mac, lem, mybaze)
    claim = mac.begin(SCAN)
    assert [(one.name, one.item_path) for one in claim.filed] == [
        (
            "scan of 2026-12-07 #1",
            ".lem/state/backlog/the-checks-run-in-the-worktree.md",
        )
    ]
    cause = {"checkout": str(mybaze), "name": "scan of 2026-12-07 #1"}
    done = mac.end(
        run_of(finding(mybaze, [(lem, coupon), (mybaze, again)], filed=cause)), SCAN
    )
    assert done.filed == ()
    kept = findings_of(mac)[0]
    assert kept.named == "scan of 2026-12-07 #1"
    assert kept.why is not None
    assert (
        "whose item .lem/state/backlog/the-checks-run-in-the-worktree.md waits"
        in kept.why
    )
    assert scans_of(mybaze) == []


def test_a_finding_of_a_cause_whose_item_is_done_is_filed_again(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    coupon, again = passed_cause(mac, lem, mybaze)
    item = mybaze / places.STATE / "backlog" / "the-checks-run-in-the-worktree.md"
    assert item.is_file()
    item.unlink()
    claim = mac.begin(SCAN)
    assert claim.filed == ()
    cause = {"checkout": str(mybaze), "name": "scan of 2026-12-07 #1"}
    with pytest.raises(Refusal) as unprinted:
        mac.end(
            run_of(finding(mybaze, [(lem, coupon), (mybaze, again)], filed=cause)),
            SCAN,
        )
    assert unprinted.value.code == "scan-cause"
    done = mac.end(run_of(finding(mybaze, [(lem, coupon), (mybaze, again)])), SCAN)
    assert [one.names for one in done.filed] == [("scan of 2026-12-08 #1",)]
    undecided = listing.listed(mybaze / places.STATE).undecided
    assert [one.name for one in undecided] == ["scan of 2026-12-08 #1"]


def test_a_refuted_cause_files_again_only_with_a_new_fact(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", dt.datetime(2026, 12, 6, 10, tzinfo=dt.UTC))
    export = mac.session(
        lem, "export-order", dt.datetime(2026, 12, 6, 11, tzinfo=dt.UTC)
    )
    mac.begin(FIRST)
    mac.end(run_of(finding(lem, [(lem, gift), (lem, export)])), FIRST)
    judge(
        lem / places.STATE,
        [{"proposal": "scan of 2026-12-07 #1", "refuted": "the hook stops it already"}],
        today=FIRST.date(),
    )
    mac.tell(FIRST)
    coupon = mac.session(lem, "coupon", AT)
    refund = mac.session(lem, "refund", AT)
    claim = mac.begin(SCAN)
    assert [(one.name, one.reason) for one in claim.refuted] == [
        ("scan of 2026-12-07 #1", "the hook stops it already")
    ]
    cause = {"checkout": str(lem), "name": "scan of 2026-12-07 #1"}
    sessions = [(lem, coupon), (lem, refund)]
    done = mac.end(
        run_of(
            finding(lem, sessions, filed=cause),
            finding(
                lem,
                sessions,
                filed=cause,
                new_fact="the hook is off in a worktree of another clone",
            ),
        ),
        SCAN,
    )
    assert [one.names for one in done.filed] == [("scan of 2026-12-08 #1",)]
    kept, filed = findings_of(mac)
    assert kept.why is not None
    assert "refuted (the hook stops it already)" in kept.why
    record = days.read(days.path_of(lem / places.STATE, "scan", SCAN.date()), "scan")
    assert record is not None
    assert record.proposals[0].body.endswith(
        "New since scan of 2026-12-07 #1 was refuted: the hook is off in a worktree of "
        "another clone"
    )
    assert filed.proposal == "scan of 2026-12-08 #1"


def test_a_refuted_causes_new_fact_seen_in_one_task_is_held_until_it_comes_back(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", dt.datetime(2026, 12, 6, 10, tzinfo=dt.UTC))
    export = mac.session(
        lem, "export-order", dt.datetime(2026, 12, 6, 11, tzinfo=dt.UTC)
    )
    mac.begin(FIRST)
    mac.end(run_of(finding(lem, [(lem, gift), (lem, export)])), FIRST)
    judge(
        lem / places.STATE,
        [{"proposal": "scan of 2026-12-07 #1", "refuted": "the hook stops it already"}],
        today=FIRST.date(),
    )
    mac.tell(FIRST)
    cause = {"checkout": str(lem), "name": "scan of 2026-12-07 #1"}
    fact = "the hook is off in a worktree of another clone"
    coupon = mac.session(lem, "coupon", AT)
    mac.begin(SCAN)
    done = mac.end(
        run_of(
            finding(lem, [(lem, coupon)], filed=cause, new_fact=fact),
            finding(lem, [(lem, coupon)], filed=cause),
        ),
        SCAN,
    )
    assert done.filed == ()
    once, refuted = findings_of(mac)
    assert (once.named, once.why) == (
        "scan of 2026-12-07 #1",
        "seen in one task of one repository",
    )
    assert refuted.why is not None
    assert "and no new fact" in refuted.why
    mac.tell(SCAN)
    refund = mac.session(lem, "refund", LATE)
    claim = mac.begin(NEXT, session="S-NEXT")
    assert [one.name for one in claim.held] == ["scan 2026-12-08 #1"]
    done = mac.end(
        run_of(
            finding(
                lem,
                [(lem, refund)],
                filed=cause,
                new_fact=fact,
                same_as=["scan 2026-12-08 #1"],
            )
        ),
        NEXT,
    )
    assert [one.names for one in done.filed] == [("scan of 2026-12-09 #1",)]
    filed = findings_of(mac, NEXT.date())[0]
    assert (filed.counted, [one.task for one in filed.sessions]) == (
        2,
        ["refund", "coupon"],
    )


@pytest.mark.parametrize("names_the_cause", [True, False])
def test_a_finding_that_names_a_held_finding_takes_its_refuted_cause_and_new_fact(
    tmp_path: Path, *, names_the_cause: bool
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", dt.datetime(2026, 12, 6, 10, tzinfo=dt.UTC))
    export = mac.session(
        lem, "export-order", dt.datetime(2026, 12, 6, 11, tzinfo=dt.UTC)
    )
    mac.begin(FIRST)
    mac.end(run_of(finding(lem, [(lem, gift), (lem, export)])), FIRST)
    judge(
        lem / places.STATE,
        [{"proposal": "scan of 2026-12-07 #1", "refuted": "the hook stops it already"}],
        today=FIRST.date(),
    )
    mac.tell(FIRST)
    cause = {"checkout": str(lem), "name": "scan of 2026-12-07 #1"}
    fact = "the hook is off in a worktree of another clone"
    coupon = mac.session(lem, "coupon", AT)
    mac.begin(SCAN)
    mac.end(run_of(finding(lem, [(lem, coupon)], filed=cause, new_fact=fact)), SCAN)
    mac.tell(SCAN)
    refund = mac.session(lem, "refund", LATE)
    claim = mac.begin(NEXT, session="S-NEXT")
    held = msgspec.to_builtins(claim.held[0].refuted)
    assert held == {**cause, "fact": fact}
    done = mac.end(
        run_of(
            finding(
                lem,
                [(lem, refund)],
                same_as=["scan 2026-12-08 #1"],
                filed=cause if names_the_cause else None,
            )
        ),
        NEXT,
    )
    assert [one.names for one in done.filed] == [("scan of 2026-12-09 #1",)]
    record = days.read(days.path_of(lem / places.STATE, "scan", NEXT.date()), "scan")
    assert record is not None
    assert record.proposals[0].body.endswith(
        f"New since scan of 2026-12-07 #1 was refuted: {fact}"
    )


def test_lems_own_cause_goes_to_the_one_copy_where_its_tasks_run(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    copy = lem_copy(mac)
    mybaze = mac.checkout("mybaze")
    gift = mac.session(copy, "gift-note", AT)
    refund = mac.session(mybaze, "refund-total", AT)
    mac.begin(SCAN)
    done = mac.end(run_of(finding("lem", [(copy, gift), (mybaze, refund)])), SCAN)
    assert [(one.checkout, one.names) for one in done.filed] == [
        (str(copy), ("scan of 2026-12-08 #1",))
    ]


def test_a_copy_of_lem_where_no_task_runs_takes_no_proposal_of_lems_cause(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    copy = lem_copy(mac)
    spare = lem_copy(mac, "lem-spare", runs_tasks=False)
    mybaze = mac.checkout("mybaze")
    gift = mac.session(copy, "gift-note", AT)
    refund = mac.session(mybaze, "refund-total", AT)
    mac.begin(SCAN)
    done = mac.end(run_of(finding("lem", [(copy, gift), (mybaze, refund)])), SCAN)
    assert [(one.checkout, one.names) for one in done.filed] == [
        (str(copy), ("scan of 2026-12-08 #1",))
    ]
    assert not (spare / places.STATE / "scans").exists()


def test_lems_own_cause_with_no_copy_stays_in_the_report_with_an_issue_link(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    gift = mac.session(lem, "gift-note", AT)
    refund = mac.session(mybaze, "refund-total", AT)
    mac.begin(SCAN)
    done = mac.end(run_of(finding("lem", [(lem, gift), (mybaze, refund)])), SCAN)
    assert done.filed == ()
    kept = findings_of(mac)[0]
    assert (
        kept.why == "its cause is in Lem, and no checkout of this Mac runs Lem's tasks"
    )
    assert kept.link is not None
    address = urlsplit(kept.link)
    assert (address.netloc, address.path) == ("github.com", "/pySilver/lem/issues/new")
    query = parse_qs(address.query)
    assert query["title"] == ["Fix: the checks ran from the main checkout"]
    assert "A builder of each task" in query["body"][0]
    assert str(tmp_path) not in kept.link
    report = (tmp_path / done.report).read_text(encoding="utf-8")
    assert kept.link in report


def test_lems_own_cause_with_two_copies_names_both_and_files_nothing(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    one = lem_copy(mac, "lem")
    two = lem_copy(mac, "lem-clone")
    gift = mac.session(one, "gift-note", AT)
    refund = mac.session(two, "refund-total", AT)
    mac.begin(SCAN)
    done = mac.end(run_of(finding("lem", [(one, gift), (two, refund)])), SCAN)
    assert done.filed == ()
    why = findings_of(mac)[0].why
    assert why is not None
    assert str(one) in why
    assert str(two) in why


def test_an_end_again_finishes_its_run_and_an_ended_run_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", AT)
    export = mac.session(lem, "export-order", AT)
    mac.begin(SCAN)
    real = adding.added

    def cut(*_: object) -> adding.Added:
        raise OSError("the disk is full")

    monkeypatch.setattr(adding, "added", cut)
    with pytest.raises(OSError, match="the disk is full"):
        mac.end(run_of(finding(lem, [(lem, gift), (lem, export)])), SCAN)
    monkeypatch.setattr(adding, "added", real)
    done = mac.end(run_of(finding(lem, [(lem, gift)], "a slow test")), SCAN)
    assert [one.names for one in done.filed] == [("scan of 2026-12-08 #1",)]
    assert scans_of(lem) == ["Fix: the checks ran from the main checkout"]
    assert [one.cause for one in findings_of(mac)] == [
        "the checks ran from the main checkout"
    ]
    with pytest.raises(Refusal) as again:
        mac.end(run_of(), LATE)
    assert again.value.code == "scan-ended"
