"""The facts of the rule of a page kept after a builder's repair of a conflict
(`model/landing/page_kept.py`), as the step `explainer` gathers them when no page stands, what it
names to the builder then, and what `lem land explainer --made` keeps of it in the page record
(`docs/plans/2026-12-12-repair-page-keeps-what-did-not-change.md`, task 2, criteria 1, 3, 4 and 7).

The rule is asked only for another tip proposed before (`Landing.proposed`) whose page record is
there; else the builder makes the whole page (`no-page`), and git is not asked. Then:

- the landing's resolution of a conflict, and the rebuilds of the move that made it
  (`pr_rebuilt.by_lem`, never `Landing.rebuilt`, which sums the rebuilds of every round);
- whether only commits that add filed items join the resolution's tip after to the tip now, as
  `World.items_from` reads it: git's chain of item-only commits from the checked tip, when the
  checks ran on that tip after (`item_carry.chain`);
- the kept copies of the old page's lines and notes and the notes now (`explainer_kept.py`), and
  whether the page the old page was first made from (`Page.first()`) has its own kept copy, under
  a first line that names its tip and round;
- the lines Lem gives a page builder now, read once; the landing's reviews; the task's criteria;
  the owner's last look a page of the tip now opens with (`explainer_round.Seen.since`);
- only when the rule keeps the page, each path that both the change and the base touched since
  the old proposal: a path of git's `diff_stat` from the base the old tip's checks ran on
  (`Proposed.base`) to the base of the resolution that is also a path of the change before (that
  base to the old tip) or of the change now (the resolution's base to the tip now). When git cannot
  give one of the three, each test file of each criterion counts, so that every proof with a test
  is made again rather than kept on a guess;
- and, only then too, each path the builder's repair changed beyond git's stops: a path whose
  content at the resolution's tip after differs from the tip proposed before, which the base's
  diff since the old proposal does not name, and a path of the base's diff that the change now
  (the resolution's base to its tip after) touches and the change before did not, less the
  resolution's files and Lem's rebuilds. A rebase carries the first unchanged and never makes the
  change touch the second, so each is the builder's own edit (a test file it edited so that the
  checks pass, the base's own test too), which `Resolution.files`, git's stops, leaves out;
- and the Markdown version of the old page (`app/tasks/explainer_draft.markdown_in`), with no
  pairs of "Check your read", which are the merge agent's of its read of the old tip
  (`read_questions.markdown_cleared`); a page with none is made whole (`no-markdown`), since the
  builder could not copy its parts word for word.

When the rule keeps the page, the step writes the old page's Markdown version as
`explainer-draft/TIP-old-page.md` and what it names to the builder as
`explainer-draft/TIP-old-page.json` (`records/landing/explainer.Kept`), and names both to the
builder with the parts to make again, the conflict files, the files the builder changed beyond
them, the `git range-diff` command from the old change to the new one for both and the `git log`
command of the base's commits that touched them since the old base, with the files each touched.
For a whole page it removes both files, so that a brief of an earlier round never passes for this
one. `--made` copies that brief, when it is of the tip and the round of the page made, into the
page record's keys beside those of Lem 0.4.31 (`marked`).
"""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing import (
    explainer_files,
    explainer_inputs,
    explainer_kept,
    explainer_made,
    explainer_said,
    item_carry,
    pr_rebuilt,
)
from lem.app.landing.explainer_stands import diff_of
from lem.app.landing.frame import bound
from lem.app.tasks import explainer_draft
from lem.model.landing import page_kept, read_questions, repair_edits
from lem.records.base import Frozen
from lem.records.landing.explainer import Kept, Page
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.landing.explainer_round import Seen
    from lem.ports.git import Git
    from lem.records.landing.propose import Proposed
    from lem.store.places import Workspace

NO_PAGE = page_kept.Whole(cause="no-page")
NO_MARKDOWN = page_kept.Whole(cause="no-markdown")
# The drafts' files of the old page: its Markdown version, and what the step named to the builder.
MARKDOWN = "{0}-old-page.md"
BRIEF = "{0}-old-page.json"
# Each part of the page by its key (`page_kept`), with its name on the page, in the page's order:
# the part on the repair comes after what changed since his last look, and the criteria after the
# checks (`HEAD`).
WORDS = (
    (page_kept.SINCE_PART, "What changed since your last look"),
    ("repair", "The repair"),
    ("verdict", "The verdict"),
    ("checks", "The checks"),
    (page_kept.DECISIONS_PART, "Each decision"),
    ("today", "Today and After"),
    (page_kept.OPEN_PART, "What is still open"),
    ("files", "The files"),
)
# Git pairs an old commit with a new one only when the new diff is close enough, and a diff cut
# down to the conflict files rarely is: a one-line change of one file that a rebase moved by one
# line showed as a commit removed and a commit added, with no diff (git 2.55.0, 2026-12-13, in a
# throwaway repository); 100 pairs each commit it can, so the builder reads what changed.
PAIRED = "--creation-factor=100"
HEAD = frozenset((page_kept.SINCE_PART, "repair", "verdict", "checks"))
CRITERION = "Criterion {0} and what proves it"


class Start(Frozen, frozen=True, kw_only=True):
    """The old page a builder starts from: its page record, the rule's parts, criteria and
    conflict files, the files the builder changed beyond them, the old page's Markdown version, the
    base the old tip's checks ran on and the base the resolution was made on."""

    page: Page
    remade: page_kept.Remade
    edited: tuple[str, ...]
    markdown: str
    base: str
    repaired: str

    def range_diff(self, tip: str) -> str:
        """The `git range-diff` command from the old change to the change now at `tip`, for the
        files of the repair, with each old commit paired with a new one where it can be
        (`PAIRED`)."""
        proposed = self.page.tip
        old = f"{self.base}..{proposed}"
        now = f"{self.repaired}..{tip}"
        return f"git range-diff {PAIRED} {old} {now} -- {self.files()}"

    def base_log(self) -> str:
        """The `git log` command of the base's commits that touched the files of the repair since
        the old base, by their short hashes and subjects, each with the files it touched."""
        span = f"{self.base}..{self.repaired}"
        return f"git log --oneline --name-only {span} -- {self.files()}"

    def files(self) -> str:
        """The files of the repair, the conflict files and then those the builder changed beyond
        them, as words of a shell command."""
        paths = (*self.remade.conflict, *self.edited)
        return " ".join(explainer_said.quoted(path) for path in paths)


def briefed(
    workspace: Workspace,
    seen: Seen,
    said: explainer_said.Owed,
    tip: str,
    lines: Callable[[], str],
) -> explainer_said.Owed:
    """The builder's brief `said` of the page of the worktree's tip `tip`, with the old page it
    starts from after a builder's repair of a conflict; `said` as it is for a whole page. `lines`
    gives the lines Lem gives a page builder now."""
    return owed_of(seen, said, tip, asked(workspace, seen, lines))


def asked(
    workspace: Workspace, seen: Seen, lines: Callable[[], str]
) -> Start | page_kept.Whole:
    """The old page the builder of the page of the worktree's tip of `seen` starts from, with the
    parts to make again, or why it makes the whole page. `lines` gives the lines Lem gives a page
    builder now."""
    landing = seen.record.landing or Landing()
    proposed = landing.proposed
    page = before(seen, proposed)
    if proposed is None or page is None or seen.tip is None:
        return NO_PAGE
    git = bound(workspace).git
    facts = gathered(git, seen, landing, page, lines())
    return started(git, seen, proposed, facts)


def before(seen: Seen, proposed: Proposed | None) -> Page | None:
    """The page record of the tip `proposed` proposed before, when it is another tip than the
    worktree's; else None. The rule asks whether it was made for that tip."""
    if proposed is None or proposed.tip == seen.tip:
        return None
    return explainer_files.page_of(seen.folder, proposed.tip, seen.now)


def gathered(
    git: Git, seen: Seen, landing: Landing, page: Page, lines: str
) -> page_kept.Facts:
    """The rule's facts for the old page `page`, with the lines `lines` Lem gives a page builder
    now, and no path yet that both the change and the base touched or that the builder's repair
    changed beyond git's stops."""
    resolution, folder, tip = landing.resolution, seen.folder, seen.tip or ""
    return page_kept.Facts(
        proposed=page.tip,
        page=page,
        tip=tip,
        items_only=items_only(git, seen.worktree, landing, tip),
        resolution=resolution,
        rebuilt=() if resolution is None else pr_rebuilt.by_lem(landing, resolution),
        both=(),
        edited=(),
        first_kept=explainer_kept.own_kept(folder, page.first(), seen.now),
        kept=explainer_kept.text_of(explainer_kept.lines_path(folder, page.tip)),
        notes_kept=explainer_kept.text_of(explainer_kept.notes_path(folder, page.tip)),
        notes=explainer_kept.notes_now(folder),
        lines=lines,
        reviews=landing.reviews,
        criteria=seen.record.task.criteria.criteria,
        look=seen.since.look if seen.since else None,
    )


def started(
    git: Git, seen: Seen, proposed: Proposed, facts: page_kept.Facts
) -> Start | page_kept.Whole:
    """The old page to start from when the rule keeps it, with the paths both sides touched
    since the old proposal and those the builder's repair changed beyond git's stops among its
    facts; else why the builder makes the whole page."""
    found = page_kept.remade(facts)
    page = facts.page
    if isinstance(found, page_kept.Whole) or page is None:
        return found if isinstance(found, page_kept.Whole) else NO_PAGE
    markdown = explainer_draft.markdown_in(
        explainer_files.page_path(seen.folder, page.tip)
    )
    if markdown is None:
        return NO_MARKDOWN
    edited = edited_of(git, seen, proposed, facts)
    both = both_of(git, seen, proposed, facts)
    found = page_kept.remade(replace(facts, both=both, edited=edited))
    if isinstance(found, page_kept.Whole) or facts.resolution is None:
        return found if isinstance(found, page_kept.Whole) else NO_PAGE
    return Start(
        page=page,
        remade=found,
        edited=edited,
        markdown=read_questions.markdown_cleared(markdown),
        base=proposed.base,
        repaired=facts.resolution.base,
    )


def items_only(git: Git, worktree: Path, landing: Landing, tip: str) -> bool:
    """Whether only commits that add filed items join the resolution's tip after to `tip`, as
    `World.items_from` reads it: the checks ran on that tip after, and git proves the chain of
    the items filed after them up to `tip` (`item_carry.gathered`)."""
    resolution, checked = landing.resolution, landing.checked
    if resolution is None or checked is None or tip == resolution.after:
        return False
    if checked.tip != resolution.after or not checked.items_after:
        return False
    span = (resolution.after, tip)
    return bool(item_carry.chain(git, worktree, span, frozenset(checked.items_after)))


def both_of(
    git: Git, seen: Seen, proposed: Proposed, facts: page_kept.Facts
) -> tuple[str, ...]:
    """Each path that both the change and the base touched since the old proposal, in the order
    of the base's diff; each test file of each criterion when git cannot give one of the three
    diffs."""
    repaired = facts.resolution.base if facts.resolution else None
    base = diff_of(git, seen.worktree, proposed.base, repaired)
    change_before = diff_of(git, seen.worktree, proposed.base, proposed.tip)
    change_now = diff_of(git, seen.worktree, repaired, facts.tip)
    if base is None or change_before is None or change_now is None:
        return tuple(
            path for found in facts.criteria for path in page_kept.tested_files(found)
        )
    change = frozenset((*change_before.paths, *change_now.paths))
    return tuple(path for path in base.paths if path in change)


def edited_of(
    git: Git, seen: Seen, proposed: Proposed, facts: page_kept.Facts
) -> tuple[str, ...]:
    """Each path the builder's repair changed beyond git's stops (`repair_edits.builder_edits`): a
    path whose content at the resolution's tip after differs from its content at the tip proposed
    before, which the base's diff since the old proposal does not name, and a path of the base's
    diff that the change now touches and the change before did not, less the resolution's files
    and Lem's rebuilds; none when git cannot give one of the four diffs, where `both_of` makes
    every proof with a test again."""
    resolution = facts.resolution
    if resolution is None:
        return ()
    spans = (
        (proposed.base, resolution.base),
        (proposed.tip, resolution.after),
        (proposed.base, proposed.tip),
        (resolution.base, resolution.after),
    )
    diffs = tuple(diff_of(git, seen.worktree, *span) for span in spans)
    paths = tuple(diff.paths for diff in diffs if diff is not None)
    if len(paths) < len(spans):
        return ()
    rebuilt = (one.path for one in facts.rebuilt)
    return repair_edits.builder_edits(paths, frozenset((*resolution.files, *rebuilt)))


def drafted(folder: Path, name: str, tip: str) -> Path:
    """The drafts' file `name` of the page of `tip` in the task's folder `folder`."""
    return folder / explainer_made.DRAFTS / name.format(tip)


def owed_of(
    seen: Seen, said: explainer_said.Owed, tip: str, found: Start | page_kept.Whole
) -> explainer_said.Owed:
    """`said` with the old page the builder of the page of `tip` starts from, its Markdown
    version and what the step names written beside the drafts; for a whole page, `said` as it
    is, with no such file left."""
    folder = seen.folder
    if isinstance(found, page_kept.Whole):
        explainer_kept.kept(drafted(folder, MARKDOWN, tip), None)
        explainer_kept.kept(drafted(folder, BRIEF, tip), None)
        return said
    remade = found.remade
    brief = Kept(
        tip=tip,
        round=explainer_inputs.landing_round(seen.record),
        kept_from=found.page.tip,
        remade=keys_of(remade),
        criteria=remade.criteria,
        conflict=remade.conflict,
    )
    explainer_kept.kept(drafted(folder, MARKDOWN, tip), found.markdown)
    explainer_kept.kept(
        drafted(folder, BRIEF, tip), msgspec.json.encode(brief).decode()
    )
    return replace(
        said,
        kept=found.page.tip,
        kept_page=str(drafted(folder, MARKDOWN, tip)),
        remake=named(remade),
        conflict=remade.conflict,
        edited=found.edited,
        range_diff=found.range_diff(tip),
        base_log=found.base_log(),
    )


def keys_of(remade: page_kept.Remade) -> tuple[str, ...]:
    """The keys of the parts to make again, in the page's order."""
    return tuple(key for key, _name in WORDS if key in remade.parts)


def named(remade: page_kept.Remade) -> tuple[str, ...]:
    """The parts to make again by their names on the page, in its order, each criterion after
    the checks."""
    words = dict(WORDS)
    keys = keys_of(remade)
    head = tuple(words[key] for key in keys if key in HEAD)
    rest = tuple(words[key] for key in keys if key not in HEAD)
    criteria = tuple(CRITERION.format(number) for number in remade.criteria)
    return (*head, *criteria, *rest)


def marked(folder: Path, page: Page, made_in: int) -> Page:
    """The record `page` of a page made in the landing's round `made_in`, with what the step
    named to its builder when it started from the old page; `page` as it is for a whole page, a
    give-up, and a brief of another tip or round."""
    brief = brief_of(folder, page.tip) if page.made else None
    if brief is None or brief.tip != page.tip or brief.round != made_in:
        return page
    return replace(
        page,
        kept_from=brief.kept_from,
        remade=brief.remade,
        remade_criteria=brief.criteria,
        conflict=brief.conflict,
    )


def brief_of(folder: Path, tip: str) -> Kept | None:
    """What the step named to the builder of the page of `tip` when it started from the old
    page; None for none, and for a file that does not read."""
    body = explainer_kept.text_of(drafted(folder, BRIEF, tip))
    if body is None:
        return None
    try:
        return msgspec.json.decode(body, type=Kept)
    except msgspec.DecodeError:
        return None
