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
    "agents/lem-tester.md",
    "agents/lem-writer.md",
    "skills/lem-gate/SKILL.md",
    "skills/lem-gate/references/judge.md",
    "skills/lem-interview-me/SKILL.md",
    "skills/lem-brainstorm/SKILL.md",
    "skills/lem-dialectic/SKILL.md",
    "skills/lem-root-cause/SKILL.md",
)
TREE = shapes.tree()


# The agents of the plugin that work on a task: the builder, the tester and the writer. The persona
# agent is not one of them: it names no model and reads only. The guard keeps its name, which the
# rulings' history names for the builder.
AGENTS = ("lem-builder", "lem-tester", "lem-writer")


@pytest.mark.parametrize("name", AGENTS)
def test_the_builder_declares_its_model_and_effort_with_no_tool_limit(
    name: str,
) -> None:
    text = (paths.root() / f"agents/{name}.md").read_text(encoding="utf-8")
    manifest = text.split("---", 2)[1].splitlines()
    fields = dict(line.split(": ", 1) for line in manifest if line)
    assert fields["name"] == name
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


# test_the_breaker_waits_for_his_word_when_the_talk_leaves_no_decision went: it pinned two
# phrases of skills/lem/stages/breaker.md and held no ruling, and a change of a word of a stage
# text is no defect (AGENTS.md, "A change to a stage file has no test").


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


# The cases of the scout's report and the interview's guess of the nearest code went:
# test_the_scout_reports_the_nearest_code, test_the_scout_reports_what_was_tried_there_before,
# test_the_nearest_code_is_the_guess_of_the_open_question_it_affects,
# test_his_yes_to_the_guess_is_a_direction and test_a_guess_nobody_confirmed_is_a_decision_of_lems.
# Each pinned sentences of skills/lem/prompts/scout.md or skills/lem/stages/interview.md and held
# no ruling, and a change of a word of a stage text is no defect (AGENTS.md, "A change to a
# stage file has no test"). The criteria and decision texts still use the tree's commands
# (test_each_text_of_the_step_is_carried_in_the_new_form) and carry the rulings above.
