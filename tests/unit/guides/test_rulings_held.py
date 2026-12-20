"""Three of the owner's rulings on what Lem is, each held by the place that says it: the package
keeps the command `lem`, release, last-tag and another person's review stay off the core,
and each seat can run on its own agent while agterm and Claude Code stay the default."""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / "skills"


def text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def flat(path: str) -> str:
    return " ".join(text(path).split())


def tool_groups(guide: str) -> dict[str, str]:
    """The tool lists under What you need, by heading."""
    needs = guide.split("## What you need\n", 1)[1]
    tools = needs.split("\n## ", 1)[0]
    groups = re.split(r"^### (.+)\n", tools, flags=re.MULTILINE)
    assert groups[1::2] == ["Required", "Recommended", "Optional"]
    return dict(zip(groups[1::2], groups[2::2], strict=True))


def test_the_command_keeps_the_name_lem() -> None:
    project = tomllib.loads(text("pyproject.toml"))
    assert project["project"]["scripts"]["lem"] == "lem.launch:lem"


def test_each_seat_runs_on_its_own_agent_and_agterm_and_claude_code_stay_the_default() -> (
    None
):
    rulings = flat("docs/rulings/rulings.md")
    head = (
        "Each seat of a task can run on its own agent and model, and agterm and Claude"
    )
    assert f"- **{head} Code stay the default.**" in rulings
    assert '"Yes, but agterm stays the default"' in bullet(
        "docs/rulings/rulings.md", head
    )
    harness = {path.name for path in (SKILLS / "lem/harness").iterdir()}
    assert harness == {
        "README.md",
        "claude-code.md",
        "claude-code",
        "codex.md",
    }
    groups = tool_groups(text("docs/install.md"))
    assert "[Codex](https://github.com/openai/codex)" in groups["Recommended"]
    assert "Lem needs [agterm](https://agterm.com)" in text("docs/index.md")


def bullet(path: str, head: str) -> str:
    """The bullet of `path` that opens with `head` in bold, its lines joined by one space."""
    after = text(path).split(f"\n- **{head}", 1)[1]
    return " ".join(after.split("\n- ", 1)[0].split())


def test_release_last_tag_and_another_persons_review_left_the_core_for_the_add_on_list() -> (
    None
):
    add_ons = {"release", "last-tag", "review-pr", "pr-review"}
    stages = {path.stem for path in (SKILLS / "lem/stages").glob("*.md")}
    skills = {
        path.name.removeprefix("lem-") for path in SKILLS.iterdir() if path.is_dir()
    }
    assert not stages & add_ons
    assert not skills & add_ons
