"""The criteria and decision texts of the plugin use the commands of the tree."""

import pytest

from lem.kernel import paths
from unit.cli import reading, shapes

TEXTS = (
    "skills/lem/stages/interview.md",
    "skills/lem/stages/plan.md",
    "skills/lem/stages/build.md",
    "skills/lem/stages/talk.md",
    "skills/lem/stages/ladder.md",
    "skills/lem/stages/breaker.md",
    "skills/lem/prompts/lead.md",
    "skills/lem/prompts/defender.md",
    "skills/lem/prompts/reviewer.md",
    "skills/lem/prompts/writing.md",
    "skills/lem/templates/handoff.md",
    "skills/lem/templates/breaker.md",
    "agents/lem-builder.md",
    "skills/lem-gate/SKILL.md",
    "skills/lem-gate/references/judge.md",
    "skills/lem-interview-me/SKILL.md",
    "skills/lem-dialectic/SKILL.md",
    "skills/lem-root-cause/SKILL.md",
)
TREE = shapes.tree()


def test_the_builder_declares_its_model_and_effort_with_no_tool_limit() -> None:
    text = (paths.root() / "agents/lem-builder.md").read_text(encoding="utf-8")
    manifest = text.split("---", 2)[1].splitlines()
    fields = dict(line.split(": ", 1) for line in manifest if line)
    assert fields["name"] == "lem-builder"
    assert fields["model"] == "opus"
    assert fields["effort"] == "high"
    assert "tools" not in fields
    assert "disallowedTools" not in fields


@pytest.mark.parametrize("name", TEXTS)
def test_each_text_of_the_step_is_carried_in_the_new_form(name: str) -> None:
    path = paths.root() / name
    text = path.read_text(encoding="utf-8")
    old = [
        line.text
        for line in reading.lines_of(text, name)
        if reading.verdict(line, TREE)
    ]
    assert old == []
    assert not reading.marked(text)
    assert "lem project" not in text


def test_the_breaker_waits_for_his_word_when_the_talk_leaves_no_decision() -> None:
    path = paths.root() / "skills/lem/stages/breaker.md"
    text = " ".join(path.read_text(encoding="utf-8").split())
    _, branch = text.split("**He leaves the talk with no decision**", 1)
    assert "leave the breaker on the record" in branch
    assert "his help, park or drop" in branch


# Each ruling of the owner that one of the step's texts carries, by the ruling's id, with the
# text and the words of it that hold the ruling.
RULINGS = (
    (
        "a-full-change-has-one-approval",
        "skills/lem/stages/interview.md",
        "he says yes once",
    ),
    (
        "a-plan-may-end-with-a-documentation-task",
        "skills/lem/stages/plan.md",
        "documentation task, last, when the change makes a document false",
    ),
    (
        "each-task-of-a-plan-gets-a-fresh-builder",
        "skills/lem/stages/build.md",
        "Each task of the plan gets a fresh builder",
    ),
    (
        "every-project-of-lem-has-personas",
        "skills/lem/stages/interview.md",
        'persona panel\'s "Reading acceptance criteria" mode',
    ),
    (
        "lem-brings-its-own-builder-agent",
        "agents/lem-builder.md",
        "model: opus effort: high",
    ),
    (
        "most-requests-have-an-interview",
        "skills/lem/stages/interview.md",
        "Each question carries your own guess, first among its options",
    ),
    (
        "the-build-asks-him-nothing",
        "skills/lem/stages/ladder.md",
        "nothing of a build waits for him",
    ),
    (
        "the-personas-read-first",
        "skills/lem/stages/interview.md",
        "Show them in the conversation, and start the personas' read in the same moment",
    ),
    (
        "the-plan-talk-is-a-pair",
        "skills/lem/stages/talk.md",
        "Companion is closed once discussion is done",
    ),
    (
        "the-plan-talk-is-predictably-short",
        "skills/lem/stages/talk.md",
        "The list closes with the reviewer's first turn.",
    ),
    (
        "the-question-gate-stays-hidden",
        "skills/lem-gate/SKILL.md",
        "it should stay as hidden feature",
    ),
    (
        "the-session-s-answers-to-his-notes",
        "skills/lem/stages/plan.md",
        "this task builds on what another task changes",
    ),
    (
        "two-builders-of-one-plan",
        "agents/lem-builder.md",
        "Never stage a path that is not your task's",
    ),
    (
        "when-the-personas-flag-a-criterion",
        "skills/lem/stages/interview.md",
        "as a rewrite of the personas' that keeps its rule is taken",
    ),
)


@pytest.mark.parametrize(
    ("ruling", "name", "words"), RULINGS, ids=[one[0] for one in RULINGS]
)
def test_each_ruling_the_step_carries_is_in_its_text(
    ruling: str, name: str, words: str
) -> None:
    text = " ".join((paths.root() / name).read_text(encoding="utf-8").split())
    assert words in text, ruling


def words_of(name: str) -> str:
    """The text of NAME with each run of whitespace as one space."""
    return " ".join((paths.root() / name).read_text(encoding="utf-8").split())


def scout_return() -> str:
    """The numbered list of what the scout returns, from `skills/lem/prompts/scout.md`."""
    text = words_of("skills/lem/prompts/scout.md")
    _, returned = text.split("Return, as short lines", 1)
    returned, _ = returned.split("No design, no plan, no recommendation", 1)
    return returned


def interview_step(first: str, after: str) -> str:
    """The text of `skills/lem/stages/interview.md` from FIRST up to AFTER."""
    text = words_of("skills/lem/stages/interview.md")
    _, step = text.split(first, 1)
    step, _ = step.split(after, 1)
    return step


def test_the_scout_reports_the_nearest_code() -> None:
    returned = scout_return()
    assert "The nearest code that already does what the request asks" in returned
    assert "its file, its symbol and why it matches" in returned
    assert "When you found none, one line that says so and where you looked" in returned


def test_the_scout_reports_what_was_tried_there_before() -> None:
    returned = scout_return()
    assert (
        "`git log` there, each revert, removed function or change taken back, with its "
        "commit, its day and its subject line"
    ) in returned
    assert "give that commit's day and subject too" in returned
    assert "When you found nothing tried before, one line that says so" in returned


def test_the_nearest_code_is_the_guess_of_the_open_question_it_affects() -> None:
    step = interview_step("2. **The interview**", "3. **The directions.**")
    assert (
        "it is the guess of the question on what it affects, first among its options, only "
        "while that question is still open, never a question of its own"
    ) in step
    assert (
        "The question's own prompt, not only a `Why:` line or an option, names its file and "
        "its symbol, what that code does in a few words"
    ) in step
    assert "a yes makes it a direction the plan follows" in step
    assert "Nothing holds the question open for the report" in step
    assert (
        "ask nothing more, and the find stays in `scout.md`, which the lead reads"
        in step
    )


def test_his_yes_to_the_guess_is_a_direction() -> None:
    step = interview_step("3. **The directions.**", "4. **The criteria**")
    assert (
        "His yes to the guess of the nearest code (step 2) is a direction too: write it into "
        "`directions.md` with his yes"
    ) in step


def test_a_guess_nobody_confirmed_is_a_decision_of_lems() -> None:
    step = interview_step("3. **The directions.**", "4. **The criteria**")
    assert (
        "A guess nobody confirmed is no direction and stays out of `directions.md`"
        in step
    )
    assert (
        "its decision of Lem's names the file and the symbol of the code it rests on"
    ) in step
    assert "`lem ask put` logs it from that prompt" in step
    assert (
        'log it with `lem decisions log SLUG --by lem --what "THE QUESTION"'
    ) in step
    assert "the question in the same words" in step
    assert (
        "That prompt's \"a yes\" is his yes: Lem's pick of it makes no direction"
        in step
    )
