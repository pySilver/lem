"""Each text for agents stays at or under its ceiling, two times its soft limit
(`docs/plans/2026-12-07-word-limits-are-soft.md`, criteria 1 and 2).

`tests/words.py` counts the texts, reads `word_limits.toml` beside this file and gives the
findings. Each line of the table is a soft limit, and so is its `total`: a text over its limit and
at or under two times it passes, and so does a sum over the total and at or under two times it;
the landing level's last line names such a text when the task changed it. A line or the total goes
up only on the owner's word (`docs/rulings/rulings.md`, "The plan, the build and the tests"); a
new text's line at its count, and the removal of a removed text's line, need no word of his.

The check fails for a text past its ceiling, a text with no limit, a limit with no text and a sum
past the ceiling of the total, with one message for each kind. The cases on a tree in a temporary
folder hold each message and the soft band; the case on the real tree holds the table against the
checkout.
"""

from pathlib import Path

from words import TOTAL, Band, Over, counts, findings, soft, table

ROOT = Path(__file__).resolve().parents[3]
NAP = "skills/lem/stages/nap.md"
PARK = "skills/lem/stages/park.md"


def write(root: Path, name: str, words: int) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(" ".join(["word"] * words) + "\n", encoding="utf-8")


def test_each_text_for_agents_is_within_its_ceiling_and_the_total() -> None:
    assert findings(counts(ROOT), table(ROOT)) == []


def test_a_text_at_two_times_its_limit_passes(tmp_path: Path) -> None:
    write(tmp_path, NAP, 832)
    assert findings(counts(tmp_path), {NAP: 416, TOTAL: 112_118}) == []


def test_a_text_one_word_past_two_times_its_limit_names_the_file_its_count_and_its_ceiling(
    tmp_path: Path,
) -> None:
    write(tmp_path, NAP, 832)
    with (tmp_path / NAP).open("a", encoding="utf-8") as text:
        text.write("Run\n")
    assert findings(counts(tmp_path), {NAP: 416, TOTAL: 112_118}) == [
        (
            "skills/lem/stages/nap.md has 833 words, over its ceiling of 832, two times its "
            "soft limit of 416: remove words from the file: only the owner raises a limit in "
            "`tests/unit/texts/word_limits.toml`"
        )
    ]


def test_a_text_with_no_limit_is_named_and_a_line_over_its_count_is_kept(
    tmp_path: Path,
) -> None:
    # A split: nap.md keeps 426 words against its line of 416, and its notes go to a new file.
    write(tmp_path, NAP, 426)
    write(tmp_path, "skills/lem/stages/nap-notes.md", 40)
    limits = {NAP: 416, TOTAL: 112_118}
    assert findings(counts(tmp_path), limits) == [
        (
            "skills/lem/stages/nap-notes.md is a text with no limit, at 40 words: add its line "
            "to `tests/unit/texts/word_limits.toml` at its count, and lower the line of each "
            "text its words came from to that text's count where the count is under the line; "
            "where the count is over the line, keep the line, since only the owner raises a "
            "limit; the test's `total` holds the sum"
        )
    ]


def test_a_limit_whose_file_is_gone_is_named(tmp_path: Path) -> None:
    write(tmp_path, "agents/lem-builder.md", 2_434)
    limits = {"agents/lem-builder.md": 2_434, NAP: 416, TOTAL: 112_118}
    assert findings(counts(tmp_path), limits) == [
        (
            "skills/lem/stages/nap.md has a limit of 416 and no file: remove its line from "
            "`tests/unit/texts/word_limits.toml`"
        )
    ]


def test_texts_at_two_times_the_total_pass(tmp_path: Path) -> None:
    write(tmp_path, NAP, 800)
    write(tmp_path, PARK, 32)
    limits = {NAP: 416, PARK: 40, TOTAL: 416}
    assert findings(counts(tmp_path), limits) == []


def test_texts_one_word_past_two_times_the_total_name_the_sum_and_its_ceiling(
    tmp_path: Path,
) -> None:
    write(tmp_path, NAP, 800)
    write(tmp_path, PARK, 33)
    limits = {NAP: 416, PARK: 40, TOTAL: 416}
    assert findings(counts(tmp_path), limits) == [
        (
            "the texts have 833 words, over the ceiling of 832, two times the total of 416: "
            "remove words from the texts: only the owner raises the total in "
            "`tests/unit/texts/word_limits.toml`"
        )
    ]


def test_the_soft_band_holds_each_text_over_its_limit_to_its_ceiling_and_the_sum(
    tmp_path: Path,
) -> None:
    write(tmp_path, NAP, 436)
    write(tmp_path, PARK, 80)
    write(tmp_path, "skills/lem/stages/new.md", 100)
    write(tmp_path, "skills/lem/stages/land.md", 201)
    write(tmp_path, "agents/lem-builder.md", 10)
    limits = {
        NAP: 416,
        PARK: 40,
        "skills/lem/stages/new.md": 100,
        "skills/lem/stages/land.md": 100,
        TOTAL: 800,
    }
    band = soft(counts(tmp_path), limits)
    # land.md is past its ceiling and lem-builder.md has no limit: both fail, neither is soft.
    assert band == Band({PARK: Over(80, 40), NAP: Over(436, 416)}, Over(827, 800))
    assert (band.texts[NAP].ceiling, band.total.ceiling if band.total else 0) == (
        832,
        1_600,
    )


def test_the_soft_band_has_no_sum_at_or_under_the_total_or_past_its_ceiling(
    tmp_path: Path,
) -> None:
    write(tmp_path, NAP, 416)
    assert soft(counts(tmp_path), {NAP: 416, TOTAL: 416}) == Band({}, None)
    assert soft(counts(tmp_path), {NAP: 416, TOTAL: 207}) == Band({}, None)
