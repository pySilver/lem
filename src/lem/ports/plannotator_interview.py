"""An interview page of `plannotator setup-goal interview BUNDLE --json`: the bundle Lem writes,
and the one line the page prints at its end, `submitted` with an answer for each question, or
`dismissed` (Plannotator's `packages/core/goal-setup.ts`, `createInterviewResult`).

A bundle is JSON and cannot open with a `# ` heading, so its `title` is the page's heading of its
own: Plannotator takes it as optional and drops one that is empty after a trim
(`normalizeInterviewBundle`); Lem's record requires it, and the open refuses one that holds only
spaces (the plan's decision 4).
"""

from typing import Annotated, Literal

import msgspec

from lem.ports.plannotator_pages import Dismissed
from lem.records.base import Frozen

# A page's title: one that holds something but spaces.
type Title = Annotated[str, msgspec.Meta(pattern=r"\S")]
type AnswerMode = Literal[
    "text", "single", "multi", "single-custom", "multi-custom", "custom"
]


class Option(Frozen, frozen=True, kw_only=True):
    """One option of a question: its id, which the answer names, and its words."""

    id: str
    label: str
    description: str | None = None


class Question(Frozen, frozen=True, kw_only=True, rename="camel"):
    """One question of the interview, its options, and the ones Lem recommends."""

    id: str
    prompt: str
    description: str | None = None
    answer_mode: AnswerMode | None = None
    options: tuple[Option, ...] = ()
    recommended_option_ids: tuple[str, ...] = ()


class Interview(Frozen, frozen=True, kw_only=True):
    """The bundle of an interview page: its title and its questions."""

    title: Title
    questions: tuple[Question, ...]


class Answer(Frozen, frozen=True, kw_only=True, rename="camel"):
    """The owner's answer to one question: the options he picked, his own words, the answer as
    one text, whether he answered, and his note or his skip."""

    question_id: str
    selected_option_ids: tuple[str, ...]
    custom_answer: str
    answer: str
    completed: bool
    note: str | None = None
    skipped: bool = False


class InterviewResult(Frozen, frozen=True, kw_only=True):
    """The answers, one for each question of the bundle, in its order."""

    answers: tuple[Answer, ...]


class Interviewed(
    Frozen,
    frozen=True,
    kw_only=True,
    tag_field="decision",
    tag="submitted",
    rename={"answered": "result"},
):
    """The owner submitted the interview: his answers, Plannotator's `result`."""

    answered: InterviewResult


type InterviewEnd = Interviewed | Dismissed
