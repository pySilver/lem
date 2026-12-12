"""`lem scan begin`: the claim of a scan reads the transcript of a task shaped here only within
its shape, and Lem 0.4.29 still reads that claim (AGENTS.md, the two-release rule)."""

import datetime as dt
from typing import TYPE_CHECKING

import msgspec

from lem.addons.scan import claims
from lem.records.scan_reads import Transcript
from lem.records.sessions import SessionLine
from lem.store import places
from unit.scan.world import SCAN, Mac

if TYPE_CHECKING:
    from pathlib import Path


class TranscriptOf0429(msgspec.Struct, frozen=True, kw_only=True):
    """`Transcript` of `records/scan_reads.py` as Lem 0.4.29 reads it (v0.4.29)."""

    path: str
    task: str
    claude: str


def test_a_here_transcript_is_read_within_its_shape_and_lem_0_4_29_reads_the_claim(
    tmp_path: Path,
) -> None:
    """The owner's own session that shaped gift-note here is read from the here open to the
    close of his session, and Lem 0.4.29 reads each of its keys in the claim this release
    writes; a transcript of 0.4.29's form reads here, with no window (AGENTS.md, the
    two-release rule)."""
    mac = Mac(tmp_path)
    lem = mac.checkout("lem")
    path = mac.session(lem, "gift-note", dt.datetime(2026, 12, 7, 10, tzinfo=dt.UTC))
    folder = places.state_of(lem) / "tasks" / "gift-note"
    mine = SessionLine(
        at=dt.datetime(2026, 12, 7, 9, tzinfo=dt.UTC),
        source="startup",
        claude="claude-mine",
        transcript=path,
        pane="S-MINE",
        task="gift-note",
    )
    (folder / "sessions.jsonl").write_bytes(msgspec.json.encode(mine) + b"\n")
    (folder / "session-acts.jsonl").write_bytes(
        b'\n{"kind":"open","at":"2026-12-07T09:00:00Z","session":"S-MINE",'
        b'"name":"main","phase":"shape","why":"here","workspace":"W-1",'
        b'"pane":"right"}\n'
        b'\n{"kind":"close","at":"2026-12-07T09:30:00Z","session":"S-MINE",'
        b'"why":"ended"}\n'
    )
    mac.begin(SCAN)
    written = msgspec.json.decode((mac.folder / claims.CLAIM).read_bytes())
    lem_read = next(one for one in written["checkouts"] if one["path"] == str(lem))
    [entry] = lem_read["transcripts"]
    assert (entry.get("since"), entry.get("until")) == (
        "2026-12-07T09:00:00Z",
        "2026-12-07T09:30:00Z",
    )
    old = msgspec.convert(entry, TranscriptOf0429)
    assert old == TranscriptOf0429(path=path, task="gift-note", claude="claude-mine")
    read = msgspec.convert(msgspec.to_builtins(old), Transcript)
    assert (read.path, read.task, read.claude) == (path, "gift-note", "claude-mine")
    assert msgspec.to_builtins(read) == msgspec.to_builtins(old)
