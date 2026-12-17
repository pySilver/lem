"""The evidence the early reviewer writes before the checks finish.

The proof of a test waits for the checks. The reviewer's verdict on a criterion without
a test, or the replay of a caught-by line, belongs to the early report itself.
"""

import re
from typing import TYPE_CHECKING

from lem.model.landing import trim_imports, trim_tests

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.model.landing.propose_notes import Part
    from lem.model.landing.review_said import Said
    from lem.records.criterion import Criterion

CAUGHT = re.compile(r"caught by (.+) in `([^`]+)`, run with `([^`]+)`\.?")
# Each test out of reach that the branch adds, as its file and its name: git's answer.
type Added = frozenset[tuple[str, str]]
# Each path a range changes, with its file at the range's start and end (None where absent).
type Texts = dict[str, tuple[bytes | None, bytes | None]]


def plain(text: str) -> str:
    """Compare the words without their inline code marks."""
    return text.replace("`", "").strip()


def bullets(part: Part) -> Iterator[str]:
    """The top-level bullets with their continuations. A sample in a code block supplies
    no field."""
    from markdown_it import MarkdownIt

    for token in MarkdownIt("commonmark").parse("\n".join(part.lines)):
        if token.type == "list_item_open" and token.level == 1 and token.map:
            start, end = token.map
            lines = part.lines[start:end]
            yield " ".join(line.strip() for line in lines)


def fields_of(part: Part) -> dict[str, str]:
    """Each field once, with its own words."""
    fields: dict[str, str] = {}
    for text in bullets(part):
        key, colon, words = text.partition(":")
        if not colon or key in fields:
            return {}
        fields[key] = plain(words)
    return fields


def fields_under(parts: tuple[Part, ...], heading: str) -> dict[str, str]:
    """Take a list of fields only under a single heading of its own."""
    found = [part for part in parts if part.heading == heading]
    return fields_of(found[0]) if len(found) == 1 else {}


def decision(words: str) -> str:
    """A verdict or a disposition needs evidence or a reason after it."""
    call, _, why = words.partition(":")
    return call if why.strip() else ""


def disputed(said: Said, number: int, name: str = "") -> bool:
    """A negative verdict must name the criterion and, for a replay, the test too."""
    criterion = re.compile(rf"\bcriterion {number}\b", re.IGNORECASE)
    test = re.compile(rf"(?<!\w){re.escape(plain(name))}(?!\w)")
    for defect in said.must or ():
        words = plain(f"{defect.title} {defect.where} {defect.what}")
        if criterion.search(words) and (not name or test.search(words)):
            return True
    return False


def replayed(parts: tuple[Part, ...], criterion: Criterion, said: Said) -> bool:
    """A caught-by line has no proof entry. Its replay belongs to this criterion alone."""
    caught = CAUGHT.fullmatch(criterion.no_test or "")
    if caught is None:
        return False
    fields = fields_under(parts, f"## Replay of criterion {criterion.number}")
    output = fields.get("- Tip") and fields.get("- Break")
    if not output or fields.get("- Command") != caught.group(3):
        return False
    if fields.get("- Verdict") == "no":
        return disputed(said, criterion.number, caught.group(1))
    return fields.get("- Verdict") == "yes"


def judged(
    parts: tuple[Part, ...],
    criteria: tuple[Criterion, ...],
    said: Said,
    added: Added,
) -> bool:
    """Each removal can go. Each no-test line has its own verdict."""
    if not removable(criteria, said, added):
        return False
    fields = fields_under(parts, "## No test")
    for criterion in criteria:
        if criterion.no_test is None:
            continue
        if criterion.no_test.startswith("caught by "):
            valid = replayed(parts, criterion, said)
        else:
            valid = supported(fields, criterion.number, said)
        if not valid:
            return False
    return True


def removable(criteria: tuple[Criterion, ...], said: Said, added: Added) -> bool:
    """Each removal names a real criterion and a test the branch adds (`added`, git's
    answer), never a test in the file of a caught-by line, which holds a criterion's proof."""
    numbers = {one.number for one in criteria}
    proofs = set(caught_files(criteria))
    return all(
        test.criterion in numbers
        and plain(test.path) not in proofs
        and (plain(test.path), test.test) in added
        for test in said.out_of_reach
    )


def loses(before: bytes | None, after: bytes | None) -> bool:
    """Whether the file at the base (`before`) holds a test, by its class and name, that the
    file at the tip (`after`) does not: the range moved, renamed or deleted it."""
    return bool(tests_of(before) - tests_of(after))


def tests_of(text: bytes | None) -> frozenset[tuple[str | None, str]]:
    """Each test of a file by its class and name; none for no file or one that is not Python."""
    lined = trim_imports.lined(text)
    if lined is None:
        return frozenset()
    return frozenset(
        (owner, node.name) for owner, node in trim_tests.tests_in(lined.tree)
    )


def adds(before: bytes | None, after: bytes | None, test: str) -> bool:
    """Whether the file at the tip (`after`) holds a test of that name, in any class, and the
    file at the base (`before`) holds none. A file that is not Python adds none: the trim
    takes no such file (`trim_lines.py`)."""
    return holds(after, test) is True and holds(before, test) is False


def holds(text: bytes | None, test: str) -> bool | None:
    """Whether a file holds a test of that name; False with no file, None for a file that is
    not Python."""
    if text is None:
        return False
    lined = trim_imports.lined(text)
    if lined is None:
        return None
    name = trim_tests.parts_of(test)[1]
    places = trim_tests.tests_in(lined.tree)
    return any(node.name == name for _, node in places)


def caught_files(criteria: tuple[Criterion, ...]) -> Iterator[str]:
    """The file of each caught-by line. The branch leaves it as the base has it (step 7 of
    prompts/review.md), so each test in it is on the base, and one is a criterion's proof."""
    for criterion in criteria:
        caught = CAUGHT.fullmatch(criterion.no_test or "")
        if caught is not None:
            yield plain(caught.group(2))


def supported(fields: dict[str, str], number: int, said: Said) -> bool:
    """The merge agent reads the evidence, including observations left unsettled."""
    verdict = decision(fields.get(f"- Criterion {number}", ""))
    if verdict == "no":
        return disputed(said, number)
    return verdict in {"yes", "unsettled"}
