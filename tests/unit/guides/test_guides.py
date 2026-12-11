"""The guides of docs/ as the one source of the site: each guide in the nav, and each page of the
nav a guide. A sentence over 25 words fails nothing here: a landing's last line names it as a
note (tests/sentences.py)."""

import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
CONFIG = tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))
NAV = [next(iter(entry.values())) for entry in CONFIG["project"]["nav"]]
# The maintainer's files of docs/ that stay off the site.
OFF_SITE = {"plans", "backlog", "rulings", "free-hour.md"}


def test_each_page_of_the_nav_is_a_file_of_docs_and_each_page_of_docs_is_in_the_nav() -> (
    None
):
    assert NAV[0] == "index.md"
    for name in NAV:
        assert (DOCS / name).is_file(), name
    pages = {path.name for path in DOCS.glob("*.md")} - OFF_SITE
    assert pages == set(NAV)
