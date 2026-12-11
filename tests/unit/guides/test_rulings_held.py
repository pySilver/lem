"""Two of the owner's rulings on what Lem is, each held by the place that says it: the package
keeps the command `lem`, and release, last-tag and another person's review stay off the core,
on the backlog's list of add-ons."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
SKILLS = ROOT / "skills"


def text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_the_command_keeps_the_name_lem() -> None:
    project = tomllib.loads(text("pyproject.toml"))
    assert project["project"]["scripts"]["lem"] == "lem.__main__:main"


def test_release_last_tag_and_another_persons_review_left_the_core_for_the_add_on_list() -> (
    None
):
    assert (DOCS / "backlog/add-ons-after-the-core.md").is_file()
    stages = {path.stem for path in (SKILLS / "lem/stages").glob("*.md")}
    assert not stages & {"release", "last-tag", "review-pr"}
