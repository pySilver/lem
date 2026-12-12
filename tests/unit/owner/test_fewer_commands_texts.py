"""The stage texts of `docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, task 4: the
first questions of an interview and the fast track's one line ask what is the owner's with Lem's
guess, a bare `/lem` says the lines of `lem waiting`, and the commands he no longer learns are gone
from every text for agents."""

import re
from typing import TYPE_CHECKING

from lem.kernel import paths
from lem.model.decisions import marks

if TYPE_CHECKING:
    from pathlib import Path

SKILL = paths.root() / "skills" / "lem"
# The commands and words criterion 7 removes, as a text for agents would name them.
GONE = re.compile(
    r"/lem (?:park|be-careful|standard-track)\b|/lem status (?:<task>|SLUG|OTHER)"
    r"|lem task park|lem picker|task picker|lem serve (?:peers|stop)|handoff\.tokens"
    r"|CLAUDE_CODE_AUTO_COMPACT_WINDOW|show me MBZ-12|seats\.NAME"
)
FAST_LINE = '"I read this as one plain change, not careful: the fast track. Go? (y / n / careful)"'


def text(name: str) -> str:
    """The text of `name` under the skill `lem`, its whitespace made single spaces."""
    return " ".join((SKILL / name).read_text(encoding="utf-8").split())


def between(name: str, start: str, end: str) -> str:
    """The part of `name` from `start` up to `end`."""
    whole = text(name)
    first = whole.index(start)
    return whole[first : whole.index(end, first)]


def table_rows(name: str = "commands.md") -> list[str]:
    """The rows of the tables of `name`: the subcommands' table of `commands.md`, or the tables
    of the states and holds of `SKILL.md`."""
    return [
        line
        for line in (SKILL / name).read_text(encoding="utf-8").splitlines()
        if line.startswith("| ")
    ]


def first_questions() -> str:
    """The first questions of the interview, step 2 of `stages/interview.md`."""
    return between(
        "stages/interview.md",
        "2. **The interview.**",
        "**The questions on the thing.**",
    )


def fast_line() -> str:
    """The fast track's one line, step 4 of `stages/start.md`."""
    return between(
        "stages/start.md", "*The fast track*", "*After his yes to an interview"
    )


def agents_texts() -> list[Path]:
    """Every text for agents: the skills and the builder's standing rules."""
    return [*SKILL.parent.rglob("*.md"), *(SKILL.parents[1] / "agents").rglob("*.md")]


def test_criterion_1_a_bare_lem_says_the_lines_of_lem_waiting_and_none_of_its_own() -> (
    None
):
    bare = between("stages/status.md", "## A bare `/lem`", "## `/lem status`")
    assert "lem waiting" in bare
    assert "Say its `say` as it is, and nothing more" in bare
    assert "no summary" in bare
    assert '"Nothing waits for you."' in bare
    (listed,) = [line for line in table_rows() if line.startswith("| bare `/lem`")]
    assert "writes nothing of its own" in listed
    assert not [
        line
        for line in (*table_rows("SKILL.md"), *table_rows())
        if line.startswith("| `status <task>`")
    ]


def test_criterion_1_the_fast_tracks_one_line_waits_on_record_so_a_bare_lem_lists_it() -> (
    None
):
    fast = fast_line()
    held = '--then fast --wait request --question "I read this as one plain change'
    assert held in fast
    assert fast.index(held) < fast.index("ask it in this session")
    lifted = "the read again with no `--wait` lifts the hold"
    assert fast.index(held) < fast.index(lifted) < fast.index('- "y":')
    assert "then the read again, the move, and the builder starts" in fast
    moved = between("stages/start.md", "3. **The state**", "4. **Who builds.**")
    assert "On the fast track the move comes after his answer" in moved
    read = between(
        "stages/new.md", "- the fast track: its read", "- the standard track from"
    )
    assert "lem task move SLUG building" not in read
    taken = between("prompts/session.md", "- **The shape**", "- **A queued task**")
    assert "whose shape's `then` is `fast`" in taken


def test_criterion_2_the_interview_asks_careful_and_the_stop_first_with_lems_guess() -> (
    None
):
    asked = first_questions()
    careful = "Careful? Lem's guess: no"
    stop = "Stop after the plan for your read, or build? Lem's guess: build"
    assert asked.index(careful) < asked.index(stop)
    assert asked.index("Recommended: Not careful") < asked.index("Recommended: Build")
    assert "before any question on what the thing is" in asked
    assert "One answer of his that keeps the guesses" in asked
    assert '--chose "careful until its merge"' in asked
    assert "`--plan-only` for the stop, `--build` for build" in asked
    assert "The pull request lists his two answers as his decisions." in asked


def test_criterion_3_his_not_careful_takes_the_topics_off_and_the_plan_and_review_still_call() -> (
    None
):
    asked = first_questions()
    assert '"not careful" with `--chose "not careful"`' in asked
    assert 'none for "not careful", which takes the read\'s topics off' in asked
    assert "`stages/plan.md`, step 2" in asked
    assert "the review reads the diff against them" in asked
    assert "the pull request says his answer and why it became careful" in asked


def test_criterion_4_a_fast_read_asks_its_one_line_before_its_builder_starts() -> None:
    fast = fast_line()
    assert fast.index(FAST_LINE) < fast.index("The builder: `spawn-builder`")
    assert '- "y": `lem decisions log SLUG --by owner --what "the track"' in fast
    assert '- "careful": the track as for "y"' in fast
    assert "its pull request is not green, so its merge is his" in fast
    assert '- "n": the standard track' in fast
    assert (
        '"SLUG: careful by your word. One agent, the full review, then your merge."'
        in fast
    )
    request = text("stages/new.md")
    assert (
        "then `stages/start.md`, step 4, which asks the fast track's one line"
        in request
    )
    assert "Fast track, not careful. (y / n / careful)" in request


def test_criterion_5_an_autonomous_task_takes_each_guess_and_logs_it_as_lems() -> None:
    alone = between(
        "stages/interview.md", "**Without him.**", "2. The criteria of step 4"
    )
    assert "The first two of step 2 are such questions" in alone
    assert '--what "the stop after the plan" --chose "build"' in alone
    assert '`--chose "not careful"`' in alone
    assert "as decisions of Lem's" in alone
    assert (
        "An autonomous task asks nothing here: it takes the fast track and not careful, "
        "each logged with `--by lem`"
    ) in fast_line()


def test_criterion_6_the_first_line_names_no_command_and_his_words_make_it_careful() -> (
    None
):
    request = text("stages/new.md")
    assert "Wrong read? /lem" not in request
    assert "Wrong read? Say so here." in request
    assert "Wrong read? Say so, and name readme-receive-typo." in request
    his = between("commands.md", "**His careful word.**", "**The standard track.**")
    assert '"make it careful"' in his
    assert "The session says so back in one line." in his
    careful = between("stages/correct.md", "## His careful word", "## hold-merge")
    assert "`SLUG: careful until its merge, by your word." in careful
    assert "the pull request says that he made it careful" in careful


def test_criterion_7_no_text_for_agents_names_a_command_he_no_longer_learns() -> None:
    named = [
        path.relative_to(SKILL.parents[1]).as_posix()
        for path in agents_texts()
        if GONE.search(path.read_text(encoding="utf-8"))
    ]
    assert named == []
    heads = [
        line.split("|")[1].strip() for line in (*table_rows("SKILL.md"), *table_rows())
    ]
    for gone in ("`be-careful`", "`park`", "`status <task>`"):
        assert not [head for head in heads if head.startswith(gone)], gone
    skill = text("SKILL.md") + " " + text("commands.md")
    for part in (
        "**A ticket to see.**",
        "**A seat.**",
        "**The joined computers.**",
        "**The server's stop.**",
    ):
        assert part not in skill, part
    aside = between("commands.md", "**A task set aside.**", "### When his words")
    assert "/lem drop gift-note-in-export ends it." in aside


def test_criterion_8_a_parked_task_resumes_and_a_breaker_offers_help_and_drop() -> None:
    park = text("stages/park.md")
    assert "**A parked task**, parked with a release before this one" in park
    assert (
        "A parked task begun two or more releases back comes back the same way" in park
    )
    breaker = text("stages/breaker.md")
    assert "one of two ways: he helps" in breaker
    assert '"The answers to breaker N are its options and drop."' in breaker
    callout = text("templates/breaker.md")
    assert "Help with the choice below, or `/lem drop SLUG`." in callout
    (held,) = [
        line for line in table_rows("SKILL.md") if line.startswith("| `breaker`")
    ]
    assert "his help or his drop" in held


def test_criterion_11_hold_merge_is_the_word_and_i_review_still_reaches_it() -> None:
    held = between("stages/correct.md", "## hold-merge", "## A word to go alone")
    assert "`/lem i-review`, its old name, still works in this release" in held
    assert "its name is `/lem hold-merge` now" in held
    assert f'--what "{marks.REVIEW}" --chose "{marks.REVIEWER}"' in held
    old_word = {
        path.relative_to(SKILL.parents[1]).as_posix()
        for path in agents_texts()
        if "i-review" in path.read_text(encoding="utf-8")
    }
    assert old_word == {"skills/lem/commands.md", "skills/lem/stages/correct.md"}
    assert '(`stages/correct.md`, "hold-merge")' in text("stages/land-owner.md")
