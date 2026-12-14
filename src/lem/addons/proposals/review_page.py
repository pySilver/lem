"""The checks of `lem proposals tell` before a review goes, and their refusals (the plan of
2026-12-13, `docs/plans/2026-12-13-repository-review-one-message.md`, task 4; the plan of the
whole, `docs/plans/2026-12-13-periodic-review-one-message.md`, decision 8, the dialectic's pick D).

A review goes only with its explainer page, and only when the page names each finding the review
asks by its proposal's name (criterion 6), and none that a tell left out of it before. The page
is read as text, its HTML entities read and its spaces joined, and a name counts only when no
digit follows it, so `retro of 2026-12-14 #1` is not read inside `#10`. The scan's review names
each finding by its label, `NAME in REPOSITORY` (`review_sent.Asking.label`), and a label counts
only when no character of a repository's name follows it, and a `.` only at a sentence's end, so
`in shop` is not read in `in shop-2`, `in shop.v2` or `in shop_dev`
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, decision 4).

At the send a review leaves out each chosen finding that is no longer open (the judge read it as
fixed, or the owner decided it): when it left out some, the page is refused with their names, and
the agent makes it again for the rest; when it left out every one, the review is set aside, and
`lem proposals review` prints what is due then (question 7 of the plan talk). When the findings
it leaves are those the current review asks, the review is set aside too, so no message replaces a
review with the same questions: `review_due.due_of` gives the same word for that choice, the count
when a retro's count waits, else nothing (criterion 4 of the plan of the whole; decision 10 of
`docs/plans/2026-12-14-scan-review-in-lem-home.md`). Either way nothing went, and
`review/sent.json` keeps what the tell left out. The findings compare by their pairs
(`review_sent.Asking.pair`), so the same rule holds for the scan's review, whose questions name
their checkouts. Each refusal names the commands of its place (`review_place.words_of`):
`lem proposals` for a repository's review, `lem scan` for the scan's.
"""

import html
import re
from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import review_sent
from lem.addons.proposals.review_place import REPOSITORY, Words, words_of
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterable

# How the agent makes the page.
MAKE = "make the explainer page with the visual explainer skill"
# What may follow a name, and what may follow a label: no digit after a name; no character of a
# repository's name after a label, and a `.` only at a sentence's end (`board/workspaces.OTHER`).
AFTER_NAME = r"(?!\d)"
AFTER_LABEL = r"(?![a-z0-9_-]|\.[a-z0-9._-])"


def again_of(words: Words) -> str:
    """The fix that sends the agent back to the first command of its place."""
    return f"run {words.command} review again and act on what it prints"


def listed(names: Iterable[str]) -> str:
    """The names `names`, joined for a refusal."""
    return "; ".join(names)


def unexplained(asked: Iterable[str], words: Words = REPOSITORY) -> Refusal:
    """The refusal of a tell with no page while a review of the findings `asked` is due, in
    the place whose words are `words`."""
    return Refusal(
        "review-explainer",
        f"a review is due, and it goes only with its explainer page: {listed(asked)}",
        f"run {words.command} review, {MAKE} of the findings it prints, naming each by its "
        f"{words.by}, then run {words.command} tell --explainer PATH",
    )


def not_chosen(words: Words = REPOSITORY) -> Refusal:
    """The refusal of a page with no review waiting for it, in the place whose words are
    `words`."""
    return Refusal(
        "review-not-chosen",
        f"no review waits for an explainer page: {words.command} review chose none, or a tell "
        "since sent it or set it aside",
        again_of(words),
    )


def waiting(entry: review_sent.Entry) -> Refusal:
    """The refusal of a page while the entry `entry` waits to go again as it was written."""
    words = words_of(entry.thread_name)
    return Refusal(
        "review-pending",
        f"the review's message {entry.number}, a {entry.kind}, waits to go again as it was "
        "written, before any new one",
        f"run {words.command} tell with no --explainer, which sends it again as it is; then "
        f"{again_of(words)}",
    )


def text_of(explainer: str, words: Words = REPOSITORY) -> str:
    """The words of the page `explainer`, its entities read and its spaces joined; refused when
    it is no file, with the command of the place whose words are `words`."""
    try:
        raw = Path(explainer).read_text(encoding="utf-8", errors="replace")
    except OSError as error:
        raise Refusal(
            "review-explainer-gone",
            f"the explainer page {explainer} does not read ({error.strerror})",
            f"{MAKE}, then give its path to {words.command} tell --explainer PATH",
        ) from error
    return " ".join(html.unescape(raw).split())


def named(text: str, name: str, *, labeled: bool = False) -> bool:
    """Whether the page's words `text` name the finding `name`, a label when `labeled`."""
    after = AFTER_LABEL if labeled else AFTER_NAME
    return re.search(f"{re.escape(name)}{after}", text) is not None


def faults_of(text: str, entry: review_sent.Entry) -> list[str]:
    """What is wrong with the page's words `text` for the review `entry`: each finding it asks
    that the page does not name, and each one a tell left out that the page names, each as its
    page names it."""
    labeled = entry.labeled
    missing = [one for one in entry.shown if not named(text, one, labeled=labeled)]
    gone = [one for one in entry.left if named(text, one, labeled=labeled)]
    faults = [f"does not name {listed(missing)}"] if missing else []
    if gone:
        faults.append(f"names {listed(gone)}, no longer open")
    return faults


def checked(explainer: str, entry: review_sent.Entry) -> None:
    """Refuse the page `explainer` of the review `entry` when it does not name each finding the
    review asks, or names one a tell left out of it."""
    words = words_of(entry.thread_name)
    faults = " and ".join(faults_of(text_of(explainer, words), entry))
    if not faults:
        return
    asks = listed(entry.shown)
    raise Refusal(
        "review-explainer-names",
        f"the explainer page {explainer} {faults}; the review asks {asks}",
        f"make the page again naming exactly {asks}, each by its {words.by}, then run "
        f"{words.command} tell --explainer PATH again",
    )


def names_of(questions: Iterable[review_sent.Asking]) -> str:
    """The findings `questions` ask, as their page names them, joined for a refusal."""
    return listed(one.shown for one in questions)


def same(rest: tuple[review_sent.Asking, ...], current: review_sent.Entry) -> bool:
    """Whether the questions `rest` ask the findings the current review `current` asks, by
    their pairs, in any order: the rule of the choice (`review_due.due_by`)."""
    return {one.pair for one in rest} == {one.pair for one in current.findings}


def aside_of(
    current: review_sent.Entry | None,
    left: tuple[review_sent.Asking, ...],
    rest: tuple[review_sent.Asking, ...],
) -> tuple[str, str] | None:
    """Why a chosen review that leaves out the questions `left` and keeps `rest` is set aside,
    and what the review command of its place prints then: it left out every one, or it keeps
    those the current review `current` asks; None when it goes on narrowed."""
    if not rest:
        why = f"no finding the review chose is open any more ({names_of(left)})"
        return why, "the withdrawal, the count or a new choice"
    if current is None or not same(rest, current):
        return None
    why = (
        f"the findings of the review still open ({names_of(rest)}) are those the review of "
        f"{current.day} asks"
    )
    return why, "the count or nothing"


def aside(
    folder: Path,
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    said: tuple[str, str],
) -> Refusal:
    """Write the chosen review `entry` `set aside` in the place whose folder is `folder`, and
    give the refusal of the tell: why, and what the review command of its place prints then
    (`said`)."""
    review_sent.write(folder, review_sent.marked(entries, entry.number, "set aside"))
    why, prints = said
    return Refusal(
        "review-set-aside",
        f"{why}, so the review is set aside and nothing was sent",
        f"{again_of(words_of(entry.thread_name))}: it prints {prints}",
    )


def left_out(
    left: tuple[review_sent.Asking, ...],
    rest: tuple[review_sent.Asking, ...],
    words: Words = REPOSITORY,
) -> Refusal:
    """The refusal of a page whose review left out the questions `left` and asks `rest`, in
    the place whose words are `words`."""
    asks = names_of(rest)
    return Refusal(
        "review-left-out",
        f"no longer open: {names_of(left)}; so the review leaves them out and asks {asks}, and "
        "nothing was sent",
        f"make the explainer page again for {asks} alone, then run {words.command} tell "
        "--explainer PATH again",
    )


def kept(
    folder: Path,
    entries: review_sent.Entries,
    entry: review_sent.Entry,
    opened: Iterable[review_sent.Pair],
) -> None:
    """Leave out of the chosen review `entry` each finding whose pair is not in `opened`, in
    the place whose folder is `folder`; when it left one out, write that and refuse the page
    with their names, or set the review aside when it left out every one, or when the findings
    left are those the current review asks."""
    keep = set(opened)
    left = tuple(one for one in entry.findings if one.pair not in keep)
    if not left:
        return
    rest = tuple(one for one in entry.findings if one.pair in keep)
    said = aside_of(entries.current, left, rest)
    if said is not None:
        raise aside(folder, entries, entry, said)
    review_sent.write(folder, review_sent.narrowed(entries, entry.number, keep))
    raise left_out(left, rest, words_of(entry.thread_name))
