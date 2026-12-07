"""The questions of a question page that a session opened, by the key its answer names each by,
for the reader of the owner's answers (`claude_page_answers`).

The owner's question tool, `huddle`, opens a page from a JSON spec in a file (`huddle PATH`,
`huddle ask PATH`) or from one question on its line (`huddle q PROMPT OPTIONS`), and answers
with `answers` keyed by each question's `id`: `answer` for a spec of one question, `q1`, `q2`, ...
for questions with no id (its skill's "The answer", read on 2026-12-07). A session writes the
spec with its file-writing tool before it opens the page, so the spec is read from that write in
the transcript, else from the file while it is still there; with neither, the answer names its
question by its key alone.
"""

import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

if TYPE_CHECKING:
    from collections.abc import Mapping

type Prompts = dict[str, str]

PROGRAM = "huddle"
# The key of the one question of a spec that has no `questions`.
SINGLE = "answer"
# The options of `huddle ask` and `huddle q` that take a value (`huddle q --help`, 2026-12-07).
VALUED = frozenset(
    ("--size", "--style", "--review", "--timeout", "--context", "--title")
)
# The largest spec file read, in bytes: a guess far above any spec the owner's sessions wrote.
LARGEST = 1_000_000


class Asked(msgspec.Struct, frozen=True, kw_only=True):
    """One question of a spec: its id and its prompt."""

    id: str | None = None
    prompt: str | None = None


class Spec(msgspec.Struct, frozen=True, kw_only=True):
    """A page's spec: its questions, or the prompt of its one question."""

    prompt: str | None = None
    questions: tuple[Asked, ...] = ()


def prompts_of(text: str | bytes) -> Prompts | None:
    """The prompt of each question of the spec `text` by its key; None for a text that is no
    spec."""
    try:
        spec = msgspec.json.decode(text, type=Spec)
    except msgspec.DecodeError:
        return None
    if spec.questions:
        keyed = enumerate(spec.questions, start=1)
        return {
            one.id or f"q{number}": one.prompt for number, one in keyed if one.prompt
        }
    return {SINGLE: spec.prompt} if spec.prompt else None


def asked_by(command: str, written: Mapping[str, Prompts]) -> Prompts | None:
    """The questions of the page the shell command `command` opens, with the specs the session
    `written` by their paths; None for a command that opens no page or whose spec is gone."""
    rest = program_words(command)
    if rest[:1] == ["q"]:
        prompt = positional(rest[1:])
        return {SINGLE: prompt} if prompt else None
    if rest[:1] == ["ask"]:
        rest = rest[1:]
    path = positional(rest)
    if path is None or not path.endswith(".json"):
        return None
    return written.get(path) or read_spec(Path(path))


def program_words(command: str) -> list[str]:
    """The words of `command` after the question tool's name; none when it does not run it."""
    try:
        words = shlex.split(command)
    except ValueError:
        return []
    for number, word in enumerate(words):
        if Path(word).name == PROGRAM:
            return words[number + 1 :]
    return []


def positional(words: list[str]) -> str | None:
    """The first word of `words` that is no option and no option's value."""
    skip = False
    for word in words:
        if skip:
            skip = False
        elif word.startswith("-"):
            skip = word in VALUED
        else:
            return word
    return None


def read_spec(path: Path) -> Prompts | None:
    """The questions of the spec file `path`, while it is there and no larger than LARGEST."""
    try:
        size = path.stat().st_size
    except OSError:
        return None
    if size > LARGEST:
        return None
    try:
        return prompts_of(path.read_bytes())
    except OSError:
        return None
