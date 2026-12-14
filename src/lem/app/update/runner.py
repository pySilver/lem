"""The steps of the update of Lem, run one at a time in their order, each step's state written into
the record (`record.py`) as it starts and as it ends
(`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`, task 2; criteria 4
and 5).

A step runs in its folder (a project's for a project's install, else the home folder), with no
input, its output kept to its last lines. The brew step runs with `HOMEBREW_NO_INSTALL_CLEANUP=1`,
so the old keg that the running `lem update` and each live task session read their files from
stays until the owner's next `brew cleanup`; each `claude` step runs with `CLAUDECODE` taken out of
its environment. The update stops at the first step that exits non-zero, and at the first that
exits 0 while its install is not at the target after it (`after.py`); the steps after it are
`not run`. The mark of a half-done update of Codex is written before the first Codex step runs,
and removed when Codex lists Lem at the target after `codex plugin add lem@lem`.
"""

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.update import after, codex_facts
from lem.app.update.record import Ran, Run, ran_of, written
from lem.kernel import fence

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from lem.model.update.plan import Plan
    from lem.model.update.steps import Step

# How long one step may take, in seconds. A guess: Homebrew builds Lem's formula with uv, which
# took minutes on the owner's Mac; a step that hangs past it fails.
WAIT = 1800
# How many of a step's last lines of output the record keeps. A guess: an error's own words and
# the line before them.
TAIL = 20
BREW = (("HOMEBREW_NO_INSTALL_CLEANUP", "1"),)
DROPPED = frozenset(("CLAUDECODE",))


class Ended(msgspec.Struct, frozen=True, kw_only=True):
    """How a step's command ended: its exit (None when it did not run to an end) and its last
    lines of output."""

    exit: int | None
    said: tuple[str, ...]


def env_of(step: Step, environ: Mapping[str, str]) -> dict[str, str]:
    """The environment of `step`'s command: with no `CLAUDECODE` for `claude`, and with no
    clean-up for `brew`."""
    program = step.argv[0]
    dropped = DROPPED if program == "claude" else frozenset()
    found = {name: setting for name, setting in environ.items() if name not in dropped}
    return found | dict(BREW) if program == "brew" else found


def executed(step: Step, environ: Mapping[str, str]) -> Ended:
    """Run `step`'s command in its folder to its end."""
    name = step.argv[0]
    program = shutil.which(name, path=environ.get("PATH", ""))
    if program is None:
        return Ended(exit=None, said=(f"there is no {name} on the PATH",))
    folder = Path(step.folder or environ.get("HOME") or Path.home())
    fence.inside_test_root(folder)
    try:
        ran = subprocess.run(
            (program, *step.argv[1:]),
            cwd=folder,
            env=env_of(step, environ),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=WAIT,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return Ended(exit=None, said=(f"it did not end in {WAIT} s",))
    except OSError as error:
        return Ended(exit=None, said=(str(error),))
    lines = ran.stdout.decode(errors="replace").splitlines()
    return Ended(exit=ran.returncode, said=tuple(lines[-TAIL:]))


def with_step(run: Run, index: int, ran: Ran) -> Run:
    """The run `run` with the step at `index` as `ran`."""
    steps = list(run.steps)
    steps[index] = ran
    return replace(run, steps=tuple(steps))


def judged(step: Step, ended: Ended, why: str | None) -> Ran:
    """The record of `step` as it ended: failed with an exit that is not 0, or with the words
    `why` of an install still behind; else done."""
    base = replace(ran_of(step), exit=ended.exit, said=ended.said)
    if ended.exit != 0:
        last = ended.said[-1] if ended.said else "no output"
        return replace(base, state="failed", why=f"`{step.line}` failed: {last}")
    if why is not None:
        return replace(base, state="failed", why=why)
    return replace(base, state="done")


def stopped(run: Run, index: int) -> Run:
    """The run with each step after `index` as `not run`."""
    done = run.steps[: index + 1]
    waiting = run.steps[index + 1 :]
    rest = (replace(one, state="not run") for one in waiting)
    return replace(run, steps=(*done, *rest))


def said_of(step: Step, ran: Ran) -> str:
    """The line that says how `step` ended."""
    line = f"{ran.state}: {step.typed}"
    return line if ran.why is None else f"{line}: {ran.why}"


@dataclass(frozen=True, kw_only=True)
class Runner:
    """The steps' run on this Mac: Lem's home folder, the environment of the steps, the app's
    package folder, and where each step's end is said."""

    home: Path
    environ: Mapping[str, str]
    package: Path
    say: Callable[[str], None]

    def ran(self, run: Run, plan: Plan) -> Run:
        """Run the steps of `plan` in their order into the record `run`, and give the record
        at the last step that ran."""
        steps = tuple(map(ran_of, plan.steps))
        run = written(self.home, replace(run, asks=False, steps=steps))
        for index, step in enumerate(plan.steps):
            run = self.one(run, index, step, plan.target)
            if run.steps[index].state == "failed":
                return written(self.home, stopped(run, index))
        return run

    def one(self, run: Run, index: int, step: Step, target: str) -> Run:
        """Run the step `step` at `index`, writing its state as it starts and as it ends."""
        starting = replace(run.steps[index], state="runs")
        run = written(self.home, with_step(run, index, starting))
        ran = self.ended(step, target)
        self.say(said_of(step, ran))
        return written(self.home, with_step(run, index, ran))

    def ended(self, step: Step, target: str) -> Ran:
        """Run `step` to its end and judge it: the mark of a half-done update of Codex before
        a Codex step, and its removal once Codex lists Lem at `target`."""
        codex = step.argv[0] == codex_facts.PROGRAM
        if codex and not codex_facts.stands(self.home):
            codex_facts.marked(self.home, target)
        ended = executed(step, self.environ)
        why = None
        if ended.exit == 0:
            why = after.failure(step, target, self.environ, self.package)
        ran = judged(step, ended, why)
        if step.check == "codex" and ran.state == "done":
            codex_facts.unmarked(self.home)
        return ran
