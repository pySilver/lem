"""`lem decisions log`: log one decision taken without the owner.

    lem decisions log SLUG --what W --chose C --why Y --by LEVEL ...
    lem decisions log SLUG --by experts --experts FOLDER --chose C --why Y ...

`--why` holds the gate's cite, `--said` what the personas answered. `--option` is each option the
decision had, "LABEL: what the person sees after it", `--vote` each persona's answer, "PERSONA,
FAMILY=OPTION", one for each model family, and `--level` what each level that ran answered,
"NAME=ANSWER". `--by personas` takes two votes or more, each for the option `--chose` names;
`--unsettled` goes with `--by lead`. `owner` is a word of the owner's: his help on breaker N
(`--breaker N`, which settles it, with his words in `--words`), or a word nobody asked for;
`lem` one that Lem took before the task had a lead, or one the session took in a task that runs
without the owner, from the project's settings and notes, which goes into the text of a pull
request on record at once. An important decision, `--by dialectic`,
`--by experts` or `--unsettled`, carries its story: `--case`, `--case-was` and `--cause`, which
any other decision may carry too. `--chart FILE` is one mermaid chart, its flowchart texts in
double quotes. `--experts FOLDER`, with `--by experts`, is
the folder of this task's question that `lem experts brief --task SLUG` printed: the decision
takes its question and options from that record, and keeps each answer with the model family of
the agent that gave it; `--what` and `--option` may be left out then, and given they must be the
record's.

`--by owner` takes the proof of his word (`cli/owner_word.py`;
`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 3, criterion 7):
`--typed SENTENCE`, one whole sentence of a message he typed in this session, or `--reply ID`,
his reply whose pick is `--chose`: with `--breaker`, on Lem's question of the breaker in the
Inbox, given after the breaker stopped the task; with no `--breaker`, on the message of an ask of
the task in its Inbox thread, given after the Inbox took that ask (`app/owner/asked_reply.py`),
where a whole sentence of the note on his answer proves `--chose` too (his Yes to the criteria
with the note "One pull request" proves `--chose "one pull request"`).
A sentence he typed with no `--breaker` counts at any time in the session. `--task-session` marks a
decision of the interview (`stages/interview.md`, step 2): only the session that holds the task
proves it, and a sentence typed in a session of no task is refused with `owner-word-no-task`
(`docs/plans/2026-12-17-codex-here-interview.md`, task 2). Lem does not read
whether his sentence means `--chose`: the decision keeps his whole message beside it, and the
pull request's list of decisions shows both.
"""

import os
from typing import TYPE_CHECKING, Literal

import click
import msgspec

from lem.addons.experts import answers
from lem.addons.inbox import asked_for
from lem.app.asks import inbox
from lem.app.decisions import log as logging
from lem.app.decisions import said_after
from lem.app.landing.frame import bound
from lem.app.owner import asked_reply
from lem.cli import owner_word, place
from lem.cli.words import choice
from lem.kernel.envelope import Envelope
from lem.model.decisions import experts
from lem.model.decisions.log import Logged
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.cli.checks import Given

type By = Literal["lead", "gate", "personas", "dialectic", "experts", "owner", "lem"]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem decisions log`."""

    slug: str
    what: str | None = None
    chose: str
    why: str
    by: By
    said: str | None = None
    undo: str | None = None
    options: tuple[str, ...] = ()
    votes: tuple[str, ...] = ()
    levels: tuple[str, ...] = ()
    unsettled: bool = False
    case: str | None = None
    case_was: str | None = None
    cause: str | None = None
    chart: str | None = None
    breaker: int | None = None
    words: str | None = None
    experts: str | None = None
    typed: str | None = None
    reply: str | None = None
    task_session: bool = False


def briefed_of(call: Call) -> experts.Briefed:
    """The question, the options and the answers: the experts' record of this task that
    `--experts` names, else the words as given, with no answers."""
    if call.experts is not None:
        found = answers.briefed(place.folder(), call.experts, call.slug)
        return experts.taken_from(found, call.what, call.options)
    if call.what is None:
        raise click.UsageError(
            "--what is needed, unless --experts names the experts' question",
            click.get_current_context(silent=True),
        )
    return experts.Briefed(question=call.what, options=call.options, answered=())


def logged_of(call: Call) -> Logged:
    """The decision the words give, with the experts' record it names."""
    briefed = briefed_of(call)
    return Logged(
        what=briefed.question,
        chose=call.chose,
        why=call.why,
        by=call.by,
        said=call.said,
        undo=call.undo,
        options=briefed.options,
        votes=call.votes,
        levels=call.levels,
        unsettled=call.unsettled,
        story=(call.case, call.case_was, call.cause),
        breaker=call.breaker,
        words=call.words,
        answered=briefed.answered,
        brief=briefed.folder,
        held=call.task_session,
    )


def given_of(call: Call, folder: Path) -> logging.Given:
    """The chart's file, and for `--by owner` the check of the proof of his word the call
    carries; with `--reply` and `--breaker`, against Lem's question of the breaker; with
    `--reply` and no `--breaker`, against the ask of the task whose message in his Inbox the
    reply answers, since the Inbox took that ask (`app/owner/asked_reply.py`)."""
    if call.by != "owner":
        return logging.Given(chart=call.chart)
    proof = (call.typed, call.reply)
    if call.reply is None:
        return logging.Given(
            chart=call.chart, hear=owner_word.hear(folder, proof, None)
        )
    if call.breaker is not None:
        put = asked_for.breaker_put(places.workspace(folder).state, call.slug)
        return logging.Given(chart=call.chart, hear=owner_word.hear(folder, proof, put))
    return logging.Given(chart=call.chart, hear=replied(call, folder, call.reply))


def replied(call: Call, folder: Path, reply: str) -> owner_word.Hear:
    """The check of his reply `reply` on a decision on no breaker: against the ask of the task
    whose message in his Inbox the reply answers, since the Inbox took it; a `--typed` beside
    it is refused as a second proof."""
    replies = inbox.bound(folder, os.environ)
    found = asked_reply.replied_of(folder, call.slug, reply, call.chose, replies)
    hear = owner_word.hear(folder, (call.typed, reply), found.put)
    return owner_word.since(hear, found.act.since)


def fitted(given: Given) -> Given:
    """Refuse `--typed`, `--reply` or `--task-session` on a decision that is not the
    owner's."""
    proved = [flag for flag in owner_word.PROOFS if given.get(flag) is not None]
    if (proved or given.get("task_session")) and given["by"] != "owner":
        raise click.UsageError(
            "--typed, --reply and --task-session prove the owner's word: they go with "
            "--by owner",
            click.get_current_context(),
        )
    return given


def run(call: Call) -> Envelope:
    """Write the decision, with the number the record gives it, and the line for the owner
    that a word of his asks for (`marks.said`), with why the pull request's text waits when a
    decision taken for him could not be edited into it (`said_after.py`). The task's record is
    read before the experts' record (`logging.acting`)."""
    folder = place.folder()
    ports = bound(logging.acting(folder, call.slug).workspace)
    asked = logged_of(call)
    taken, saved = logging.saved(
        ports, folder, call.slug, asked, given_of(call, folder)
    )
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(taken)),
        say=said_after.said(ports, folder, saved, taken),
    )


COMMAND = click.Command(
    "log",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--what"], help="what was decided; with --experts, the experts' question"
        ),
        click.Option(["--chose"], required=True, help="the option chosen"),
        click.Option(["--why"], required=True, help="why"),
        click.Option(
            ["--by"],
            required=True,
            type=choice(By),
            help="the level of the ladder that took it",
        ),
        click.Option(["--said"], help="what the personas answered: who, which option"),
        click.Option(["--undo"], help="what it would take to undo the decision"),
        click.Option(
            ["--option", "options"],
            multiple=True,
            help="an option, word for word, once for each",
        ),
        click.Option(
            ["--vote", "votes"],
            multiple=True,
            help="one persona's answer in one model family",
        ),
        click.Option(
            ["--level", "levels"],
            multiple=True,
            help="what one level of the ladder answered",
        ),
        click.Option(
            ["--unsettled"],
            is_flag=True,
            help="with --by lead: no level settled it, and the lead's pick stands",
        ),
        click.Option(
            ["--case"], help="one concrete run in numbered steps, one to a line"
        ),
        click.Option(["--case-was"], help="reproduced, or derived from the code"),
        click.Option(
            ["--cause"],
            help="why the case became possible, and how far the cause reaches",
        ),
        click.Option(
            ["--chart"], help="a file that holds one mermaid chart of the decision"
        ),
        click.Option(
            ["--breaker"], type=click.INT, help="with --by owner: his help on breaker N"
        ),
        click.Option(["--words"], help="with --by owner: his words as given"),
        click.Option(
            ["--experts"],
            help="with --by experts: this task's question to the experts, its folder",
        ),
        owner_word.typed_option(),
        owner_word.reply_option(),
        click.Option(
            ["--task-session"],
            is_flag=True,
            help="with --by owner: a decision of the interview, which only the session "
            "that holds the task proves",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help="Log one decision taken without the owner.",
)
