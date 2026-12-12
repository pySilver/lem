"""`lem land round`: one review round of revmux, in a hidden overlay of the task's session, so that
revmux's progress bar shows on the task's row, or as before when agterm does not open it.

    lem land round SLUG --run RUN (--profile PROFILE | --lenses LENSES) --workdir WORKTREE
        --tasks-dir TASKS_DIR --output OUTPUT --log LOG

The review agent starts it in the background, from the main checkout, as `review-tool.md` says;
it has no time limit of its own and runs until revmux ends. It prints the round's result: exit 0
for a round that ran (revmux's exit 0 or 1, the findings in `OUTPUT`), and the refusal
`round-failed` with exit 1 for a failed round, with the result kept beside the refusal, as
`lem doctor` keeps its rows, so that a line on the bar still reaches `review-N.md`
(`app/landing/round_run.py`).

The hidden options are the runner's, which the command starts in the overlay: `--here` runs the
round in this terminal and writes `OUTPUT.exit`, `--attempt` names the attempt it claims, and
`--environment` the pipe it reads the command's environment from.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import round_here, round_run
from lem.app.landing.round_records import Round
from lem.cli import output, place
from lem.hooks import other
from lem.kernel.envelope import Envelope, Refused

if TYPE_CHECKING:
    from lem.app.landing.round_result import Reported

FIX = (
    "the review reads LOG for revmux's own words and runs the round again once the cause is "
    "gone; a cause it cannot remove goes to the owner in review-N.md"
)
WRITTEN = click.Path(dir_okay=False, resolve_path=True, path_type=Path)
FOLDER = click.Path(file_okay=False, resolve_path=True, path_type=Path)


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land round`."""

    slug: str
    run: str
    profile: str | None = None
    lenses: str | None = None
    workdir: Path
    tasks_dir: Path
    output: Path
    log: Path
    here: bool = False
    attempt: str | None = None
    environment: Path | None = None


def round_of(call: Call) -> Round:
    """The round the call names; exactly one of `--profile` and `--lenses`."""
    if (call.profile is None) == (call.lenses is None):
        raise click.UsageError("give exactly one of --profile and --lenses")
    return Round(
        slug=call.slug,
        run=call.run,
        profile=call.profile,
        lenses=call.lenses,
        workdir=call.workdir,
        tasks_dir=call.tasks_dir,
        output=call.output,
        log=call.log,
    )


def run(call: Call) -> object:
    """Run the round: the runner here with `--here`, else the command."""
    called = round_of(call)
    if not call.here:
        return commanded(called)
    if call.attempt is None or call.environment is None:
        raise click.UsageError("--here takes --attempt and --environment")
    return round_here.run(called, call.attempt, call.environment)


def commanded(called: Round) -> Reported:
    """The command's round and its result; a failed round prints its result beside the refusal
    and exits 1."""
    folder = place.folder()
    given = round_run.Given(
        folder=folder,
        environ=os.environ,
        programs=round_run.programs_of(folder, os.environ),
        lem=other.own_command(),
    )
    ended = round_run.run(called, given)
    if ended.why is None:
        return ended.reported
    said = Refused(code="round-failed", why=ended.why, fix=FIX)
    beside = msgspec.Raw(msgspec.json.encode(ended.reported))
    output.printed(Envelope(ok=False, outcome=beside, refusal=said))
    raise click.exceptions.Exit(output.REFUSED)


COMMAND = click.Command(
    "round",
    params=[
        click.Argument(["slug"]),
        click.Option(["--run"], required=True, help="the round's name, as 01-initial"),
        click.Option(["--profile"], help="the revmux profile the round runs"),
        click.Option(
            ["--lenses"],
            help="the lenses the round runs in the place of a profile, as a,b",
        ),
        click.Option(
            ["--workdir"],
            type=FOLDER,
            required=True,
            help="the task's worktree it reads",
        ),
        click.Option(
            ["--tasks-dir"],
            type=FOLDER,
            required=True,
            help="revmux's folder of rounds",
        ),
        click.Option(
            ["--output"],
            type=WRITTEN,
            required=True,
            help="the file of revmux's output",
        ),
        click.Option(
            ["--log"], type=WRITTEN, required=True, help="the file of revmux's log"
        ),
        click.Option(["--here"], is_flag=True, hidden=True),
        click.Option(["--attempt"], hidden=True),
        click.Option(["--environment"], type=WRITTEN, hidden=True),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Run one review round of revmux in a hidden overlay of the task's session, so that "
        "its bar shows on the task's row and the owner can open it to read its log lines; "
        "as before, in the background with no bar, when agterm does not open it."
    ),
)
