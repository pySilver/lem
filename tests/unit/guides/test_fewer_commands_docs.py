"""The docs of `docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, task 6: a bare `/lem`
gives one line for each thing that waits, the interview and the fast track ask what is the owner's
with Lem's guess, the commands he no longer learns are gone from every page a visitor reads, no
page sets a compaction number, and `/lem hold-merge` is the word that keeps a merge his."""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
NAV = [
    next(iter(entry.values()))
    for entry in tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))[
        "project"
    ]["nav"]
]
# The commands and words criterion 7 removes, as a page for the owner would name them.
GONE = re.compile(
    r"/lem (?:park|be-careful|standard-track|status <task>)\b|lem task park|lem picker"
    r"|task picker|keymap line|lem serve (?:peers|stop)|show me (?:ABC-12|issue)"
    r"|which computers are joined|stop the board's server|as the reviewer here",
    re.IGNORECASE,
)
FAST_LINE = '"I read this as one plain change, not careful: the fast track. Go? (y / n / careful)"'


def text(name: str) -> str:
    """The text of `name` under `docs/`, its whitespace made single spaces."""
    return " ".join((DOCS / name).read_text(encoding="utf-8").split())


def part(name: str, start: str, end: str) -> str:
    """The part of the page `name` from `start` up to `end`."""
    whole = text(name)
    first = whole.index(start)
    return whole[first : whole.index(end, first)]


def visitor_pages() -> dict[str, str]:
    """Each page a visitor reads: the pages of the site, `README.md` and the landing page."""
    pages = {name: text(name) for name in NAV}
    pages["README.md"] = (ROOT / "README.md").read_text(encoding="utf-8")
    for page in (ROOT / "landing").rglob("*.html"):
        pages[str(page.relative_to(ROOT))] = page.read_text(encoding="utf-8")
    return pages


def test_criterion_1_a_bare_lem_is_one_line_for_each_thing_that_waits() -> None:
    (row,) = [
        line
        for line in (DOCS / "index.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("| `/lem` |")
    ]
    assert "one line for each thing" in row
    assert "where you answer it" in row
    assert "the board" not in row
    waits = part("when-lem-needs-you.md", "## What waits for you", "The most urgent")
    assert "Each thing that waits for you is one line: the task, what waits" in waits
    assert '"Nothing waits for you."' in waits
    assert "for the board" not in waits


def test_criterion_2_the_interview_asks_careful_and_the_stop_first_with_lems_guess() -> (
    None
):
    first = part("flow.md", "1. **Interview, if needed.**", "Then the interview")
    assert '"Careful (a talk on the plan before any code, and the full review' in first
    assert (
        '"Stop after the plan for your read, or build?" has the guess stop after the plan'
        " when the request sets a design, else build" in first
    )
    assert "keeps the three guesses" in first
    assert "The pull request says your three answers." in first


def test_criterion_4_the_fast_track_asks_its_one_line_before_the_builder() -> None:
    fast = part("flow.md", "## The fast track", "## The standard track")
    assert FAST_LINE in fast
    assert (
        '"careful" keeps the one builder and gives the change the full review' in fast
    )
    assert "not green, and you merge it" in fast
    assert "The pull request says each answer" in fast
    assert "Nothing waits for you" not in part(
        "index.md", "## How a task goes", "```mermaid"
    )


def test_criterion_7_no_page_a_visitor_reads_names_a_command_that_went() -> None:
    named = {
        name: GONE.findall(page)
        for name, page in visitor_pages().items()
        if GONE.search(page)
    }
    assert named == {}


def test_criterion_9_no_page_sets_a_compaction_number() -> None:
    (row,) = [
        line
        for line in (DOCS / "settings.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("| `handoff.tokens` |")
    ]
    assert "no effect" in row
    assert "`lem doctor` names it as a note" in row
    assert "600,000" not in text("flow.md")
    assert "handoff.tokens" not in text("flow.md")


def test_criterion_10_agdoc_is_no_tool_that_lem_doctor_checks() -> None:
    assert "agdoc" not in text("install.md")
    agents = " ".join((ROOT / "AGENTS.md").read_text(encoding="utf-8").split())
    tools = agents[agents.index("A tool with its own life") :]
    assert "agdoc" not in tools[: tools.index("never copied in")]


def test_criterion_11_hold_merge_keeps_a_merge_his_and_i_review_is_its_old_name() -> (
    None
):
    for name in ("index.md", "settings.md", "merge.md"):
        assert "/lem hold-merge" in text(name), name
    olds = {
        name: page.count("i-review")
        for name, page in visitor_pages().items()
        if "i-review" in page
    }
    assert olds == {"merge.md": 1}
    assert (
        "`/lem i-review <task>` still does the same, and Lem gives you its new name"
        in text("merge.md")
    )
