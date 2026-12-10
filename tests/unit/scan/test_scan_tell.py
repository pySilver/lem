"""`lem scan tell`: the reviewer's verdicts into the report, and the owner's one Inbox message for
each run whose proposals all have a verdict, listing each repository and its proposals; a lost
reply goes again under the same key, and the claim ends (the plan of 2026-12-08, task 2;
criterion 4)."""

import datetime as dt
import shutil
from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.addons.proposals import days
from lem.addons.scan import claims, history
from lem.kernel.errors import Refusal
from lem.store import places
from unit.addons.flow.runs import judge
from unit.scan.world import NEXT, SCAN, Mac, finding, run_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent

AT = dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC)
TOLD = dt.datetime(2026, 12, 8, 3, 30, tzinfo=dt.UTC)
JUDGED = dt.date(2026, 12, 8)


@dataclass
class LostReply(FakePlannotator):
    """An Inbox that takes the first send and loses its reply."""

    lost: bool = True

    def send(self, message: Message) -> Sent:
        sent = super().send(message)
        if self.lost:
            self.lost = False
            raise Refusal(
                "plannotator-inbox", "the owner's Inbox did not answer", "wait"
            )
        return sent


def two_repositories(mac: Mac) -> tuple[Path, Path]:
    """A run that files one proposal in each of two repositories, and one finding it keeps."""
    lem = mac.checkout("lem")
    mybaze = mac.checkout("mybaze")
    gift = mac.session(lem, "gift-note", AT)
    export = mac.session(lem, "export-order", AT)
    refund = mac.session(mybaze, "refund-total", AT)
    mac.begin(SCAN)
    mac.end(
        run_of(
            finding(lem, [(lem, gift), (lem, export)], "a stage reads a missing file"),
            finding(mybaze, [(lem, gift), (mybaze, refund)]),
            finding(lem, [(lem, export)], "a slow test"),
        ),
        SCAN,
    )
    return lem, mybaze


def judged(lem: Path, mybaze: Path) -> None:
    """The reviewer of each repository: lem's proposal refuted, mybaze's passed."""
    judge(
        lem / places.STATE,
        [
            {
                "proposal": "scan of 2026-12-08 #1",
                "refuted": "the stage names it already",
            }
        ],
        today=JUDGED,
    )
    judge(
        mybaze / places.STATE,
        [{"proposal": "scan of 2026-12-08 #1", "passed": "checks"}],
        {"checks": "The checks run in the worktree"},
        today=JUDGED,
    )


def test_the_owner_gets_one_message_with_each_repository_and_its_proposals(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem, mybaze = two_repositories(mac)
    judged(lem, mybaze)
    told = mac.tell(TOLD)
    assert len(mac.inbox.messages) == 1
    message = mac.inbox.messages[0][1]
    assert message.idempotency_key == "lem-told-scan-20261208T030000Z"
    assert "2 proposals" in message.body
    attached = mac.folder / "told" / "20261208T030000Z.md"
    assert message.attachments == (str(attached),)
    text = attached.read_text(encoding="utf-8")
    assert f"Repository: `{lem}`" in text
    assert f"Repository: `{mybaze}`" in text
    assert text.count("## scan of 2026-12-08 #1") == 2
    assert "the stage names it already" in text
    assert "the-checks-run-in-the-worktree.md" in text
    assert "a slow test" not in text
    assert attached.with_suffix(".json").is_file()
    assert [one.replayed for one in told.sent] == [False]
    assert claims.read(mac.folder) is None
    report = (mac.folder / "2026-12-08.md").read_text(encoding="utf-8")
    assert "refuted, the stage names it already" in report
    assert "passed, item .lem/state/backlog/the-checks-run-in-the-worktree.md" in report
    mac.begin(NEXT, session="S-NEXT")
    mac.end(run_of(), NEXT)
    mac.tell(NEXT)
    assert len(mac.inbox.messages) == 1


def test_a_run_with_a_proposal_that_waits_sends_nothing_until_its_verdict(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    lem, mybaze = two_repositories(mac)
    told = mac.tell(TOLD)
    assert mac.inbox.messages == []
    assert [one.why for one in told.held] == [
        "no verdict yet on scan of 2026-12-08 #1, scan of 2026-12-08 #1"
    ]
    assert claims.read(mac.folder) is None
    judged(lem, mybaze)
    mac.begin(NEXT, session="S-NEXT")
    mac.end(run_of(), NEXT)
    later = mac.tell(NEXT)
    assert [one.run for one in later.sent] == [SCAN]
    assert len(mac.inbox.messages) == 1


def test_a_lost_reply_goes_again_with_the_same_file_and_key(tmp_path: Path) -> None:
    mac = Mac(tmp_path, inbox=LostReply())
    lem, mybaze = two_repositories(mac)
    judged(lem, mybaze)
    with pytest.raises(Refusal) as unsent:
        mac.tell(TOLD)
    assert unsent.value.code == "told-unsent"
    attached = mac.folder / "told" / "20261208T030000Z.md"
    first = attached.read_bytes()
    assert not attached.with_suffix(".json").exists()
    assert claims.read(mac.folder) is None
    mac.begin(NEXT, session="S-NEXT")
    mac.end(run_of(), NEXT)
    again = mac.tell(NEXT)
    assert [one.replayed for one in again.sent] == [True]
    assert attached.read_bytes() == first
    assert len(mac.inbox.messages) == 1


def test_a_run_with_no_proposal_sends_nothing(tmp_path: Path) -> None:
    mac = Mac(tmp_path, inbox=FakePlannotator(inbox_runs=False))
    lem = mac.checkout("lem")
    gift = mac.session(lem, "gift-note", AT)
    mac.begin(SCAN)
    mac.end(run_of(finding(lem, [(lem, gift)], "a slow test")), SCAN)
    told = mac.tell(TOLD)
    assert (told.sent, told.held, told.failed) == ((), (), ())
    record = history.read(history.path_of(mac.folder, SCAN.date()))
    assert record is not None
    assert record.runs[0].verdicts == ()


def test_the_file_names_a_repository_the_scan_could_not_read_with_no_proposal(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    mac.checkout("alpha")
    beta = mac.checkout("beta")
    gamma = mac.checkout("gamma")
    shutil.rmtree(beta)
    refund = mac.session(gamma, "refund-total", AT)
    export = mac.session(gamma, "export-order", AT)
    mac.begin(SCAN)
    mac.end(run_of(finding(gamma, [(gamma, refund), (gamma, export)])), SCAN)
    judge(
        gamma / places.STATE,
        [{"proposal": "scan of 2026-12-08 #1", "passed": "checks"}],
        {"checks": "The checks run in the worktree"},
        today=JUDGED,
    )
    told = mac.tell(TOLD)
    assert [one.run for one in told.sent] == [SCAN]
    text = (mac.folder / "told" / "20261208T030000Z.md").read_text(encoding="utf-8")
    assert f"- `{beta}`: its folder is gone." in text
    assert text.index(f"`{beta}`") < text.index("## scan of 2026-12-08 #1")


def test_a_run_with_no_proposal_and_a_repository_it_could_not_read_sends_nothing(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path, inbox=FakePlannotator(inbox_runs=False))
    mac.checkout("alpha")
    shutil.rmtree(mac.checkout("beta"))
    mac.begin(SCAN)
    mac.end(run_of(), SCAN)
    told = mac.tell(TOLD)
    assert (told.sent, told.held, told.failed) == ((), (), ())
    assert not (mac.folder / "told").exists()


def test_a_run_whose_repository_went_away_goes_with_why(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    lem, mybaze = two_repositories(mac)
    judge(
        lem / places.STATE,
        [{"proposal": "scan of 2026-12-08 #1", "refuted": "the stage names it"}],
        today=JUDGED,
    )
    shutil.rmtree(mybaze)
    told = mac.tell(TOLD)
    assert [one.run for one in told.sent] == [SCAN]
    assert told.held == ()
    text = (mac.folder / "told" / "20261208T030000Z.md").read_text(encoding="utf-8")
    assert "the stage names it" in text
    assert f"Repository: `{mybaze}`; not read: its folder is gone." in text


def test_a_repository_whose_record_does_not_read_goes_with_why(tmp_path: Path) -> None:
    mac = Mac(tmp_path)
    lem, mybaze = two_repositories(mac)
    judged(lem, mybaze)
    path = days.path_of(mybaze / places.STATE, "scan", SCAN.date())
    record = days.read(path, "scan")
    assert record is not None
    lost = msgspec.structs.replace(record, proposals=())
    path.write_bytes(msgspec.json.encode(lost))
    told = mac.tell(TOLD)
    assert [one.run for one in told.sent] == [SCAN]
    text = (mac.folder / "told" / "20261208T030000Z.md").read_text(encoding="utf-8")
    assert f"Repository: `{mybaze}`; not read: " in text
    assert "its runs do not add up to its proposals" in text
    assert "or why its repository does not read." in text
    assert "or why its repository does not read," in mac.inbox.messages[0][1].body
