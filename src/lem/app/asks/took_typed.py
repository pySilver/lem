"""`lem ask took SLUG --typed "HIS WORDS" --question ASK/N [--reply REPLY_ID]`: the owner's words
as the answer to the question `N` of the ask `ASK`, typed in the terminal, or written in an Inbox
reply with no pick, which the session read as that answer
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from").

Words that are an option's label, its spaces and its case aside, record that pick. The first
answer is recorded with what it owes: the withdrawal of the question in the Inbox and the stop of
each page of the ask that runs; `--reply` names the reply his words came from, which is then
handled. A question answered before records nothing and its answer on record is said, with where
it came from, which the session says in the thread. The criteria's question is answered by `lem
criteria approve` or `change --typed` with `--question`.
"""

from typing import TYPE_CHECKING

from lem.app.asks import taking
from lem.app.asks.took_out import Took, Typed
from lem.app.tasks import release
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import page_end
from lem.model.asks.picked import Pick, spaced
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator
    from lem.records.asks import Ask, Question


def question_of(ask: Ask, number: str, slug: str) -> Question:
    """The question `number` of the ask of the task `slug`; refused when it has none."""
    numbered = {str(one.number): one for one in ask.questions}
    found = numbered.get(number)
    if found is None:
        raise Refusal(
            "no-question",
            f"the ask {ask.id} has no question {number} (it has {len(ask.questions)})",
            f"lem ask show {slug} lists each question that waits as ASK/N",
        )
    return found


def criteria_refused(ask: Ask, slug: str) -> Refusal:
    """The refusal of typed words for the criteria's question."""
    question = ask.criteria.question if ask.criteria else ""
    return Refusal(
        "criteria-answer",
        f"the ask {ask.id} asks for the owner's yes to the criteria, whose answer is the "
        "criteria wait's own",
        f"his yes: lem criteria approve {slug} --shown MARK --question {question} --source "
        f'typed; his No: lem criteria change {slug} --typed --words "HIS NOTE" --question '
        f"{question} --source typed",
    )


def pick_of(question: Question, words: str) -> Pick:
    """His words as an answer to `question`: a pick when they are one of its options."""
    labels = {spaced(option).casefold(): option for option in question.options}
    label = labels.get(spaced(words).casefold())
    if label is None or question.block == "question-text":
        return Pick(number=question.number, words=spaced(words))
    return Pick(number=question.number, picked=(label,), words=label)


def step_of(ask: Ask, typed: Typed, slug: str) -> taking.Step:
    """The step that records his words on their question of the task `slug`."""
    pick = pick_of(question_of(ask, typed.number, slug), typed.words)
    handled = (typed.reply,) if typed.reply else ()
    return taking.answered((pick,), ("typed", clock.now(), None), handled)


def took(folder: Path, slug: str, typed: Typed, plannotator: Plannotator) -> Took:
    """Take his words `typed` as the answer to the question they name."""
    state = places.workspace(folder).state
    ask = taking.found(release.checked(state, slug), typed.ask)
    if ask.criteria is not None:
        raise criteria_refused(ask, slug)
    done = taking.wrote(state, slug, ask.id, step_of(ask, typed, slug))
    waiting = page_end.waiting(done.ask)
    said = Took(task=slug, recorded=done.recorded, before=done.before, waiting=waiting)
    return taking.settled(state, slug, plannotator, said)
