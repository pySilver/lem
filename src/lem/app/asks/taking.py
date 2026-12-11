"""The write of the owner's answers to one ask and what `lem ask took` says of them, for each of
its sources (`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it
comes from").

The first answer of each question is recorded with the effects it owes in the same write: the
withdrawal of the questions it answered in the Inbox (not for an answer from the Inbox, where he
already sent it), the stop of each other page of the ask that still runs (of a talk's page in
the Inbox, once no question of its ask waits), and the replies Lem handled. Then each effect
runs; one that fails stays due, and the command is refused with the answers on record, each
answer Lem could not read and his own words the take gave as its notes, so his words still reach
the session though the take kept his reply as handled. A
second answer records nothing and says the first, with where it came from, once: its reply is
kept as read in the same write, so a refusal says the first answer too
(`docs/plans/2026-12-04-answered-reply-clears.md`, question 2 of the plan talk). For a question
a move took to the Inbox, the take adds the line the session says of the answer that stands
(`moved_said.py`).

The owner's No on a criterion his help on a breaker changed records the change back in the same
write as his answer, whatever its source (`model/asks/change_back.py`), with Lem's question of
what the criterion should say instead, whose file is stored first under the task's lock of asks
(`change_follow.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import change_follow, due, moved_said
from lem.kernel.errors import Refusal
from lem.model.asks import answer_owes, answering, change_back
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import Took
    from lem.app.decisions.writing import Change
    from lem.model.asks.picked import Pick
    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Ask
    from lem.records.record import Record

type Step = answering.Step
type Picks = tuple[Pick, ...]


def answering_step(
    picks: Picks, came: answering.Came, handled: tuple[str, ...], ask: Ask
) -> answering.Applied:
    """`ask` with `picks` recorded, which `came` says where from, with what they owe, and the
    replies `handled` when it recorded one."""
    return answer_owes.owes(answering.applied(ask, picks, came), came, handled)


def answered(picks: Picks, came: answering.Came, handled: tuple[str, ...]) -> Step:
    """The step that records `picks` on an ask."""
    return partial(answering_step, picks, came, handled)


def found(record: Record, ask_id: str) -> Ask:
    """The task's ask `ask_id`; refused when it has none."""
    asks = {ask.id: ask for ask in record.task.asks}
    ask = asks.get(ask_id)
    if ask is None:
        slug = record.task.slug
        listed = ", ".join(asks) or "none"
        raise Refusal(
            "no-ask",
            f"{slug} has no ask {ask_id} (its asks: {listed})",
            f"lem ask show {slug} lists them",
        )
    return ask


def made(
    record: Record, ask_id: str, step: Step, follow: Ask | None = None
) -> tuple[Change | None, answering.Applied]:
    """The write of `step` on the ask `ask_id` of the record as it is, with the change back of
    his No on a change of his and Lem's question `follow` after it; no write when the step
    leaves the ask as it was, as a read of a reply whose words wait for the session does."""
    ask = found(record, ask_id)
    done = step(ask)
    if done.ask == ask:
        return None, done
    write = partial(change_back.answered, before=ask, after=done.ask, follow=follow)
    return write, done


def wrote(state: Path, slug: str, ask_id: str, step: Step) -> answering.Applied:
    """Write `step` on the ask `ask_id` of the task; for the ask of a change of his, under the
    task's lock of asks, with Lem's question after his No (`change_follow.py`)."""
    makes = partial(made, ask_id=ask_id, step=step)
    return change_follow.wrote(state, (slug, ask_id), step, makes)


def unread_of(took: Took) -> str:
    """The answers `took` could not read, each with its line, as a refusal adds them; empty
    when it read each."""
    if not took.unread:
        return ""
    listed = "; ".join(took.unread)
    return f"; Lem could not read these answers, which wait: {listed}"


def stood(state: Path, slug: str, took: Took) -> Took:
    """`took` with the line of each answer given before to a moved question, which stands
    (`moved_said.py`)."""
    if not took.before:
        return took
    lines = moved_said.stands(tasks.read(state, slug).task, took.before)
    return replace(took, stands=lines) if lines else took


def settled(state: Path, slug: str, plannotator: Plannotator, took: Took) -> Took:
    """Run what the task's asks owe; refused, with the answers on record, the answers on
    record a late answer met, the answers Lem could not read and the owner's notes, when one
    fails: the take kept his replies as read before the effects ran, so the refusal is the one
    place that says them."""
    failed = due.ran(state, slug, plannotator)
    if not failed:
        return stood(state, slug, took)
    listed = "; ".join(one.line() for one in took.recorded)
    on_record = (
        f"the answers are on record ({listed})"
        if listed
        else "nothing new is on record"
    )
    why = "; ".join(failed)
    raise Refusal(
        "ask-effect-due",
        f"{on_record}, and an effect they owe did not run and stays due: {why}"
        f"{answer_owes.met(took.before)}{unread_of(took)}{took.noted()}",
        f"once the Inbox runs (lem doctor), lem ask show {slug} or lem ask took runs it again",
    )
