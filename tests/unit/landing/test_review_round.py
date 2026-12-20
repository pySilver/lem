"""`lem land round`: a review round reads as revmux ended it, in the hidden overlay of the task's
session and as before (`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, criteria 4 and 6).
A round misread as one with no findings gives a green pull request with no review.

Each case runs the command in this process. A stand-in for agterm's overlay answers its open as
the case says, and starts the runner the command gives it as a process of its own, with an
environment whose `PATH` finds no revmux, as agterm's overlay has (`probe-overlay.md` of the
task, part 4). A stand-in revmux records each call, prints a line of findings, and exits as the
case says: it reaches the overlay's runner only through the environment the command sends it.
"""

import json
import os
import subprocess
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Protocol

import pytest

from lem.app.landing import round_run, round_wait
from lem.cli import lazy
from lem.ports.terminal_programs import Open, Opened, OpenRefused, OpenUnanswered

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    class Bind(Protocol):
        """The case's overlay: its answer, and whether it starts the runner."""

        def __call__(self, answer: Open, *, starts: bool) -> Overlay: ...


SLUG = "gift-note"
RUN = "01-initial"
SESSION = "S-GIFT-NOTE"
# A PATH that finds no revmux, as the overlay's own: no case reaches the machine's revmux.
BARE_PATH = "/usr/bin:/bin"
FINDINGS = "the round's findings"
EXECUTABLE = 0o755
# How long a case waits for a runner it started itself, in seconds: a machine under load.
RUNNER_LIMIT = 60.0
# A narrow display can cut --here out of ps. Match the parent to the process the
# overlay started before we end it without a result.
REVMUX = """#!/bin/sh
echo "$*" >> {calls}
echo "{findings}"
echo "LEM_REVIEW=$LEM_REVIEW LEM_TASK=$LEM_TASK" >&2
if [ "$STANDIN_EXIT" = kill ]; then
  read -r runner < "{runner}" || exit 2
  [ "$PPID" = "$runner" ] || exit 2
  kill -KILL "$runner" || exit 2
  exit 0
fi
exit "$STANDIN_EXIT"
"""


@dataclass
class Overlay:
    """agterm's overlay on the task's session: it answers each open with `answer`, and starts
    the runner it is given only when `starts`."""

    answer: Open
    starts: bool
    screen: Path
    asked: list[tuple[tuple[str, ...], str]] = field(default_factory=list)
    started: list[subprocess.Popen[bytes]] = field(default_factory=list)

    def run_hidden(self, session: str, program: tuple[str, ...], cwd: str) -> Open:
        """The open of `program` in the overlay of `session`."""
        assert session == SESSION, session
        self.asked.append((program, cwd))
        if self.starts:
            self.start(program, cwd)
        return self.answer

    def start(self, program: tuple[str, ...], cwd: str) -> None:
        """Start `program` as agterm does: the overlay's own environment, its screen a file."""
        environ = {
            name: value
            for name, value in os.environ.items()
            if not name.startswith("STANDIN_")
        }
        environ["PATH"] = BARE_PATH
        with self.screen.open("ab") as screen:
            runner = subprocess.Popen(
                program,
                cwd=cwd,
                env=environ,
                stdin=subprocess.DEVNULL,
                stdout=screen,
                stderr=screen,
            )
            self.started.append(runner)
            # The runner waits for the command's environment until this open returns.
            self.screen.with_name("runner.pid").write_text(f"{runner.pid}\n")

    def ended(self) -> None:
        """Wait for each runner it started; kill one that outlives the limit."""
        for process in self.started:
            try:
                process.wait(timeout=RUNNER_LIMIT)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


@dataclass(frozen=True)
class Files:
    """The round's place: the worktree, revmux's folder of rounds, its output and its log, and
    the stand-in's record of its calls."""

    root: Path

    @property
    def reviews(self) -> Path:
        return self.root / "reviews"

    @property
    def output(self) -> Path:
        return self.reviews / "output-1.json"

    @property
    def log(self) -> Path:
        return self.reviews / "output-1.log"

    @property
    def exit(self) -> Path:
        return self.reviews / "output-1.json.exit"

    @property
    def calls(self) -> Path:
        return self.root / "calls"

    def revmux_calls(self) -> list[str]:
        """Each call of the stand-in revmux, its words on one line."""
        if not self.calls.exists():
            return []
        return self.calls.read_text(encoding="utf-8").splitlines()


@pytest.fixture
def files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Files:
    """A round's place, the stand-in revmux first on the command's PATH, the task's session in
    `AGTERM_SESSION_ID`, and a look for the round's end every 0.05 s."""
    place = Files(tmp_path)
    place.reviews.mkdir()
    folder = tmp_path / "bin"
    folder.mkdir()
    revmux = folder / "revmux"
    revmux.write_text(
        REVMUX.format(
            calls=place.calls, findings=FINDINGS, runner=tmp_path / "runner.pid"
        ),
        encoding="utf-8",
    )
    revmux.chmod(EXECUTABLE)
    monkeypatch.setenv("PATH", f"{folder}:{BARE_PATH}")
    monkeypatch.setenv("AGTERM_SESSION_ID", SESSION)
    monkeypatch.setenv("LEM_TASK", SLUG)
    monkeypatch.delenv("LEM_REVIEW", raising=False)
    monkeypatch.setenv("STANDIN_EXIT", "1")
    monkeypatch.setattr(round_wait, "LOOK", 0.05)
    return place


@pytest.fixture
def bind(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Bind]:
    """Bind the command's terminal to an overlay that answers as the case says; each runner it
    started has ended after the case."""
    made: list[Overlay] = []

    def bound(answer: Open, *, starts: bool) -> Overlay:
        overlay = Overlay(answer=answer, starts=starts, screen=tmp_path / "screen")
        made.append(overlay)
        monkeypatch.setattr(round_run, "programs_of", lambda *_given: overlay)
        return overlay

    yield bound
    for overlay in made:
        overlay.ended()


def called(capsys: pytest.CaptureFixture[str], place: Files) -> dict[str, Any]:
    """`lem land round` of `01-initial` of `gift-note` in this process: its envelope and its
    exit code."""
    code = lazy.main(
        [
            "land",
            "round",
            SLUG,
            "--run",
            RUN,
            "--profile",
            "focused",
            "--workdir",
            str(place.root),
            "--tasks-dir",
            str(place.reviews),
            "--output",
            str(place.output),
            "--log",
            str(place.log),
        ]
    )
    said = capsys.readouterr()
    assert said.out, (code, said.err)
    return {**json.loads(said.out), "code": code}


@dataclass(frozen=True)
class Ending:
    """How revmux ends a round in the overlay, and how the command must read it: its exit code,
    and the result's `exit` and `failed`."""

    revmux: str
    found: bool
    code: int
    exit: int | None
    failed: bool


ENDINGS = {
    "no findings": Ending(revmux="0", found=True, code=0, exit=0, failed=False),
    "findings": Ending(revmux="1", found=True, code=0, exit=1, failed=False),
    "revmux fails": Ending(revmux="2", found=True, code=1, exit=2, failed=True),
    "the runner ends with no end written": Ending(
        revmux="kill", found=True, code=1, exit=None, failed=True
    ),
    "no revmux": Ending(revmux="0", found=False, code=1, exit=127, failed=True),
}


@pytest.mark.parametrize("ending", ENDINGS.values(), ids=ENDINGS.keys())
def test_a_round_in_the_overlay_reads_as_revmux_ended_it(
    ending: Ending,
    files: Files,
    bind: Bind,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("STANDIN_EXIT", ending.revmux)
    if not ending.found:
        monkeypatch.setenv("PATH", BARE_PATH)
    overlay = bind(Opened(), starts=True)
    said = called(capsys, files)
    result = said["result"]
    assert (said["code"], result.get("exit"), result["failed"]) == (
        ending.code,
        ending.exit,
        ending.failed,
    ), said
    refusal = said.get("refusal") or {}
    assert refusal.get("code") == ("round-failed" if ending.failed else None), said
    if not ending.found:
        assert (overlay.asked, files.revmux_calls()) == ([], []), said
        return
    assert result["ran"] == "overlay", said
    assert len(files.revmux_calls()) == 1, files.revmux_calls()
    if not ending.failed:
        assert files.output.read_text(encoding="utf-8").strip() == FINDINGS


@dataclass(frozen=True)
class Answer:
    """agterm's answer to the open of the round's overlay, whether the runner starts, and how
    the round ran."""

    open: Open
    starts: bool
    ran: str
    failed: bool


ANSWERS = {
    "refused": Answer(
        open=OpenRefused(why="the session shows a page"),
        starts=False,
        ran="background",
        failed=False,
    ),
    "opened, the hide failed": Answer(
        open=Opened(shown="the hide timed out"),
        starts=True,
        ran="overlay",
        failed=False,
    ),
    "unanswered, the runner started": Answer(
        open=OpenUnanswered(why="no answer in 30 s"),
        starts=True,
        ran="overlay",
        failed=False,
    ),
    "unanswered, the runner never started": Answer(
        open=OpenUnanswered(why="no answer in 30 s"),
        starts=False,
        ran="overlay",
        failed=True,
    ),
}


@pytest.mark.parametrize("answer", ANSWERS.values(), ids=ANSWERS.keys())
def test_only_a_refused_overlay_runs_the_round_as_before_and_never_twice(
    answer: Answer,
    files: Files,
    bind: Bind,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A runner that never starts is waited for 1 s here, not 30. A runner that starts keeps the
    # command's own limit: under the unit level's workers its claim can take more than 1 s.
    if not answer.starts:
        monkeypatch.setattr(round_wait, "START", 1.0)
    overlay = bind(answer.open, starts=answer.starts)
    said = called(capsys, files)
    result = said["result"]
    assert (result["ran"], result["failed"], said["code"]) == (
        answer.ran,
        answer.failed,
        1 if answer.failed else 0,
    ), said
    no_bar = result.get("no_bar")
    shown = result.get("shown")
    if isinstance(answer.open, OpenRefused):
        # The whole line criterion 6 quotes, then agterm's words: not only agterm's words.
        assert no_bar == (
            f"the row showed no bar: agterm did not open the round's overlay: {answer.open.why}"
        ), said
    else:
        assert no_bar is None, said
    if isinstance(answer.open, Opened) and answer.open.shown is not None:
        assert shown is not None and answer.open.shown in shown, said
    else:
        assert shown is None, said
    if not answer.failed:
        assert (result["exit"], len(files.revmux_calls())) == (1, 1), said
        assert f"LEM_REVIEW=1 LEM_TASK={SLUG}" in files.log.read_text().splitlines()
        return
    # The runner agterm starts after the limit finds its attempt taken and ends: no revmux, and
    # no file of the round.
    assert "exit" not in result, said
    program, cwd = overlay.asked[0]
    overlay.start(program, cwd)
    overlay.ended()
    assert files.revmux_calls() == []
    assert [path.exists() for path in (files.output, files.log, files.exit)] == [
        False,
        False,
        False,
    ]
