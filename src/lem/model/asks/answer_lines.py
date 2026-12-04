"""The lines of one answer under its question in the owner's feedback, as Plannotator writes them
(`formatQuestionAnswerLines` of `packages/core/question-block.ts`, at the tag `v0.29.18`):

- `Answer: LABEL`, or `Answer: LABEL (your recommendation)`: one pick;
- `Answer:` or `Answer (your recommendation):`, then `- LABEL` lines: several picks, or `> WORDS`
  lines: his words for a question in words;
- `Other: WORDS` in place of a label, with `  > WORDS` lines under it when they run over lines:
  his own words for a choice question;
- `Skipped` or `Skipped by the person`;
- `Note: WORDS`, or `Note:` then `> WORDS` lines.

Each line is read by its form, and a line of no form is a fault: Lem reads an answer it knows,
or none (criterion 9 of `docs/plans/2026-12-04-questions-on-plannotator.md`).
"""

import re
from dataclasses import dataclass, field

from lem.records.base import Frozen

# The parts of an answer that its lines fill.
TEXT = "text"
OTHER = "other"
NOTE = "note"
# What a line of each form does: add a label, send the quoted lines after it to a part, mark a
# skip, or add its words to a part (None: the part the quoted lines go to now).
LABEL = "label"
INTO = "into"
SKIP = "skip"
ADD = "add"
# Each form of a line, in the order a line is tried, with what it does and to which part.
FORMS = (
    (re.compile(r"Answer: (?P<said>.+?)(?: \(your recommendation\))?"), LABEL, None),
    (re.compile(r"Answer(?: \(your recommendation\))?:"), INTO, TEXT),
    (re.compile(r"- (?P<said>.+)"), LABEL, None),
    (re.compile(r"  >(?: (?P<said>.*))?"), ADD, OTHER),
    (re.compile(r">(?: (?P<said>.*))?"), ADD, None),
    (re.compile(r"Skipped(?: by the person)?"), SKIP, None),
    (re.compile(r"Note: (?P<said>.+)"), ADD, NOTE),
    (re.compile(r"Note:"), INTO, NOTE),
)
OTHER_LABEL = "Other:"

type Form = tuple[str, str | None, str]


class Said(Frozen, frozen=True, kw_only=True):
    """One answer as its lines say it: the labels picked, his own words for a choice, his
    words for a question in words, his note, whether he skipped it, and each line no form
    reads."""

    picks: tuple[str, ...] = ()
    other: str | None = None
    text: str | None = None
    note: str | None = None
    skipped: bool = False
    faults: tuple[str, ...] = ()


@dataclass
class Fold:
    """The lines read so far, and which part a quoted line goes to."""

    picks: list[str] = field(default_factory=list)
    parts: dict[str, list[str]] = field(default_factory=dict)
    into: str = TEXT
    skipped: bool = False
    faults: list[str] = field(default_factory=list)

    def add(self, part: str, said: str) -> None:
        """Add `said` to the part `part`."""
        self.parts.setdefault(part, []).append(said)

    def label(self, said: str) -> None:
        """A label, or his own words when it is `Other: WORDS`, or `Other:` with his words
        quoted under it."""
        if said == OTHER_LABEL:
            self.parts.setdefault(OTHER, [])
            self.into = OTHER
        elif said.startswith(f"{OTHER_LABEL} "):
            self.add(OTHER, said.removeprefix(f"{OTHER_LABEL} "))
        else:
            self.picks.append(said)

    def line(self, form: Form) -> None:
        """Take one line: what it does, its part, and its words."""
        act, part, said = form
        if act == LABEL:
            self.label(said)
        elif act == INTO:
            self.into = part or TEXT
        elif act == SKIP:
            self.skipped = True
        else:
            self.add(part or self.into, said)


def form_of(line: str) -> Form | None:
    """What `line` does, its part and its words, or None for a line of no form."""
    for pattern, act, part in FORMS:
        found = pattern.fullmatch(line)
        if found is not None:
            said = found.groupdict().get("said") or ""
            return act, part, said.strip()
    return None


def joined(parts: dict[str, list[str]], part: str) -> str | None:
    """The lines of one part as one text, or None when it has none."""
    lines = parts.get(part)
    if lines is None:
        return None
    return "\n".join(lines).strip() or None


def said_of(lines: tuple[str, ...]) -> Said:
    """The answer the lines under one question say."""
    fold = Fold()
    for line in filter(str.strip, lines):
        found = form_of(line)
        if found is None:
            fold.faults.append(f"a line of no answer's form: {line.strip()!r}")
        else:
            fold.line(found)
    return Said(
        picks=tuple(fold.picks),
        other=joined(fold.parts, OTHER),
        text=joined(fold.parts, TEXT),
        note=joined(fold.parts, NOTE),
        skipped=fold.skipped,
        faults=tuple(fold.faults),
    )
