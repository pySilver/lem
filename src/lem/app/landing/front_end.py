"""What the board server's run at the front of the merge line (`lem land run SLUG --front`,
`fixed_run.py`) writes beside its steps
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3):

- `held`: the run holds the run lock (`store/front_lock.py`) for its whole life, so that no second
  run takes a step of its round, and a fault of a step writes the stop line `REFUSED` before the
  command ends with it;
- `took`: one state line for each step it took after `start`, whose own line is the server's
  start line (`begin.FRONT`): "the board's server rebased export-notes onto b2…";
- `stopped`: one stop line (`front_stop.py`) when the run ends before its proposal in a round its
  start opened, with no stop line after that start: a conflict of the rebase (`CONFLICT`), a
  changed tree (`TREE`, the proof of the same change failed after the rebase), a red run of the
  checks (`RED`), a new proposal that does not keep the run's authority (`JUDGED`), a step's own
  refusal or a step taken by others for too many looks (`REFUSED`), and a step the run does not
  take (`STEP`: a page that does not stand, an authority that no longer holds). Its `head` is the
  proposed tip, which the pull request still shows, since nothing was pushed. The board's front
  duty wakes the task's session once for it. A page the run copied before such a stop is removed
  (`explainer_kept.kept`, decision 26), so that the session's `explainer` is due and its builder's
  page opens with the owner's last look.
"""

from contextlib import contextmanager
from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import changes, explainer_files, explainer_kept
from lem.kernel import clock
from lem.model.landing import explainer, front_judge, front_round, front_stop
from lem.records.journal.task import StateNoted
from lem.store import front_lock, places, tasks

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

    from lem.app.landing.fixed_look import Driver, Look
    from lem.app.landing.fixed_said import StepRefused
    from lem.app.landing.frame import Context
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.record import Record

# The steps whose state line the run writes, by what the server did.
DID = MappingProxyType(
    {
        "base": "the board's server rebased {slug} onto {base} at the front of the merge line",
        "checks": "the board's server ran the checks of {slug} once on {base}",
        "explainer": (
            "the board's server kept the merge page of {slug} for {tip} through the rebase"
        ),
        "propose": "the board's server pushed {tip} to the branch of {slug} and proposed it",
    }
)
SHORT = 12


@contextmanager
def held(driver: Driver) -> Generator[None]:
    """Hold the run lock of the task for the run's life; a fault or a refusal that ends the run
    writes the stop line `REFUSED` first."""
    state = driver.workspace.state
    with front_lock.held(state, driver.slug, clock.now()):
        try:
            yield
        except Exception:
            written(driver, front_stop.REFUSED)
            raise


def took(driver: Driver, context: Context, verb: str) -> None:
    """Write the state line of the step `verb` the run took, with the world of its context."""
    told = DID.get(verb)
    if told is None:
        return
    line = said(told, driver.slug, context.world)
    change = partial(noted, line=line, now=clock.now())
    tasks.applied(driver.workspace.state, driver.slug, change)


def said(told: str, slug: str, world: World) -> str:
    """The state line `told` of a step of the task `slug`, with the base and the tip of
    `world`."""
    base = world.base[:SHORT]
    tip = (world.tip or "")[:SHORT]
    return told.format(slug=slug, base=base, tip=tip)


def stopped(
    driver: Driver,
    look: Look,
    refused: StepRefused | None,
    *,
    contended: bool = False,
) -> None:
    """Write the stop line of the run's end at the look `look`, after the refusal `refused`,
    or after `contended` looks; none when the run took its proposal or holds no round."""
    if "propose" in driver.ran:
        return
    written(driver, kind_of(look, refused, contended=contended))


def kind_of(look: Look, refused: StepRefused | None, *, contended: bool) -> str:
    """The stop line for an end at the look `look` after `refused`, as the module says."""
    if refused is not None:
        return refusal_kind(refused.code)
    if contended:
        return front_stop.REFUSED
    held_by = look.held
    if held_by is not None:
        red = held_by.outcome in {"red", "refused"}
        return front_stop.RED if red else front_stop.STEP
    return front_stop.TREE if look.seen.same is False else front_stop.STEP


def refusal_kind(code: str) -> str:
    """The stop line for a step's refusal of the code `code`."""
    if code == "conflict":
        return front_stop.CONFLICT
    return front_stop.JUDGED if code == front_judge.CODE else front_stop.REFUSED


def written(driver: Driver, line: str) -> None:
    """Write the stop line `line` with the proposed tip as its head, when the task is in a round
    the server's start opened with no stop line after it, and remove a page the run copied."""
    state, slug = driver.workspace.state, driver.slug
    record = tasks.read(state, slug)
    if not running(record):
        return
    head = head_of(record)
    change = partial(noted, line=line, now=clock.now(), head=head)
    tasks.applied(state, slug, change)
    if driver.copied is not None:
        removed(places.task_folder(state, slug), driver.copied)


def head_of(record: Record) -> str | None:
    """The proposed tip, which the pull request still shows after a stop."""
    proposed = record.landing.proposed if record.landing else None
    return proposed.tip if proposed else None


def running(record: Record) -> bool:
    """Whether the task is in a round that the server's start opened, with no stop line of the
    run after that start."""
    opened = front_round.opened(record)
    return opened is not None and not front_stop.after(record, opened.at)


def removed(folder: Path, tip: str) -> None:
    """Remove the record of the page the run copied under `tip`, so that the session's
    `explainer` is due again."""
    explainer_kept.kept(folder / explainer_files.named(tip, explainer.RECORD), None)


def noted(record: Record, *, line: str, now: Moment, head: str | None = None) -> Record:
    """The record with the state line `line` of the run, in the task's status now."""
    entry = StateNoted(at=now, status=record.task.status, line=line, head=head)
    return changes.noted(record, entry)
