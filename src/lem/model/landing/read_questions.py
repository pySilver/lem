"""The merge agent's questions of "Check your read": the section that may end a review that calls
the owner (`skills/lem/prompts/merge.md`), taken out of the review and shown on his explainer page
alone, after the fold of files and before the fold "Markdown for agents", each answer in a closed
fold of its own (`docs/plans/2026-12-12-merge-explainer-check-your-read.md`).

The read is decided on the whole reply before the section is cut, so the section never changes a
verdict. The reader never refuses: a pair it cannot read is left out, three pairs at most are kept,
and a blank line between `Q:` and `A:`, or an answer of more than one line, still reads. The agent's
text is escaped on the page; the Markdown version, which `explainer_fold` escapes, gets the same
pairs. A second edit of the page replaces the fold of the first, and an edit with no pairs removes
it.
"""

import html
import re

from lem.model.task import explainer_fold

TITLE = "Check your read"
# The owner chose three questions at most on 2026-12-07.
LIMIT = 3
HEADING = re.compile(rf"^##[ \t]+{TITLE}[ \t]*$", re.MULTILINE | re.IGNORECASE)
NEXT = re.compile(r"^#", re.MULTILINE)
QUESTION = re.compile(r"^[ \t]*Q:", re.MULTILINE)
ANSWER = re.compile(r"^[ \t]*A:", re.MULTILINE)
# The heading of the pairs in the page's Markdown version.
MARKDOWN = f"\n\n## {TITLE}\n"
START = "<!-- lem:read-questions -->"
END = "<!-- /lem:read-questions -->"
type Pair = tuple[str, str]
type Questions = tuple[Pair, ...]


def parted(reply: str) -> tuple[str, Questions]:
    """The review without its last "Check your read" section, and the pairs the section holds
    that read; the reply as it is when it has no such section."""
    parts = split_of(reply.replace("\r\n", "\n"))
    if parts is None:
        return reply, ()
    before, body, after = parts
    return joined(before, after), pairs_of(body)


def split_of(text: str) -> tuple[str, str, str] | None:
    """`text` before its last section "Check your read", the section's body, and the text
    after it, from its next heading on; None with no such section."""
    headings = list(HEADING.finditer(text))
    if not headings:
        return None
    heading = headings[-1]
    after = NEXT.search(text, heading.end())
    end = len(text) if after is None else after.start()
    body = text[heading.end() : end]
    return text[: heading.start()], body, text[end:]


def joined(before: str, after: str) -> str:
    """The review's text before the section and after it, one blank line between."""
    kept, rest = before.rstrip(), after.strip()
    return f"{kept}\n\n{rest}\n" if rest else f"{kept}\n"


def pairs_of(section: str) -> Questions:
    """The first three pairs of `section` that read: a question after `Q:` and its answer after
    `A:`, each of one line or more."""
    found = (pair_of(chunk) for chunk in QUESTION.split(section)[1:])
    return tuple(pair for pair in found if pair is not None)[:LIMIT]


def pair_of(chunk: str) -> Pair | None:
    """The question and the answer of the text after one `Q:`, each on one line; None when it has
    no `A:` line, or no words before or after it."""
    answer = ANSWER.search(chunk)
    if answer is None:
        return None
    question = flat(chunk[: answer.start()])
    said = flat(chunk[answer.end() :])
    return (question, said) if question and said else None


def flat(text: str) -> str:
    """The words of `text` on one line."""
    return " ".join(text.split())


def section(pairs: Questions) -> str:
    """The closed fold of the pairs on the page, each answer in a closed fold under its question,
    all of the agent's text escaped. A fold's body is the `details-body` of the look of the
    page's skill, plannotator-visual-explainer, as its fold of files has it; the fold brings no
    style of its own."""
    rows = "".join(
        f"<details><summary>{html.escape(question)}</summary>"
        f'<div class="details-body"><p>{html.escape(answer)}</p></div></details>\n'
        for question, answer in pairs
    )
    return (
        f'{START}\n<details>\n<summary>{TITLE}</summary>\n<div class="details-body">\n'
        f"{rows}</div>\n</details>\n{END}\n"
    )


def answers(pairs: Questions) -> str:
    """The pairs as the page's Markdown version holds them."""
    return "\n\n".join(f"Q: {question}\nA: {answer}" for question, answer in pairs)


def cleared(page: str, markdown: str) -> tuple[str, str]:
    """The page and its Markdown version without the pairs of an earlier edit."""
    start = page.find(START)
    end = page.find(END, start)
    if start < 0 or end < 0:
        return page, markdown
    rest = page[end + len(END) :]
    return page[:start] + rest.removeprefix("\n"), markdown_cleared(markdown)


def markdown_cleared(markdown: str) -> str:
    """The page's Markdown version without the pairs of an earlier edit."""
    kept, heading, _ = markdown.rpartition(MARKDOWN)
    return kept if heading else markdown


def revised(page: str, pairs: Questions) -> str:
    """The page with `pairs` in its fold "Check your read", just before its fold "Markdown for
    agents", and in that fold's text; with no pairs, the page without them. A page with no
    Markdown version is left as it is."""
    markdown = explainer_fold.markdown_of(page)
    if markdown is None:
        return page
    page, markdown = cleared(page, markdown)
    if pairs:
        at = page.find(explainer_fold.START)
        fold = section(pairs)
        page = page[:at] + fold + page[at:]
        said = answers(pairs)
        markdown = f"{markdown}{MARKDOWN}\n{said}\n"
    return explainer_fold.folded(page, markdown)
