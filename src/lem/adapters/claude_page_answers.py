"""The owner's answer on a question page, as it reaches a session in a tool's result: the JSON
the owner's question tool prints, `{"status": "answered", "answers": {KEY: {"selected",
"labels", "text"}}, "pageID": ID}`, or `{"status": "chat", "text": ...}` when he asked to talk it
through (its skill's "The answer", and the owner's transcripts, both read on 2026-12-07).

It comes as the output of the shell command that waited for the page, of a `cat` of the file a
command in the background wrote it to, or of a read of that file, whose lines then carry their
numbers (`1\t{`). Lem's own page (`lem ask page`) prints its answer inside Lem's envelope
(`{"ok": ..., "result": ...}`), which is no such object: the task's record holds that answer.
"""

import json
import re
from typing import TYPE_CHECKING

import msgspec

from lem.ports.said import answer_text

if TYPE_CHECKING:
    from lem.adapters.claude_page_specs import Prompts

# The statuses of an answer that hold the owner's words.
SPOKEN = frozenset(("answered", "chat"))
# The number a file's read puts before each of its lines.
NUMBERED = re.compile(r"^ *\d+\t", re.MULTILINE)
# Where a JSON object may start: at the start of a line.
OPENS = re.compile(r"^[ \t]*\{", re.MULTILINE)
PAGE_KEY = '"pageID"'


class Pick(msgspec.Struct, frozen=True, kw_only=True):
    """His answer to one question: the ids of the options he chose, their labels, and his own
    words."""

    selected: tuple[str, ...] = ()
    labels: tuple[str, ...] = ()
    text: str | None = None


class PageAnswer(msgspec.Struct, frozen=True, kw_only=True):
    """A page's answer: its status, the page's id, his answer to each question by its key, and
    his words for a talk in the terminal (`chat`)."""

    status: str
    page: str = msgspec.field(name="pageID")
    answers: dict[str, Pick] = msgspec.field(default_factory=dict)
    text: str | None = None


def answer_in(text: str) -> PageAnswer | None:
    """The answer the tool result `text` holds, or None."""
    if PAGE_KEY not in text:
        return None
    plain = NUMBERED.sub("", text) if NUMBERED.match(text) else text
    starts = (opened.end() - 1 for opened in OPENS.finditer(plain))
    found = (decoded_at(plain, start) for start in starts)
    return next(filter(None, found), None)


def decoded_at(text: str, start: int) -> PageAnswer | None:
    """The answer whose JSON object starts at `start` of `text`, or None."""
    try:
        found, _ = json.JSONDecoder().raw_decode(text, start)
    except ValueError:
        return None
    try:
        answer = msgspec.convert(found, PageAnswer)
    except msgspec.ValidationError:
        return None
    return answer if answer.status in SPOKEN else None


def texts_of(answer: PageAnswer, prompts: Prompts | None) -> dict[str, str]:
    """The text of each of his answers by its question's key: the question (its key when the
    page's spec is gone), the options he chose, and his own words."""
    if answer.status == "chat":
        return {"chat": answer.text} if answer.text else {}
    asked = prompts or {}
    texts: dict[str, str] = {}
    for key, pick in answer.answers.items():
        texts[key] = text_of(asked.get(key, key), pick)
    return texts


def text_of(question: str, pick: Pick) -> str:
    """The text of his answer `pick` to `question`."""
    return answer_text(question, pick.labels or pick.selected, pick.text)
