"""The one line a session shows when a question of its task goes to the owner's Inbox only
(`docs/plans/2026-12-05-one-question-one-place.md`, criterion 4): what waits in plain words, the
link to the task's thread, and that he may type his answer in the session. The command that puts
the task in the wait says it at once, so the line holds the board's address of the thread,
`BOARD/inbox/SLUG`: the thread has its own id only after the server's first message. With no
board's address (no server runs, or the workspace is not on its list), the line names the thread
by the task.
"""

ENDS = (".", "?", "!")
TYPED = "or type your answer here."


def line(what: str, slug: str, link: str | None) -> str:
    """The line of the wait `what` of the task `slug`, with the board's address `link` of its
    thread: "Breaker 1: the next step deletes the old price table. Answer in the Inbox (LINK),
    or type your answer here." """
    where = f"({link})" if link else f"(the thread of {slug})"
    return f"{sentence(what)} Answer in the Inbox {where}, {TYPED}"


def sentence(what: str) -> str:
    """`what` on one line, with a full stop at its end when it has none."""
    flat = " ".join(what.split())
    return flat if flat.endswith(ENDS) else f"{flat}."


def lowered(title: str) -> str:
    """A title as the rest of a sentence: its first letter in lower case, unless its first
    word is all capitals ("API", "CSV")."""
    first = title.split(" ", 1)[0]
    if not title or (len(first) > 1 and first.isupper()):
        return title
    return title[0].lower() + title[1:]


def breaker(number: int, what: str, slug: str, link: str | None) -> str:
    """The line of breaker `number`, whose document's title is `what`."""
    return line(f"Breaker {number}: {lowered(what)}", slug, link)


def plan(slug: str, link: str | None) -> str:
    """The line of the plan of task `slug` that waits for the owner's read, whose answers are
    the Inbox question's Build and Drop."""
    return line(
        f"The plan of {slug} waits for the owner's read: build it, or drop it",
        slug,
        link,
    )
