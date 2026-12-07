"""The owner's answers on question pages in one Claude Code transcript of a repository, each with
its question, for `lem corrections said`.

An answer names its page by its id and each question by its key; the question's words are in
the page's spec. The call that opened the page names the spec (`claude_page_specs.asked_by`),
and the answer comes back in that call's result, or later: in the result of `huddle wait ID`,
whose page an earlier result of the call named, or in a read of the file that the call wrote in
the background, whose path its first result names ("Output is being written to: PATH", Claude
Code 2.1.337, read in the owner's transcripts on 2026-12-07). Each answer is listed once, at the
moment of the record that first holds it; a `cat` of the same file again lists nothing more.
"""

import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_page_answers, claude_page_specs
from lem.ports.said import Said

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from lem.adapters.said_reach import Window, Within

type Prompts = claude_page_specs.Prompts

# The marks of a line this reader decodes; every other line is passed over unread.
MARKS = (b"huddle", b".json", b".output", b"pageID", b"Output is being written to")
OUTPUT = re.compile(r"Output is being written to: (?P<path>\S+?)\.?(?:\s|$)")
PAGE = re.compile(r'"pageID":\s*"(?P<page>[^"]+)"')


class Given(msgspec.Struct, frozen=True, kw_only=True):
    """What a tool was given: a shell command, a file's path, a file's new text."""

    command: str | None = None
    file_path: str | None = None
    text: str | None = msgspec.field(default=None, name="content")


class Block(msgspec.Struct, frozen=True, kw_only=True):
    """A part of a message: a tool's call with its id and what it was given, or a tool's
    result with the id of its call and its text."""

    kind: str = msgspec.field(default="", name="type")
    id: str | None = None
    given: Given | None = msgspec.field(default=None, name="input")
    call: str | None = msgspec.field(default=None, name="tool_use_id")
    parts: str | tuple[Block, ...] | None = msgspec.field(default=None, name="content")
    text: str | None = None

    def said(self) -> str:
        """The text of a tool's result."""
        if isinstance(self.parts, str):
            return self.parts
        return "\n".join(part.text or "" for part in self.parts or ())


class Body(msgspec.Struct, frozen=True, kw_only=True):
    """A message's parts."""

    parts: str | tuple[Block, ...] | None = msgspec.field(default=None, name="content")


class Line(msgspec.Struct, frozen=True, kw_only=True):
    """One record of a transcript, as the reader of answers needs it."""

    timestamp: str | None = None
    cwd: str | None = None
    session: str | None = msgspec.field(default=None, name="sessionId")
    sidechain: bool = msgspec.field(default=False, name="isSidechain")
    message: Body | None = None

    def blocks(self) -> tuple[Block, ...]:
        """The parts of the record's message, none for a subagent's record."""
        parts = self.message.parts if self.message else None
        return parts if isinstance(parts, tuple) and not self.sidechain else ()


@dataclass(kw_only=True, slots=True)
class Links:
    """What ties an answer to its page's questions: the specs the session wrote by their paths,
    what each call was given by its id, the questions of each call that opened a page, and
    those of each page and each file in the background as a result named them."""

    written: dict[str, Prompts] = field(default_factory=dict)
    given: dict[str, str] = field(default_factory=dict)
    opened: dict[str, Prompts] = field(default_factory=dict)
    pages: dict[str, Prompts] = field(default_factory=dict)
    outputs: dict[str, Prompts] = field(default_factory=dict)

    def used(self, call: Block) -> None:
        """Keep what the call `call` was given, the spec it wrote, and the page it opened."""
        given = call.given or Given()
        if given.file_path and given.text:
            self.wrote(given.file_path, given.text)
        if call.id:
            self.given[call.id] = given.command or given.file_path or ""
            asked = given.command and claude_page_specs.asked_by(
                given.command, self.written
            )
            if asked:
                self.opened[call.id] = asked

    def wrote(self, path: str, text: str) -> None:
        """Keep the spec a call wrote to `path`, when `text` is one."""
        spec = claude_page_specs.prompts_of(text)
        if spec:
            self.written[path] = spec

    def asked(self, outcome: Block, page: str) -> Prompts | None:
        """The questions of the page `page` whose answer is in the tool result `outcome`,
        keeping the pages and the files an earlier result of a call that opened a page
        names."""
        opened = self.opened.get(outcome.call or "")
        if opened:
            said = outcome.said()
            self.pages.update(dict.fromkeys(PAGE.findall(said), opened))
            self.outputs.update(dict.fromkeys(OUTPUT.findall(said), opened))
            return opened
        return self.pages.get(page) or self.by_output(
            self.given.get(outcome.call or "", "")
        )

    def by_output(self, read: str) -> Prompts | None:
        """The questions of the page whose file in the background the call that was given
        `read` reads."""
        return next(
            (asked for path, asked in self.outputs.items() if path in read), None
        )


@dataclass(kw_only=True, slots=True)
class Pages:
    """The reader of one transcript's answers: its window, its repository, the task of its
    session, and the answers already listed by page and key, which the transcripts of one read
    share."""

    window: Window
    within: Within
    task: str | None
    listed: set[tuple[str, str]]
    links: Links = field(default_factory=Links)

    def read(self, lines: Iterable[bytes]) -> Iterator[Said]:
        """Each answer of his in the transcript's `lines`, in order."""
        for line in filter(None, map(decoded, lines)):
            for block in line.blocks():
                if block.kind == "tool_use":
                    self.links.used(block)
                elif block.kind == "tool_result":
                    yield from self.answered(line, block)

    def answered(self, line: Line, outcome: Block) -> Iterator[Said]:
        """Each answer of his that the tool result `outcome` of the record `line` holds and
        no record before listed."""
        answer = claude_page_answers.answer_in(outcome.said())
        prompts = self.links.asked(outcome, answer.page if answer else "")
        at = self.window.kept(line.timestamp)
        if answer is None or at is None:
            return
        if not self.within.holds(line.cwd):
            return
        for key, text in claude_page_answers.texts_of(answer, prompts).items():
            if (answer.page, key) not in self.listed:
                self.listed.add((answer.page, key))
                yield Said(
                    channel="page",
                    at=at,
                    text=text,
                    session=line.session,
                    task=self.task,
                )


def decoded(raw: bytes) -> Line | None:
    """The record of a line that bears one of the reader's marks, or None."""
    if not any(mark in raw for mark in MARKS):
        return None
    try:
        return msgspec.json.decode(raw, type=Line)
    except msgspec.DecodeError:
        return None
