"""The owner's notes on an attached file, read from his Inbox reply in the form Plannotator
0.29.18 writes them (`attachmentFeedback` of `packages/inbox/attachments.ts`,
`exportLinkedDocAnnotations` and `renderAnnotationEntries` of `packages/ui/utils/parser.ts`, at
the tag `v0.29.18`), and a fault for any other form (the plan of 2026-12-05, task 6)."""

import pytest

from lem.kernel.errors import Fault
from lem.model.asks.file_entries import FileNote
from lem.model.asks.file_notes import notes_on

NAME = "night-2026-12-06-1.md"
HEAD = (
    "# Feedback on the attached files\n\n"
    "The following feedback is on the files you attached, one section per file and "
    "version.\n\n"
)
SKILLS = (
    "**Skills referenced** (the reviewer is asking you to invoke these skills when acting on "
    "this reply):"
)


def part(label: str, count: int, entries: str) -> str:
    pieces = "1 piece" if count == 1 else f"{count} pieces"
    return f"## {label}\n\nI've reviewed this document and have {pieces} of feedback:\n\n{entries}"


def test_each_kind_of_note_on_the_told_file_is_read_with_its_lines_and_words() -> None:
    entries = (
        '### 1. (line 14) Feedback on: "Verdict: filed on 2026-12-07."\n'
        "> too big, split it\n"
        "and say why\n\n"
        '### 2. (lines 20–22) Feedback on: "Wait for the port\n'
        'Retry it"\n'
        "> one of them\n\n"
        '### 3. (line 30) [Needs tests] Feedback on: "Retry the flaky fetch"\n'
        "> Add a test for it.\n\n"
        "### 4. (line 31) Remove this\n"
        "```\n"
        "## night of 2026-12-06 #3\n"
        "```\n"
        "> I don't want this in the document.\n\n"
        "### 5. General feedback about the document\n"
        "> good night\n\n"
        "### Label Summary\n\n"
        "- **Needs tests**: 1\n\n"
    )
    body = f"My words.\n\n{HEAD}{part('.lem/state/told/' + NAME, 5, entries)}---"

    assert notes_on(body, NAME) == (
        FileNote(
            number=1,
            first=14,
            last=14,
            words="Verdict: filed on 2026-12-07.",
            text="too big, split it\nand say why",
        ),
        FileNote(
            number=2,
            first=20,
            last=22,
            words="Wait for the port\nRetry it",
            text="one of them",
        ),
        FileNote(
            number=3,
            first=30,
            last=30,
            words="Retry the flaky fetch",
            text="[Needs tests] Add a test for it.",
        ),
        FileNote(
            number=4,
            first=31,
            last=31,
            words="## night of 2026-12-06 #3",
            text="Remove this",
        ),
        FileNote(number=5, first=None, last=None, words="", text="good night"),
    )


def test_only_the_part_of_the_told_file_is_read_and_the_sent_version_is_the_same_file() -> (
    None
):
    other = part("docs/plan.md", 1, '### 1. (line 2) Feedback on: "x"\n> no\n\n')
    mine = part(
        f"/Users/o/repo/.lem/state/told/{NAME} (the version you sent)",
        1,
        '### 1. (line 9) Feedback on: "y"\n> yes\n\n',
    )
    body = f"{HEAD}{other}{mine}---\n\n# Feedback on the guided review\n\n### 1. no"

    assert notes_on(body, NAME) == (
        FileNote(number=1, first=9, last=9, words="y", text="yes"),
    )
    assert notes_on(body, "night-2026-12-07-1.md") == ()


@pytest.mark.parametrize(
    "after",
    [
        "",
        "\n\n# Feedback on your running app\n\n## http://127.0.0.1:3000 (live site)\n\n---",
        "\n\n# Feedback on the guided review\n\n### 1. no",
        f"\n\n{SKILLS}\n- `split`\n\n---\nname: split\n---\n# Split",
    ],
)
def test_a_rule_or_a_heading_in_his_note_ends_neither_his_note_nor_the_notes_after_it(
    after: str,
) -> None:
    entries = (
        '### 1. (line 14) Feedback on: "Verdict: filed."\n'
        "> Split this.\n"
        "---\n"
        "Keep the tests.\n"
        "# Why\n"
        "because\n"
        "\n"
        "---\n"
        "and the docs\n\n"
        '### 2. (line 20) Feedback on: "Retry it"\n'
        "> one of them\n"
        "---\n"
    )
    body = f"My words.\n\n{HEAD}{part(NAME, 2, entries)}---{after}"

    assert notes_on(body, NAME) == (
        FileNote(
            number=1,
            first=14,
            last=14,
            words="Verdict: filed.",
            text="Split this.\n---\nKeep the tests.\n# Why\nbecause\n\n---\nand the docs",
        ),
        FileNote(
            number=2, first=20, last=20, words="Retry it", text="one of them\n---"
        ),
    )


def test_a_rule_in_his_note_with_a_heading_lem_does_not_know_under_it_is_a_fault() -> (
    None
):
    entries = (
        '### 1. (line 14) Feedback on: "Verdict: filed."\n'
        "> Split this.\n"
        "---\n\n"
        "# Why\n"
        "too big\n\n"
    )
    body = f"{HEAD}{part(NAME, 1, entries)}---"

    with pytest.raises(Fault, match="cannot tell whether his notes end there"):
        notes_on(body, NAME)


def test_his_lines_that_look_like_headings_stay_his_words_and_the_next_file_still_parts() -> (
    None
):
    entries = (
        '### 1. (line 14) Feedback on: "Verdict: filed."\n'
        "> Split this.\n"
        "## Why\n"
        "too big\n"
        "```\n"
        "---\n"
        "## not a part\n"
        "\n"
        "I've reviewed this document and have 1 piece of feedback:\n"
        "```\n"
        "### Steps\n"
        "### 7. later\n"
        "### Label Summary\n"
        "and more\n\n"
        '### 2. (line 20) Feedback on: "Retry it"\n'
        "> one of them\n"
        "**Replies:**\n"
        "- **Reply (owner):** yes\n\n"
        "### Label Summary\n\n"
        "- **Needs tests**: 1\n\n"
    )
    other = part("docs/plan.md", 1, '### 1. (line 2) Feedback on: "x"\n> no\n\n')
    body = f"{HEAD}{part(NAME, 3, entries)}{other}---"

    assert notes_on(body, NAME) == (
        FileNote(
            number=1,
            first=14,
            last=14,
            words="Verdict: filed.",
            text=(
                "Split this.\n## Why\ntoo big\n```\n---\n## not a part\n\n"
                "I've reviewed this document and have 1 piece of feedback:\n```\n"
                "### Steps\n### 7. later\n### Label Summary\nand more"
            ),
        ),
        FileNote(
            number=2,
            first=20,
            last=20,
            words="Retry it",
            text="one of them\n**Replies:**\n- **Reply (owner):** yes",
        ),
    )
    assert notes_on(body, "plan.md") == (
        FileNote(number=1, first=2, last=2, words="x", text="no"),
    )


@pytest.mark.parametrize(
    ("note", "fault"),
    [
        ('### 2. (line 9) Feedback on: "y"\n> mine', "cannot tell his words"),
        (
            "## other.md\n\nI've reviewed this document and have 1 piece of feedback:",
            "cannot tell his words",
        ),
        ("```\nnever closed", "cannot tell where they end"),
    ],
)
def test_a_line_of_his_lem_cannot_tell_from_plannotators_is_a_fault(
    note: str, fault: str
) -> None:
    entries = (
        f'### 1. (line 14) Feedback on: "Verdict: filed."\n> Split this.\n{note}\n\n'
        '### 2. (line 20) Feedback on: "Retry it"\n> one of them\n\n'
    )
    body = f"{HEAD}{part(NAME, 2, entries)}---"

    with pytest.raises(Fault, match=fault):
        notes_on(body, NAME)


def test_a_reply_with_no_notes_on_attached_files_has_none() -> None:
    assert (
        notes_on("Thanks.\n\n## Answers to your questions\n\n### Q1. A\n", NAME) == ()
    )
    assert notes_on("No changes detected.", NAME) == ()


@pytest.mark.parametrize(
    "entries",
    [
        "### 1. (line 4) Feedback in a new form\n> hm\n\n",
        '### 1 (line 4) Feedback on: "x"\n> hm\n\n',
        'A line Plannotator does not write\n\n### 1. (line 4) Feedback on: "x"\n> hm\n\n',
        '### 1. (line 4) Feedback on: "never closed\n> hm\n\n',
        "### 1. (line 4) Remove this\n> hm\n\n",
    ],
)
def test_a_note_in_another_form_is_a_fault_that_names_its_line(entries: str) -> None:
    body = f"{HEAD}{part(NAME, 1, entries)}---"

    with pytest.raises(Fault, match="in a form Lem does not read"):
        notes_on(body, NAME)


def test_a_quote_mark_he_typed_at_the_start_of_a_later_line_of_his_note_stays() -> None:
    entries = (
        '### 1. (line 14) Feedback on: "Verdict: filed."\n'
        "> Split this.\n"
        "> as the review said\n\n"
        "### 2. General feedback about the document\n"
        "> good night\n"
        ">kept\n\n"
    )
    body = f"{HEAD}{part(NAME, 2, entries)}---"

    assert notes_on(body, NAME) == (
        FileNote(
            number=1,
            first=14,
            last=14,
            words="Verdict: filed.",
            text="Split this.\n> as the review said",
        ),
        FileNote(number=2, first=None, last=None, words="", text="good night\n>kept"),
    )


@pytest.mark.parametrize(
    ("heading", "under", "text"),
    [
        ("Feedback on", "> no", "no"),
        ("[Needs tests] Feedback on", "> no", "[Needs tests] no"),
    ],
)
def test_the_marked_words_run_to_their_real_end_when_a_line_of_them_ends_in_a_quote(
    heading: str, under: str, text: str
) -> None:
    entries = f'### 1. (lines 20–21) {heading}: "He said "wait"\nand left"\n{under}\n\n'
    body = f"{HEAD}{part(NAME, 1, entries)}---"

    assert notes_on(body, NAME) == (
        FileNote(
            number=1, first=20, last=21, words='He said "wait"\nand left', text=text
        ),
    )


def test_a_line_of_the_marked_words_that_starts_with_a_quote_mark_stays_in_them() -> (
    None
):
    entries = (
        '### 1. (lines 20–21) Feedback on: "Intro\n> the review said "wait""\n> no\n\n'
    )
    body = f"{HEAD}{part(NAME, 1, entries)}---"

    assert notes_on(body, NAME) == (
        FileNote(
            number=1,
            first=20,
            last=21,
            words='Intro\n> the review said "wait"',
            text="no",
        ),
    )


@pytest.mark.parametrize(
    "entries",
    [
        '### 1. (lines 20–21) Feedback on: "He said "wait"\n> and left"\n> no\n\n',
        '### 1. (lines 20–21) [Needs tests] Feedback on: "He said "wait"\nand left"\n\n',
    ],
)
def test_a_quote_whose_end_two_lines_could_each_be_is_a_fault(entries: str) -> None:
    body = f"{HEAD}{part(NAME, 1, entries)}---"

    with pytest.raises(Fault, match="in a form Lem does not read"):
        notes_on(body, NAME)


def test_a_label_with_no_tip_ends_its_words_on_their_one_closing_line() -> None:
    entries = '### 1. (line 4) [Needs tests] Feedback on: "Retry it"\n\n'
    body = f"{HEAD}{part(NAME, 1, entries)}---"

    assert notes_on(body, NAME) == (
        FileNote(number=1, first=4, last=4, words="Retry it", text="[Needs tests]"),
    )
