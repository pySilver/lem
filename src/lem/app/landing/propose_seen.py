"""`gathered`: the facts of a proposal that only git shows, and the agent's notes
(`model/landing/propose_facts.py`): the paths the branch changes against its merge base with
the base, Lem's settings as it changes them, the items it adds to the backlog, which of the
paths `propose` asks about the tip holds (`in_tip`), the items other open tasks' branches add,
each keyed `SLUG:PATH` (`elsewhere`, read now, at the proposal), which a notes line and a finding
held by such an item rely on, where the checks ran (`runs_seen.py`), the explainer pages of
the task's folder that the text names (`pr_explainers.py`) with the page record of the tip's
merge page (`pr_page.py`), for a part of a feature the line that names the feature and its other
parts (`pr_feature.py`), the diff of each file of a criterion's test the base broke from the
base the request lands on (`pr_repaired.py`), and each block of a repair's list in the messages
of the branch's commits (`repairs`, which the review's inputs read too)."""

from operator import attrgetter
from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import (
    backlog_elsewhere,
    explainer_files,
    jev_items,
    pr_explainers,
    pr_feature,
    pr_repaired,
    propose_items,
    runs_seen,
)
from lem.kernel.errors import Refusal
from lem.model.landing.careful import LOCAL_SETTINGS_FILE, SETTINGS_FILE
from lem.model.landing.propose_facts import Facts, Settings
from lem.model.landing.propose_lines import named
from lem.model.landing.repair_list import Repair, blocks

PATH = attrgetter("path")

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.ports.git import Git
    from lem.records.record import Record


def notes_of(path: str) -> str:
    """The notes the agent wrote for the pull request, from their file."""
    try:
        return Path(path).read_text(encoding=propose_items.UTF8)
    except (OSError, UnicodeDecodeError) as error:
        raise Refusal(
            "notes",
            f"{path} is not a file of text ({error}); --notes names the notes of the pull "
            "request",
            "write the notes into that file, then lem land propose SLUG again",
        ) from error


def tracked(git: Git, where: Path, commit: str) -> bool:
    """Whether one machine's own settings file is in the commit."""
    return git.show(where, commit, LOCAL_SETTINGS_FILE) is not None


def settings_of(git: Git, where: Path, commits: tuple[str, str]) -> Settings:
    """Lem's settings files at the merge base and at the tip."""
    since, tip = commits
    local = (tracked(git, where, since), tracked(git, where, tip))
    before = propose_items.text(git.show(where, since, SETTINGS_FILE))
    after = propose_items.text(git.show(where, tip, SETTINGS_FILE))
    return Settings(before=before, after=after, local=local)


def asked(record: Record, notes: str) -> set[str]:
    """The paths whose place in the tip `propose` asks about: the items the notes name, the
    items findings were filed as, and the task's own item."""
    landing, own = record.landing, record.task.backlog_item
    filed = landing.filed if landing else ()
    paths = {found.path for found in filed if found.path}
    if own:
        paths.add(own)
    return paths | set(named(notes))


def gathered(context: Context, notes: str) -> Facts:
    """The facts of the proposal of the tip now, with the notes of the file `notes`."""
    commits = span(context)
    written = notes_of(notes)
    paths = asked(context.record, written)
    heads = propose_items.held(context.ports.git, context.worktree, commits[1], paths)
    found = backlog_elsewhere.others(
        context.ports.git, context.workspace, context.record.task.slug
    )
    return replace(
        branch(context, commits),
        heads=heads,
        notes=written,
        in_tip=frozenset(map(PATH, heads)),
        elsewhere=frozenset(one.key for one in found),
        heads_elsewhere=tuple(one.head() for one in found),
        runs=runs_seen.gathered(context),
        explainers=pr_explainers.names(context.folder, commits[1]),
        merge_page=explainer_files.page_of(
            context.folder, commits[1], context.world.now
        ),
        part=pr_feature.part_line(
            context.workspace.state, context.record.task, context.world.rules.base
        ),
        repaired=pr_repaired.diffs(
            context.ports.git, context.worktree, commits, context.record
        ),
        repairs=repairs(context, commits),
    )


def repairs(context: Context, commits: tuple[str, str]) -> tuple[Repair, ...]:
    """Each block of a repair's list in the messages of the commits of `commits` (`span`),
    oldest first, each with its commit (`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`,
    rule C)."""
    found = context.ports.git.bodies(context.worktree, *commits)
    return tuple(
        replace(one, commit=message.sha)
        for message in found
        for one in blocks(message.body)
    )


def branch(context: Context, commits: tuple[str, str]) -> Facts:
    """What the branch changes against its merge base: its paths, Lem's settings and the
    items it adds."""
    git, where = context.ports.git, context.worktree
    changed = git.diff_stat(where, *commits).paths
    added = propose_items.added(git, where, commits, changed)
    return Facts(
        changed=changed,
        settings=settings_of(git, where, commits),
        added=added,
        under=jev_items.under_of(git, where, commits[1], added),
    )


def span(context: Context) -> tuple[str, str]:
    """The branch's merge base with origin's base, and its tip."""
    git, world = context.ports.git, context.world
    tip = world.tip or world.base
    since = git.merge_base(context.worktree, world.base, tip)
    return (since or world.base, tip)
