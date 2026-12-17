"""The release before reads the Markdown version of an explainer page that this release writes, and
this release reads and folds again a page that the release before wrote
(`docs/plans/2026-12-14-explainer-boxes-keep-column-width.md`, criterion 5; AGENTS.md, "A change
of the form of a record takes two releases").

This release's page carries the look of its folds in a block of its own right after the fold's
end marker (`model/task/explainer_look.py`). This checkout and the release before each fold
the same page of the owner's kind. This checkout folds both pages and one saved without the
look again, as "Check your read" does. The code of the release `BEFORE` of
`tests/unit/store/before.py` then reads each page in a child Python:
`tests/unit/store/before_tree.py` gives the tag's `src` by `git archive`, and the child reads with
that `src` first on its path, as `test_split_read_by_release.py` does. Its `markdown_of`, which
`lem task explainer --read` prints, gives each page's Markdown word for word.
"""

import html
import json
import subprocess
import sys
from typing import TYPE_CHECKING

from lem.model.task import explainer_fold, explainer_look

if TYPE_CHECKING:
    from pathlib import Path

# The page as the skill writes it: its column, then the end of its body.
PAGE = (
    "<!DOCTYPE html>\n<html><head><title>The change</title></head><body>\n"
    '<div class="container"><h2>07 The files</h2><p>Green.</p></div>\n'
    "</body>\n</html>\n"
)
# A first blank line, a marker line, a text-area end and an entity: each comes back word for word.
MARKDOWN = (
    "\n# The change of fix-the-login\n\nGreen.\n\n"
    "<!-- /lem:markdown -->\n`</textarea>` & &amp; in a line\n"
)
AGAIN = "# The change of fix-the-login\n\nNot green:\na check failed\n"
# A page saved before the look, even when both writers now add it.
WITHOUT_LOOK = PAGE.replace(
    "</body>",
    "<!-- lem:markdown -->\n"
    '<details class="lem-markdown">\n'
    "<summary>Markdown for agents</summary>\n"
    '<textarea readonly spellcheck="false">\n'
    f"{html.escape(MARKDOWN)}</textarea>\n"
    "</details>\n<!-- /lem:markdown -->\n</body>",
)
# The start marker of the look's block, as this release writes it after the fold.
LOOK = "<!-- lem:markdown-look -->"
# The child: the tag's own fold of a page, or its read of the Markdown of each page; it stops
# when the `lem` it imported is not the tag's.
CHILD = """
import json
import sys
from pathlib import Path

src = sys.argv[1]
sys.path.insert(0, src)
import lem
from lem.model.task import explainer_fold

if not Path(lem.__file__).resolve().is_relative_to(Path(src).resolve()):
    raise SystemExit(f"the child read lem from {lem.__file__}, not from the tag's {src}")
asked = json.load(sys.stdin)
if "fold" in asked:
    page, markdown = asked["fold"]
    print(json.dumps(explainer_fold.folded(page, markdown)))
else:
    print(json.dumps([explainer_fold.markdown_of(page) for page in asked["read"]]))
"""


def by_tag(src: Path, asked: dict[str, object]) -> object:
    """What the child answers `asked` with the code of the tag's `src`."""
    ran = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CHILD, str(src)],
        input=json.dumps(asked),
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 0, ran.stderr
    return json.loads(ran.stdout)


def test_criterion_5_the_release_before_reads_the_markdown_of_a_page_with_the_look_of_its_folds(
    release_src: Path,
) -> None:
    written = explainer_fold.folded(PAGE, MARKDOWN)
    tagged = by_tag(release_src, {"fold": [PAGE, MARKDOWN]})
    assert isinstance(tagged, str)
    assert LOOK not in WITHOUT_LOOK
    originals = [written, tagged, WITHOUT_LOOK]
    for page in originals:
        assert explainer_fold.markdown_of(page) == MARKDOWN

    replacements = []
    expected = [MARKDOWN] * len(originals)
    for text in (AGAIN, "\n" + AGAIN):
        for original in originals:
            page = explainer_fold.folded(original, text)
            assert explainer_fold.markdown_of(page) == text
            replacements.append(page)
            expected.append(text)
    for page in (written, *replacements):
        assert page.count(explainer_fold.END) == 1
        assert page.count(LOOK) == 1, page
        assert page.count(explainer_look.END) == 1
        assert f"{explainer_fold.END}\n{explainer_look.BLOCK}" in page
        assert page.count("<style>") == page.count("</style>") == 1
        assert (
            page.index(LOOK)
            < page.index("<style>")
            < page.index("</style>")
            < page.index(explainer_look.END)
        )

    read = by_tag(release_src, {"read": originals + replacements})
    assert read == expected
