"""One line of `questions.jsonl` in the state folder: the count of the questions of the
repository's tasks, kept past a task's prune, for the owner's ruling of 2026-12-01 "The queue
now, and a count that decides about the coordinator".

A question that reached the owner is an `Asked` line when it began and an `Ended` line when it
ended, joined by the task and the id; a decision that a level of the ladder settled without him
is a `Settled` line. Each line holds the question's words or his answer's on one line, and no
other text of the task. Lem appends the file and never reads it: `tools/question_count.py`
counts it, and an agent reads it beside his rulings at the end of a trial.
"""

from typing import Literal

from lem.records.base import Moment, Slug, Tagged
from lem.records.decisions import Level
from lem.records.holds import OwnerWait

# What the question was: an owner's hold by its wait, a breaker, a block, a card, his merge.
type On = OwnerWait | Literal["breaker", "blocked", "card", "merge"]
# How it ended: his answer, a pick by time, a card closed or dismissed, the task dropped, the
# wait gone with no answer of his on the record (a word typed in the session, a move), a merge.
type How = Literal[
    "answered", "taken", "closed", "dismissed", "dropped", "cleared", "merged"
]


class Asked(Tagged, tag="asked", frozen=True, kw_only=True):
    """A question reached the owner: when, the task, its id, what it was, and its words."""

    at: Moment
    task: Slug
    id: str
    on: On
    words: str


class Ended(Tagged, tag="ended", frozen=True, kw_only=True):
    """A question ended: when, the task, its id, what it was, how, the seconds it waited, and
    his answer's words where the record holds them."""

    at: Moment
    task: Slug
    id: str
    on: On
    how: How
    waited: int
    words: str | None = None


class Settled(Tagged, tag="settled", frozen=True, kw_only=True):
    """A decision taken without the owner: when, the task, the level, what was asked, and the
    option chosen."""

    at: Moment
    task: Slug
    by: Level
    words: str
    chose: str


type Line = Asked | Ended | Settled
