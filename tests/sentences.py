"""The sentences of the guides and the README, and those over the 25 words of a description.

The owner's ruling on the README (`docs/rulings/rulings.md`, "The README, the guides and the
logo"; 2026-11-14, 2026-11-17) gives 25 words at most in a descriptive sentence, as ASD-STE100
does. A sentence over it fails no run: a landing's last line names each one that its diff
changes, as a note (`levels.sentences_named`, `levels.sentence_note`). The guides are the pages
of the site's nav in `zensical.toml`, each a file of `docs/`, and `README.md` is read beside them;
`pages` reads the nav, and tests/words.py counts the words of the same pages through it.

A sentence is one of a paragraph, a list item or a table cell of the prose, which leaves out the
front matter, the code blocks, the tags and the targets of the links. A bold run at the start of
a paragraph or a list item is a lead-in ("**The bar.** An item ...") and counts with no sentence
when words follow it; alone, it is the sentence. A word is a run between spaces with a letter or
a digit in it. It reads only the root it is given, so the test entry and a test case both import
it (each puts `tests/` first on `sys.path`).
"""

import re
import tomllib
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

# The owner's ruling: 25 words at most in a descriptive sentence.
LIMIT = 25
# How many of a long sentence's words its note gives.
FIRST = 5
README = "README.md"
DOCS = "docs"
CONFIG = "zensical.toml"
# A bold run at the start of a paragraph or a list item, with words after it: a lead-in.
LEAD_IN = re.compile(r"^\*\*[^*]+\*\*\s*(?=.*[A-Za-z0-9])")
# The marks a word of a note loses at its ends.
MARKS = '*[]"`_'


@dataclass(frozen=True)
class Long:
    """A sentence over `LIMIT` words: the file it is in, by its path from the root, its count of
    words, and its first `FIRST` words."""

    path: str
    words: int
    first: str


def prose(text: str) -> str:
    """The words a reader reads: no front matter, code block, tag or link target."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"^```.*?^```", "", text, flags=re.DOTALL | re.MULTILINE)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\]\([^)]*\)", "]", text)


def words(text: str) -> int:
    """The count of words of `text`: each run between spaces with a letter or a digit."""
    return len([word for word in text.split() if re.search(r"[A-Za-z0-9]", word)])


def sentences(text: str) -> list[str]:
    """The sentences of each paragraph, list item and table cell of the prose."""
    found = []
    text = re.sub(
        r"^\|(.+)\|$",
        lambda row: "\n\n" + "\n\n".join(row[1].strip().split(" | ")) + "\n\n",
        prose(text),
        flags=re.MULTILINE,
    )
    blocks = re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.)\s)|\n(?=#)", text)
    for block in blocks:
        joined = re.sub(r"^(?:[-*]|\d+\.)\s+", "", " ".join(block.split()))
        joined = LEAD_IN.sub("", joined)
        found += re.split(r"(?<=[.!?;])\s+(?=[A-Z`\"*\[(/])", joined)
    return [sentence for sentence in found if sentence]


def long_of(path: str, text: str) -> list[Long]:
    """Each sentence of `text`, the file `path`, over `LIMIT` words, in the order of the file."""
    return [
        Long(path, words(sentence), first_words(sentence))
        for sentence in sentences(text)
        if words(sentence) > LIMIT
    ]


def first_words(sentence: str) -> str:
    """The first `FIRST` words of `sentence`, without the marks of bold, a link or code."""
    shown = (word.strip(MARKS) for word in sentence.split())
    return " ".join([word for word in shown if word][:FIRST])


def pages(root: Path) -> list[str]:
    """The paths from `root` of the pages of the site's nav, each a file of `docs/`, in the
    nav's order: the one reader of the nav, for the 25-word note here and for the guides' word
    counts of tests/words.py.

    An entry with no page table makes the nav unreadable.
    """
    config = tomllib.loads((root / CONFIG).read_text(encoding="utf-8"))
    found = []
    for entry in config["project"]["nav"]:
        if not isinstance(entry, dict) or not entry:
            raise ValueError(f"{CONFIG}: the entry {entry!r} needs a page table")
        found.append(f"{DOCS}/{next(iter(entry.values()))}")
    return found


def guides(root: Path) -> list[str]:
    """The paths from `root` of the pages of the site's nav (`pages`), then `README.md`."""
    return [*pages(root), README]


def long_sentences(root: Path) -> list[Long]:
    """Each sentence over `LIMIT` words of the guides and the README of `root`."""
    return [
        found
        for path in guides(root)
        for found in long_of(path, (root / path).read_text(encoding="utf-8"))
    ]
