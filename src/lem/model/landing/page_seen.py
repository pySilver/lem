"""The text of the owner's merge page as a person sees it, and whether it holds a line Lem gives it
(`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`, criterion 2 and decision 17).

`lem land explainer --made` keeps no page whose drafts leave out the verdict, a line of its
reasons, the checks line or a decision taken for the owner (`app/landing/explainer_held.py`). It
reads both drafts: the Markdown as it is, and the page as a person sees it, the HTML read by the
standard library's parser with its tags dropped and its entities read. No text counts of a
`script`, a `style` or a `textarea` (the Markdown version that `model/task/explainer_fold.py`
folds into the page lives in a closed `textarea`), nor of an element with the `hidden`
attribute, which no control of the page shows; text in a closed `<details>` fold counts, as he
opens it with a click. Each text has its runs of white space made one space, and its backticks
dropped, since the page shows a name of code in its own font and not between backticks, before
it is searched for each held line, without the list mark `- ` that the pull request's Markdown
puts before it, and the times it holds that line are counted, since two decisions can have one
line.
"""

import re
from html.parser import HTMLParser

# The elements whose text nobody sees on the page, and those that hold no text and have no end
# tag, so that they never open a part of the page.
UNSEEN = frozenset(("script", "style", "textarea"))
HIDDEN = "hidden"
VOID = frozenset(
    (
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "source",
        "track",
        "wbr",
    )
)
SPACES = re.compile(r"\s+")
TICK = "`"
MARK = "- "


class Seen(HTMLParser):
    """The parser that keeps the text of a page that a person sees: each element open now, with
    whether it hides its text, and the text read outside every hidden one."""

    def __init__(self) -> None:
        """A parser that reads each entity as its character."""
        super().__init__(convert_charrefs=True)
        self.opened: list[tuple[str, bool]] = []
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Open the element `tag`, hidden when nobody sees its text or it has `hidden`."""
        if tag in VOID:
            return
        named = {name for name, _ in attrs}
        self.opened.append((tag, tag in UNSEEN or HIDDEN in named))

    def handle_endtag(self, tag: str) -> None:
        """Close the newest open `tag` and each element opened inside it, which HTML closes
        with it; an end with no such element open closes nothing."""
        names = [name for name, _ in self.opened]
        if tag in names:
            self.opened = self.opened[: last_of(names, tag)]

    def handle_data(self, *texts: str, **named: str) -> None:
        """Keep the text the parser gives, by its place or by its name, when no element open
        now hides it."""
        if not any(hides for _, hides in self.opened):
            self.parts.extend((*texts, *named.values()))


def last_of(names: list[str], tag: str) -> int:
    """The place of the last `tag` in `names`, which holds it."""
    return max(place for place, name in enumerate(names) if name == tag)


def flat(text: str) -> str:
    """`text` with its backticks dropped and each run of white space made one space."""
    return SPACES.sub(" ", text.replace(TICK, "")).strip()


def seen(page: str) -> str:
    """The text of the HTML page `page` that a person sees, flat (`flat`)."""
    parser = Seen()
    parser.feed(page)
    parser.close()
    return flat("".join(parser.parts))


def times(text: str, line: str) -> int:
    """How many times the flat text `text` holds the decision's line `line`, without its list
    mark."""
    return text.count(flat(line.removeprefix(MARK)))
