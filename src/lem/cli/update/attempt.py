"""One attempt of `lem update`, once it holds the lock (`command.py`): where Lem asks nothing it
refuses; then it asks GitHub, reads the installs, plans, checks what the owner confirmed, asks his
yes in a terminal, and runs the steps (`app/update/runner.py`).

What the owner confirmed binds the run: neither `brew upgrade` nor `claude plugin update` takes a
release, each installs what its tap or marketplace names at that moment, so a newest release other
than `--to`, or a plan whose digest is not `--plan`, is `update-changed` with no step. In a
terminal the installs are read again after his yes, and a plan whose digest is not the one he read
is printed and asked again, as `lem uninstall` reads its facts again after its yes.
"""

import os
from typing import TYPE_CHECKING, NamedTuple

import click
import msgspec
from msgspec.structs import replace

from lem.adapters import github_releases
from lem.app.update import codex_resume, installs, look, offer, record
from lem.app.update.runner import Runner
from lem.cli.update import words
from lem.hooks import switch
from lem.kernel import clock, paths
from lem.kernel.envelope import Envelope, Refused
from lem.kernel.errors import Refusal
from lem.model.update.news import order_of
from lem.model.update.plan import Plan, digest, plan_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.update.news import News, Release

FAILED = "update-step-failed"
BY_HAND = "update-by-hand"
AGAIN = "the owner runs lem update again"


class Asked(NamedTuple):
    """What the call names: the release and the plan's digest the owner confirmed, and
    whether his yes is given."""

    to: str | None
    plan: str | None
    unasked: bool


def say(line: str) -> None:
    """Say a line for the owner on standard error."""
    click.echo(line, err=True)


def refused_here(home: Path) -> None:
    """Refuse where Lem asks GitHub nothing: a Mac that runs `main`, a build of `main`, or a
    clone of Lem."""
    on_main = switch.runs(str(home)) == switch.MAIN
    if on_main or switch.package_build(str(paths.PACKAGE), os.environ) is not None:
        raise Refusal(
            "update-main",
            "this Mac runs Lem's own build of main, which each merge of Lem moves, and the "
            "update installs releases",
            "the owner runs lem use release first, to update the release",
        )
    if look.quiet(home, os.environ):
        raise Refusal(
            "update-clone",
            f"this lem runs from a clone of Lem's source, {paths.PACKAGE}, which no release "
            "updates",
            "the owner runs the installed app's lem update, or pulls the clone",
        )


def facts() -> installs.Gathered:
    """This Mac's installs; refused when a list does not read."""
    found = installs.gathered(os.environ)
    if found.unread:
        first = found.unread[0]
        raise Refusal(first.code, first.why, first.fix)
    return found


def releases(home: Path, found: installs.Gathered) -> tuple[Release, ...]:
    """Lem's releases, asked of GitHub now; refused on no answer or no release."""
    known = installs.installs_of(found.mac)
    try:
        listed = look.looked(home, known, clock.now()).releases
    except github_releases.Unanswered as error:
        raise Refusal("update-unanswered", str(error), AGAIN) from error
    if not listed:
        raise Refusal(
            "update-no-release", "GitHub lists no published release of Lem", AGAIN
        )
    return listed


def bound(asked: Asked, plan: Plan) -> None:
    """Refuse when the newest release or the plan is not the one the owner confirmed."""
    if asked.to is not None and asked.to != plan.target:
        why = f"the newest release changed to Lem {plan.target}"
    elif asked.plan is not None and asked.plan != digest(plan):
        what = "update plan" if asked.to is None else "list of steps and installs"
        why = f"the {what} for Lem {plan.target} changed"
    else:
        return
    raise Refusal("update-changed", why, "the owner reads the new list and confirms it")


def agreed_plan(home: Path, run: record.Run, plan: Plan, news: News | None) -> Plan:
    """The plan the owner said yes to, read again after each yes; refused on his no."""
    shown = plan
    while True:
        for line in words.offered(news, shown):
            say(line)
        record.written(home, replace(run, asks=True))
        try:
            agreed = click.confirm(
                f"Update Lem to {shown.target}?", default=False, err=True
            )
        except click.Abort:
            agreed = False
        if not agreed:
            raise Refusal("update-no", "the owner said no, and nothing changed", AGAIN)
        again = plan_of(facts().mac, shown.target)
        if digest(again) == digest(shown):
            return again
        say("The installs changed while the question was open; the new list:")
        shown = again


def finished(
    home: Path, run: record.Run, refused: Refused | None, line: str
) -> Envelope:
    """The end of the run, written, as the envelope with the record as its result."""
    now = clock.now()
    done = record.written(home, replace(run, ended=now, refusal=refused))
    outcome = msgspec.Raw(msgspec.json.encode(done))
    return Envelope(ok=refused is None, outcome=outcome, say=line, refusal=refused)


def advised(line: str, run: record.Run) -> str:
    """The end's line `line` with the advice on a Codex conversation open during the run, each
    of its lines said on standard error too."""
    lines = codex_resume.advice(run)
    for one in lines:
        say(one)
    return " ".join((line, *lines))


def outcome_of(home: Path, run: record.Run, plan: Plan) -> Envelope:
    """The end of a run whose steps ran: the first failed step's refusal, or done, each with
    the advice on an open Codex conversation when the step that installs Lem in Codex again
    ran, done or failed."""
    failed = next((one for one in run.steps if one.state == "failed"), None)
    if failed is None:
        line = f"Lem {plan.target}: each step ended done."
        return finished(home, run, None, advised(line, run))
    refused = Refused(
        code=FAILED,
        why=failed.why or f"`{failed.command}` failed",
        fix="the owner reads the step's words, and runs it by hand or the update again",
    )
    line = f"{failed.command} failed; the steps after it did not run."
    return finished(home, run, refused, advised(line, run))


def current(
    asked: Asked, home: Path, run: record.Run, found: installs.Gathered, newest: Release
) -> Envelope:
    """The end of a run with every install the update takes at the newest release."""
    target = newest.number
    plan = plan_of(found.mac, target)
    bound(asked, plan)
    run = record.written(home, replace(run, target=target, left=plan.left))
    line = f"Lem {target} is in each place the update takes; nothing ran."
    return finished(home, run, None, line)


def shown(told: offer.Offer) -> None:
    """Print the notes, the steps and the installs left of `told`."""
    for line in words.offered(told.news, told.plan):
        say(line)


def chosen(asked: Asked, home: Path, run: record.Run, told: offer.Offer) -> Envelope:
    """The run of the offer `told`: the steps by hand for an app that is no keg, else the
    steps after the owner's yes."""
    plan = told.plan
    bound(asked, plan)
    run = record.written(
        home, replace(run, target=plan.target, left=plan.left, hand=plan.hand)
    )
    if plan.hand:
        shown(told)
        why = "Lem's app here is no Homebrew keg, so the update runs no step"
        refused = Refused(
            code=BY_HAND, why=why, fix="the owner takes the steps by hand"
        )
        return finished(home, run, refused, why)
    if asked.unasked:
        shown(told)
    else:
        plan = agreed_plan(home, run, plan, told.news)
    runner = Runner(home=home, environ=os.environ, package=paths.PACKAGE, say=say)
    return outcome_of(home, runner.ran(run, plan), plan)


def attempted(asked: Asked, home: Path, run: record.Run) -> Envelope:
    """The attempt `run`, which holds the lock."""
    refused_here(home)
    found = facts()
    listed = releases(home, found)
    told = offer.planned(listed, found)
    if told is not None:
        return chosen(asked, home, run, told)
    return current(asked, home, run, found, max(listed, key=order_of))
