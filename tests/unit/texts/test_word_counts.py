"""Each text for agents and each guide page stays at or under its ceiling, two times its soft line
(`docs/plans/2026-12-07-word-limits-are-soft.md`, criteria 1 and 2;
`docs/plans/2026-12-14-docs-pages-keep-their-size.md`, criteria 1 to 3).

`tests/words.py` counts the texts for agents and the guides, the pages of the site's nav, reads
`word_limits.toml` beside this file and gives the findings. Each line of the table is a soft
limit, and so is each `total`, the agent texts' and the guides' in `[guides]`: a text over its
limit and at or under two times it passes, and so does a sum over its total and at or under two
times it; the landing level's last line names such a text when the task changed it, and the
sum when the task changed a text of its kind. A line or a total goes up only on the owner's word
(`docs/rulings/rulings.md`); a new text's line at its count, a new guide page's line at 800 or at
its count when that is higher, and the removal of a removed text's line, need no word of his.

The check fails for a text past its ceiling, a text with no limit, a limit with no text and a sum
past the ceiling of its total, with one message for each kind. The cases on the real tree hold
the table against the checkout, the texts for agents and the guides apart; the guides' case of
counts holds where a page and the guides' sum start to fail, and the case of a scratch tree
holds what a landing's last line names of the guides, through the entry's `soft_band`.
"""

import importlib.util
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

import levels
import words
from sentences import Long
from words import counts, findings, table

if TYPE_CHECKING:
    from collections.abc import Callable
    from types import ModuleType

ROOT = Path(__file__).resolve().parents[3]
# The lines of criterion 2's case: docs/codex.md at the aim, docs/settings.md at its count.
LINES = {"docs/codex.md": 800, "docs/settings.md": 1931, "total": 13432}
# The scratch tree of criterion 3's case: each guide page with its count and its line. The pages
# hold 13,500 words against a total of 13,432; docs/flow.md is over its line too.
PAGES = {
    "docs/merge.md": (1150, 1082),
    "docs/flow.md": (990, 958),
    "docs/settings.md": (11360, 11360),
}
GUIDES_TOTAL = 13432
SOFT = "over the soft word limit: "
ALL_GUIDES = "all guides 13,500 of 13,432, ceiling 26,864"


@pytest.mark.parametrize(
    "found",
    [
        pytest.param(
            lambda: findings(counts(ROOT), table(ROOT)),
            id="texts-for-agents",
        ),
        pytest.param(
            lambda: words.guide_findings(
                words.guide_counts(ROOT), words.guide_table(ROOT)
            ),
            id="guide-pages",
        ),
    ],
)
def test_each_text_has_its_line_and_is_within_its_ceiling_and_the_total(
    found: Callable[[], list[str]],
) -> None:
    assert found() == []


def test_a_guide_page_fails_only_past_two_times_its_line_and_so_do_the_guides() -> None:
    # Criterion 2's case: docs/codex.md at 1,601 words is past its ceiling of 1,600.
    [past] = words.guide_findings(
        {"docs/codex.md": 1601, "docs/settings.md": 1931}, LINES
    )
    assert all(
        value in past for value in ("docs/codex.md", "1,601", "1,600", words.TABLE)
    )
    assert (
        words.guide_findings({"docs/codex.md": 1600, "docs/settings.md": 1931}, LINES)
        == []
    )
    # A new page of the nav with no line: the finding names the line to add, at its count or 800.
    found = {"docs/codex.md": 800, "docs/settings.md": 1931}
    [new] = words.guide_findings({**found, "docs/new.md": 950}, LINES)
    assert '"docs/new.md" = 950' in new
    [small] = words.guide_findings({**found, "docs/new.md": 120}, LINES)
    assert '"docs/new.md" = 800' in small
    # The guides together fail only past two times their total, each page within its ceiling.
    halves = {"docs/a.md": 13432, "docs/b.md": 13432, "total": 13432}
    assert words.guide_findings({"docs/a.md": 13432, "docs/b.md": 13432}, halves) == []
    [summed] = words.guide_findings({"docs/a.md": 13432, "docs/b.md": 13433}, halves)
    assert all(value in summed for value in ("26,865", "26,864"))


def entry(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """The test entry, `tests/__main__.py`, as a module of its own, for its `soft_band`."""
    spec = importlib.util.spec_from_file_location(
        "word_counts_entry", ROOT / "tests/__main__.py"
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


def guides_tree(root: Path) -> None:
    """A checkout at ROOT with the guide pages of `PAGES` in its nav and their lines in the
    table, and no text for agents."""
    nav = ", ".join(f'{{ "{path}" = "{Path(path).name}" }}' for path in PAGES)
    (root / "zensical.toml").write_text(f"[project]\nnav = [{nav}]\n", encoding="utf-8")
    (root / "docs").mkdir()
    for path, (count, _) in PAGES.items():
        (root / path).write_text("word " * count, encoding="utf-8")
    lines = "".join(f'"{path}" = {line}\n' for path, (_, line) in PAGES.items())
    limits = root / words.TABLE
    limits.parent.mkdir(parents=True)
    limits.write_text(
        f"total = 1\n\n[guides]\ntotal = {GUIDES_TOTAL}\n{lines}", encoding="utf-8"
    )


def test_a_landing_names_a_changed_guide_page_over_its_line_last_on_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    guides_tree(tmp_path)
    main = entry(monkeypatch)
    monkeypatch.setattr(main, "ROOT", tmp_path)

    def note(*paths: str) -> str:
        return levels.soft_note(main.soft_band(levels.Diff("origin/main", paths)))

    # Criterion 3's case: the task takes docs/merge.md to 1,150 words and the guides to 13,500.
    # docs/merge.md has a sentence over 25 words, and the soft word note still ends the line.
    long = (Long("docs/merge.md", 37, "Waits for you shows no"),)
    over = main.soft_band(levels.Diff("origin/main", ("docs/merge.md",)))
    line = levels.landing_line([], levels.Choice("origin/main"), 0, over, long)
    assert line.endswith(
        f"; {SOFT}docs/merge.md 1,150 of 1,082, ceiling 2,164; {ALL_GUIDES}"
    ), line
    assert "over the 25-word rule" in line
    # A page over its line that the diff does not change is not named, and the sum is named
    # only when the diff changes a guide page.
    assert note("docs/settings.md") == f"{SOFT}{ALL_GUIDES}"
    assert note("src/x.py") == ""
