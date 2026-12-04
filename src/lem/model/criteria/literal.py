"""A text shown as it is: in one code fence longer than any run of backticks in it, so that no
line of it is read as Markdown, a block, a link, a picture, HTML or a line of Lem's, and no line
of it can close the fence. What the agents of a grilling wrote, on his page at the Mac and in the
pull request, takes it; his Inbox draws their words as Markdown (`app/criteria/grilled_words.py`).
"""

import re

TICKS = re.compile(r"`+")
FENCE_MIN = 3


def fenced(text: str, tag: str = "markdown") -> str:
    """`text` in a code fence longer than its longest run of backticks, with the info `tag`."""
    runs = TICKS.findall(text)
    longest = max(map(len, runs), default=0)
    fence = "`" * max(FENCE_MIN, longest + 1)
    return f"{fence}{tag}\n{text}\n{fence}"
