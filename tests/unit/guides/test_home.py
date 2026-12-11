"""The landing page of the site, at its root, landing/index.html by hand: the install lines of
the install guide, the way into each page of the docs and no guide text of its own."""

import re
import tomllib
from html import unescape
from typing import TYPE_CHECKING

from unit.guides import built

if TYPE_CHECKING:
    from pathlib import Path

ROOT = built.ROOT
INSTALL = (
    "brew install pySilver/tap/lem",
    "claude plugin marketplace add pySilver/lem --scope project",
    "claude plugin install lem@lem --scope project",
)
# The landing page holds the pitch, the install and the names of the guides: 190 words on
# 2026-11-27, 231 on 2026-12-07 with the line on a decision. One paragraph of a guide on it would
# take it over this bound.
LANDING_WORDS = 240
CONFIG = tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))
NAV = [next(iter(entry.values())) for entry in CONFIG["project"]["nav"]]


def home(site: Path) -> str:
    return (site / "index.html").read_text(encoding="utf-8")


def article(site: Path) -> str:
    """The visible words of the docs' first page, with no tag."""
    text = home(site).split('<article class="md-content__inner md-typeset">', 1)[1]
    text = text.split("</article>", 1)[0]
    text = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", text, flags=re.DOTALL)
    text = re.sub(r'<a class="headerlink"[^>]*>.*?</a>', "", text)
    text = re.sub(r"</?(?:a|code|b|strong|em|span)\b[^>]*>", "", text)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def visible(page: str) -> str:
    """The visible words of a page's body, with no tag, script or style."""
    text = page.split("<body", 1)[1]
    text = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", text, flags=re.DOTALL)
    text = re.sub(r"</?(?:a|code|b|strong|em|span)\b[^>]*>", "", text)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def install_lines_of_the_guide() -> list[str]:
    """The lines of the bash blocks of the section "Install" of docs/install.md."""
    text = (ROOT / "docs/install.md").read_text(encoding="utf-8")
    section = text.split("\n## Install\n", 1)[1].split("\n## ", 1)[0]
    blocks = re.findall(r"```bash\n(.*?)```", section, flags=re.DOTALL)
    return [line for block in blocks for line in block.splitlines() if line.strip()]


def test_the_landing_pages_install_lines_are_those_of_the_install_guide(
    landing: Path,
) -> None:
    """Each line as its copy button copies it: the text of its code, with the span of an option
    (span.word, which keeps --scope on one line) as plain text."""
    page = home(landing)
    lines = [
        unescape(re.sub(r'</?span(?: class="word")?>', "", line))
        for line in re.findall(
            r'<div class="cmd"><code>(.*?)</code><button class="copy" type="button">Copy</button></div>',
            page,
        )
    ]
    assert lines == install_lines_of_the_guide()
    assert lines == list(INSTALL)


def test_the_landing_page_links_each_page_of_the_docs_and_holds_no_guide_text(
    landing: Path,
) -> None:
    links = {
        tag.attributes["href"]
        for tag in built.read(landing / "index.html").tags
        if tag.name == "a" and "href" in tag.attributes
    }
    docs = {link for link in links if link.startswith("docs/")}
    assert docs == {
        "docs/" if name == "index.md" else f"docs/{name.removesuffix('.md')}/"
        for name in NAV
    }
    for link in docs:
        assert (landing / link / "index.html").is_file(), link
    count = len(
        [word for word in visible(home(landing)).split() if re.search(r"\w", word)]
    )
    assert count <= LANDING_WORDS, count
