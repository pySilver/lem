"""A Mac for the scan's cases: Lem's home folder with the machine's list, checkouts with Lem set up
and their task sessions, the terminal the scan's session runs in, and the scan's four verbs as
the stage runs them: `begin`, `end`, `review` and `tell`.

Each checkout is a folder of the test's own; a task session is one line of its task's
`sessions.jsonl` and its transcript, whose file changed at the moment the case gives.
"""

import datetime as dt
import os
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import msgspec

from fakes.plannotator import FakePlannotator
from fakes.records import record
from fakes.terminal import FakeTerminal
from lem.addons.scan import beginning, claims, ending, home_due, telling
from lem.addons.scan.given import EndGiven
from lem.board import workspaces
from lem.ports.terminal import Pane
from lem.records.sessions import SessionLine
from lem.store import places, tasks
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.scan_claim import Claim

# The scan of 2026-12-07 03:00 UTC, the one of 2026-12-08 03:00 UTC, and moments between.
FIRST = dt.datetime(2026, 12, 7, 3, 0, tzinfo=dt.UTC)
SCAN = dt.datetime(2026, 12, 8, 3, 0, tzinfo=dt.UTC)
SECOND = dt.datetime(2026, 12, 8, 3, 5, tzinfo=dt.UTC)
CLOSED = dt.datetime(2026, 12, 8, 3, 10, tzinfo=dt.UTC)
LATER = dt.datetime(2026, 12, 8, 3, 20, tzinfo=dt.UTC)
NEXT = dt.datetime(2026, 12, 9, 3, 0, tzinfo=dt.UTC)
# The program of the scan's main pane while its agent runs.
AGENT = ("/usr/local/bin/claude", "/lem scan")
JOB = "S-SCAN"


@dataclass
class Mac:
    """Lem's home folder, the checkouts of the test, the terminal and the owner's Inbox."""

    root: Path
    terminal: FakeTerminal = field(default_factory=FakeTerminal)
    inbox: FakePlannotator = field(default_factory=FakePlannotator)

    @property
    def home(self) -> Path:
        """Lem's home folder."""
        return self.root / "config" / "lem"

    @property
    def folder(self) -> Path:
        """The scan's folder in Lem's home folder."""
        return claims.folder_of(self.home)

    def checkout(self, name: str, *, listed: bool = True) -> Path:
        """A checkout with Lem set up, on the machine's list unless `listed` is false."""
        path = self.root / name
        workspace(path)
        if listed:
            workspaces.changed(self.home, str(path), add=True)
        return path

    def session(
        self, checkout: Path, task: str, moment: dt.datetime, name: str | None = None
    ) -> str:
        """A task session of `checkout` for `task`, whose transcript changed at `moment`; its
        transcript's path."""
        transcript = self.root / "transcripts" / f"{name or task}.jsonl"
        transcript.parent.mkdir(parents=True, exist_ok=True)
        transcript.write_text('{"type": "user", "message": {"content": "hi"}}\n')
        os.utime(transcript, (moment.timestamp(), moment.timestamp()))
        self.logged(checkout, task, transcript)
        return str(transcript)

    def logged(self, checkout: Path, task: str, transcript: Path) -> None:
        """One more line of `task`'s sessions file for `transcript`."""
        state = places.state_of(checkout)
        folder = state / "tasks" / task
        if not (folder / "task.json").is_file():
            tasks.create(state, record(task))
        line = SessionLine(
            at=FIRST,
            source="startup",
            claude=f"claude-{transcript.stem}",
            transcript=str(transcript),
            task=task,
        )
        with (folder / "sessions.jsonl").open("ab") as stream:
            stream.write(msgspec.json.encode(line) + b"\n")

    def caller(self, session: str = JOB, ground: tuple[str, ...] = AGENT) -> None:
        """The scan's agterm session, an agent in its main pane, runs the command."""
        self.terminal.panes[session] = Pane(id=session, name="scan")
        self.terminal.grounds[session] = ground
        self.terminal.caller = session

    def begin(self, now: dt.datetime, session: str = JOB) -> Claim:
        """`lem scan begin` in the session `session`."""
        self.caller(session)
        return beginning.begun(self.home, self.terminal, now)

    def end(self, given: dict[str, Any], now: dt.datetime) -> ending.Ended:
        """`lem scan end` of the caller's run with the findings `given`."""
        run = msgspec.convert(given, EndGiven)
        return ending.ended(self.home, self.terminal.caller, lambda: run, now)

    def review(self, now: dt.datetime) -> home_due.Reviewed:
        """`lem scan review` of the caller's run."""
        return home_due.reviewed(
            self.home, self.terminal.caller, now.date(), inbox=self.inbox
        )

    def tell(self, now: dt.datetime, explainer: str | None = None) -> telling.Telling:
        """`lem scan tell` of the caller's run, with the explainer page `explainer`."""
        return telling.told_runs(
            self.home, self.terminal.caller, lambda: self.inbox, now, explainer
        )

    def closed(self, session: str = JOB) -> None:
        """The scan's session closes: agterm lists it no more."""
        del self.terminal.panes[session]
        self.terminal.grounds.pop(session, None)
        self.terminal.caller = None


def finding(
    owner: Path | str,
    sessions: list[tuple[Path, str]],
    cause: str = "the checks ran from the main checkout",
    **more: object,
) -> dict[str, Any]:
    """One finding of a run, its cause owned by `owner`, seen in `sessions`."""
    return {
        "cause": cause,
        "area": "checks",
        "move": f"Fix: {cause}",
        "body": f"A builder of each task: {cause}.",
        "where": "AGENTS.md",
        "owner": str(owner),
        "sessions": [
            {"checkout": str(checkout), "transcript": transcript}
            for checkout, transcript in sessions
        ],
        **more,
    }


def run_of(*findings: dict[str, Any], **more: object) -> dict[str, Any]:
    """A run of the scan with `findings`."""
    return {
        "read": "narrow searches of each transcript",
        "findings": list(findings),
        **more,
    }


def checkout_of(claim: Claim, path: Path) -> dict[str, Any]:
    """What `begin` printed of the checkout at `path`."""
    found = next(one for one in claim.checkouts if one.path == str(path))
    return msgspec.to_builtins(found)
