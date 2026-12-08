"""The Markdown version of an explainer page, inside the page: a closed `<details>` with a
read-only `<textarea>` before `</body>`, between two marker comments, which the owner opens and
copies and an agent reads (agdoc's form; criterion 6 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`).

The text goes in and comes out word for word. It is escaped with `html.escape`, so no `<` of it
closes the `<textarea>` and no line of it is a marker. One line end follows the `<textarea>` tag,
which an HTML parser drops, so a first blank line of the text survives in the browser; the text's
own line ends stay as they are, a carriage return too. The reader takes the text between the two
markers, drops exactly that one line end and unescapes it. A second fold of the same page
replaces what is between the markers and nothing else.
"""

import html
import re

START = "<!-- lem:markdown -->"
END = "<!-- /lem:markdown -->"
OPEN = '<textarea readonly spellcheck="false">'
CLOSE = "</textarea>"
SUMMARY = "Markdown for agents"
BODY_END = re.compile("</body>", re.IGNORECASE)
HTML_START = re.compile(r"(?:<!doctype\s+html|<html)[\s>]", re.IGNORECASE)
BOM = "\ufeff"
NOT_HTML = "it is no HTML page: it does not open with <!DOCTYPE html> or <html>"
NO_BODY_END = "it has no </body>, before which its Markdown version goes"
EMPTY = "the Markdown version is empty"


def fault(page: str, markdown: str) -> str | None:
    """Why the page `page` cannot take the Markdown `markdown`, or None when it can."""
    if HTML_START.match(page.lstrip(BOM).lstrip()) is None:
        return NOT_HTML
    if BODY_END.search(page) is None:
        return NO_BODY_END
    if not markdown.strip():
        return EMPTY
    return None


def inside(markdown: str) -> str:
    """What goes between the two markers: the fold, with the text escaped."""
    return "".join(
        (
            '\n<details class="lem-markdown">\n',
            f"<summary>{SUMMARY}</summary>\n",
            f"{OPEN}\n{html.escape(markdown)}{CLOSE}\n",
            "</details>\n",
        )
    )


def marked(page: str) -> tuple[int, int] | None:
    """Where the text between the two markers begins and ends, or None when the page has no
    fold."""
    start = page.find(START)
    if start < 0:
        return None
    begin = start + len(START)
    end = page.find(END, begin)
    return None if end < 0 else (begin, end)


def folded(page: str, markdown: str) -> str:
    """The page with `markdown` in its fold: between the markers of a fold it has, else before
    its last `</body>`. The caller checked the page with `fault`."""
    found = marked(page)
    if found is not None:
        begin, end = found
        return page[:begin] + inside(markdown) + page[end:]
    at = [match.start() for match in BODY_END.finditer(page)][-1]
    fold = "".join((START, inside(markdown), END, "\n"))
    return page[:at] + fold + page[at:]


def between_markers(page: str) -> str | None:
    """The text between the page's two markers, or None when it has no fold."""
    found = marked(page)
    if found is None:
        return None
    begin, end = found
    return page[begin:end]


def markdown_of(page: str) -> str | None:
    """The Markdown version a page holds, word for word, or None when it has none."""
    fold = between_markers(page) or ""
    opened = fold.find(OPEN)
    closed = fold.find(CLOSE, opened)
    if opened < 0 or closed < 0:
        return None
    text = fold[opened + len(OPEN) : closed]
    return html.unescape(text.removeprefix("\n"))
