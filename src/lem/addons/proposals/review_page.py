"""The checks of `lem proposals tell` before a review goes, and their refusals (the plan of
2026-12-13, `docs/plans/2026-12-13-repository-review-one-message.md`, task 4; the plan of the
whole, `docs/plans/2026-12-13-periodic-review-one-message.md`, decision 8, the dialectic's pick D).

A review goes only with its explainer page, and only when the page names each finding the review
asks by its proposal's name (criterion 6), and none that a tell left out of it before. The page
is read as text, its HTML entities read and its spaces joined, and a name counts only when no
digit follows it, so `retro of 2026-12-14 #1` is not read inside `#10`.

At the send a review leaves out each chosen finding that is no longer open (the judge read it as
fixed, or the owner decided it): when it left out some, the page is refused with their names, and
the agent makes it again for the rest; when it left out every one, the review is set aside, and
`lem proposals review` prints what is due then (question 7 of the plan talk). Either way nothing
went, and `review/sent.json` keeps what the tell left out.
"""

import html
import re
from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import review_sent
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterable

# The fix that sends the agent back to the first command of step 7.
AGAIN = "run lem proposals review again and act on what it prints"
# How the agent makes the page.
MAKE = "make the explainer page with the visual explainer skill"


def listed(names: Iterable[str]) -> str:
    """The names `names`, joined for a refusal."""
    return "; ".join(names)


def unexplained(asked: Iterable[str]) -> Refusal:
    """The refusal of a tell with no page while a review of the findings `asked` is due."""
    return Refusal(
        "review-explainer",
        f"a review is due, and it goes only with its explainer page: {listed(asked)}",
        f"run lem proposals review, {MAKE} of the findings it prints, naming each by its name, "
        "then run lem proposals tell --explainer PATH",
    )


def not_chosen() -> Refusal:
    """The refusal of a page with no review waiting for it."""
    return Refusal(
        "review-not-chosen",
        "no review waits for an explainer page: lem proposals review chose none, or a tell "
        "since sent it or set it aside",
        AGAIN,
    )


def waiting(entry: review_sent.Entry) -> Refusal:
    """The refusal of a page while the entry `entry` waits to go again as it was written."""
    return Refusal(
        "review-pending",
        f"the review's message {entry.number}, a {entry.kind}, waits to go again as it was "
        "written, before any new one",
        "run lem proposals tell with no --explainer, which sends it again as it is; then "
        f"{AGAIN}",
    )


def text_of(explainer: str) -> str:
    """The words of the page `explainer`, its entities read and its spaces joined; refused when
    it is no file."""
    try:
        raw = Path(explainer).read_text(encoding="utf-8", errors="replace")
    except OSError as error:
        raise Refusal(
            "review-explainer-gone",
            f"the explainer page {explainer} does not read ({error.strerror})",
            f"{MAKE}, then give its path to lem proposals tell --explainer PATH",
        ) from error
    return " ".join(html.unescape(raw).split())


def named(text: str, name: str) -> bool:
    """Whether the page's words `text` name the finding `name`."""
    return re.search(rf"{re.escape(name)}(?!\d)", text) is not None


def faults_of(text: str, entry: review_sent.Entry) -> list[str]:
    """What is wrong with the page's words `text` for the review `entry`: each finding it asks
    that the page does not name, and each one a tell left out that the page names."""
    missing = [name for name in entry.asked if not named(text, name)]
    gone = [name for name in entry.left if named(text, name)]
    faults = [f"does not name {listed(missing)}"] if missing else []
    if gone:
        faults.append(f"names {listed(gone)}, no longer open")
    return faults


def checked(explainer: str, entry: review_sent.Entry) -> None:
    """Refuse the page `explainer` of the review `entry` when it does not name each finding the
    review asks, or names one a tell left out of it."""
    faults = " and ".join(faults_of(text_of(explainer), entry))
    if not faults:
        return
    asks = listed(entry.asked)
    raise Refusal(
        "review-explainer-names",
        f"the explainer page {explainer} {faults}; the review asks {asks}",
        f"make the page again naming exactly {asks}, each by its name, then run lem "
        "proposals tell --explainer PATH again",
    )


def kept(
    state: Path,
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    opened: Iterable[str],
) -> None:
    """Leave out of the chosen review `entry` each finding not in `opened`; when it left one
    out, write that and refuse the page with their names, or set the review aside when it left
    out every one."""
    keep = set(opened)
    left = [name for name in entry.asked if name not in keep]
    if not left:
        return
    if len(left) == len(entry.asked):
        review_sent.write(state, review_sent.marked(entries, entry.number, "set aside"))
        raise Refusal(
            "review-set-aside",
            f"no finding the review chose is open any more ({listed(left)}), so the review "
            "is set aside and nothing was sent",
            f"{AGAIN}: it prints the withdrawal, the count or a new choice",
        )
    review_sent.write(state, review_sent.narrowed(entries, entry.number, keep))
    rest = listed(name for name in entry.asked if name in keep)
    raise Refusal(
        "review-left-out",
        f"no longer open: {listed(left)}; so the review leaves them out and asks {rest}, and "
        "nothing was sent",
        f"make the explainer page again for {rest} alone, then run lem proposals tell "
        "--explainer PATH again",
    )
