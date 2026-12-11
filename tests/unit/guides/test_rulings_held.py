"""The owner's rulings on what Lem is and on its README, guides and logo, each held by the place
that says it: the guides, the README, AGENTS.md, the skills and the package."""

import re
import tomllib
from pathlib import Path

from unit.guides.test_install import tool_groups

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
SKILLS = ROOT / "skills"
# The skills Lem ships, each named lem-NAME and called as /lem NAME.
SHIPPED = {
    "lem",
    "lem-ask-expert",
    "lem-brainstorm",
    "lem-dialectic",
    "lem-gate",
    "lem-github",
    "lem-interview-me",
    "lem-linear",
    "lem-panel",
    "lem-root-cause",
}
# "Opinionated": what the owner put out of scope, and the core's leavers, as a skill's name.
OUT_OF_SCOPE = re.compile(
    r"peer-planning|activation|language-server|output-style|clipboard|writing-style"
    r"|release|last-tag|annotate|backlog"
)
# The names of the markup recipe that Lem neither requires, recommends nor calls.
WEBREV = re.compile(r"web-?rev|web review", re.IGNORECASE)


def text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def flat(path: str) -> str:
    return " ".join(text(path).split())


def guides() -> list[Path]:
    config = tomllib.loads(text("zensical.toml"))
    return [DOCS / next(iter(entry.values())) for entry in config["project"]["nav"]]


def test_the_command_keeps_the_name_lem() -> None:
    project = tomllib.loads(text("pyproject.toml"))
    assert project["project"]["scripts"]["lem"] == "lem.launch:lem"


def test_claude_code_and_agterm_first_and_codex_for_reviews() -> None:
    harness = {path.name for path in (SKILLS / "lem/harness").iterdir()}
    assert harness == {"README.md", "claude-code.md", "claude-code"}
    groups = tool_groups(text("docs/install.md"))
    assert "[Codex](https://github.com/openai/codex)" in groups["Recommended"]
    assert "Lem needs [agterm](https://agterm.com)" in text("docs/index.md")


def test_opinionated_no_shipped_skill_is_out_of_scope_and_the_set_is_the_ten() -> None:
    names = {path.name for path in SKILLS.iterdir() if (path / "SKILL.md").is_file()}
    assert names == SHIPPED
    assert [name for name in names if OUT_OF_SCOPE.search(name)] == []


def bullet(path: str, head: str) -> str:
    """The bullet of `path` that opens with `head` in bold, its lines joined by one space."""
    after = text(path).split(f"\n- **{head}", 1)[1]
    return " ".join(after.split("\n- ", 1)[0].split())


def test_release_last_tag_and_another_persons_review_left_the_core_for_the_add_on_list() -> (
    None
):
    assert (DOCS / "backlog/add-ons-after-the-core.md").is_file()
    stages = {path.stem for path in (SKILLS / "lem/stages").glob("*.md")}
    assert not stages & {"release", "last-tag", "review-pr"}


def test_three_commands_are_no_commands_of_his_backlog_is_required_and_webrev_is_not() -> (
    None
):
    required = tool_groups(text("docs/install.md"))["Required"]
    for recipe in ("mailbox-chat", "backlog skill"):
        assert f"- [{recipe}](" in required
    places = [
        *DOCS.glob("*.md"),
        ROOT / "README.md",
        ROOT / "AGENTS.md",
        *(ROOT / "landing").iterdir(),
        *(path for path in SKILLS.rglob("*") if path.is_file()),
        *(ROOT / "src").rglob("*.py"),
    ]
    named = [
        path
        for path in places
        if WEBREV.search(path.read_bytes().decode(errors="replace"))
    ]
    assert named == []
    for path in guides():
        assert "/lem annotate" not in path.read_text(encoding="utf-8"), path
        assert "lem-backlog" not in path.read_text(encoding="utf-8"), path


def test_the_shipped_skills_start_only_for_lem() -> None:
    for name in SHIPPED - {"lem"}:
        head = (
            (SKILLS / name / "SKILL.md")
            .read_text(encoding="utf-8")
            .split("\n---", 1)[0]
        )
        assert "disable-model-invocation: true" in head, name
    assert "plain words also start a\nskill" in text("docs/index.md")


def test_the_rules_of_a_project_and_another_programs_settings_stay_where_they_are() -> (
    None
):
    harness = flat("skills/lem/harness/claude-code.md")
    assert "Claude Code loads `.claude/rules/` by itself" in harness
    assert "`.revmux`, that tool's own" in flat("skills/lem/stages/init.md")
    for path in (*SKILLS.rglob("*.md"), *guides()):
        words = path.read_text(encoding="utf-8")
        assert not re.search(r"(mv|ln -s|git mv)\s+\.(claude/rules|revmux)", words), (
            path
        )
