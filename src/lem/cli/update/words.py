"""What `lem update` prints for the owner on standard error before his yes: the notes of each
release newer than the app, newest first, or the installs behind when only a plugin install is;
the steps it runs in their order; the installs it leaves; and the steps by hand for an app that is
no Homebrew keg.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.model.update.news import Install, News
    from lem.model.update.plan import Plan

INDENT = "  "
BY_HAND = (
    "Lem's app here is no Homebrew keg, so the update runs no step: the owner takes these by "
    "hand:"
)


def install_words(install: Install) -> str:
    """A plugin install behind, with its release."""
    release = install.version or "with no release"
    return f"{install.name} {release}"


def notes(news: News) -> list[str]:
    """The notes of each release newer than the app, or the installs behind."""
    if not news.notes:
        behind = ", ".join(map(install_words, news.behind))
        title = news.newest.title
        return [f"Lem's app has {title}; behind it: {behind}"]
    lines = []
    for release in news.notes:
        lines.extend((release.title, "", *release.body.splitlines(), ""))
    return lines


def left(plan: Plan) -> list[str]:
    """The installs the update leaves, each with why and its command by hand."""
    if not plan.left:
        return []
    lines = ["The update leaves these as they are:"]
    for one in plan.left:
        lines.append(f"{INDENT}{one.name}: {one.why}")
        if one.command is not None:
            lines.append(f"{INDENT}{INDENT}by hand: {one.command}")
    return lines


def steps(plan: Plan) -> list[str]:
    """The steps the update runs in their order, or the steps by hand."""
    if plan.hand:
        lines = [BY_HAND]
        for hand in plan.hand:
            lines.append(f"{INDENT}{hand.said}")
            if hand.command is not None:
                lines.append(f"{INDENT}{INDENT}{hand.command}")
        return lines
    said = (f"{INDENT}{step.typed}" for step in plan.steps)
    return [f"The update to Lem {plan.target} runs, in this order:", *said]


def offered(news: News | None, plan: Plan) -> list[str]:
    """Everything printed before the owner's yes."""
    told = [] if news is None else notes(news)
    return [*told, *steps(plan), *left(plan)]
