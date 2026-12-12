"""`lem land explainer`: the explainer page of a pull request (`model/landing/explainer.py`).

    lem land explainer SLUG
    lem land explainer SLUG --tip TIP --round N --made --page HTML --markdown MD --picture PNG
    lem land explainer SLUG --tip TIP --round N --missing WHY
    lem land explainer SLUG --tip TIP --made --page HTML --markdown MD
    lem land explainer SLUG --tip TIP --missing WHY

While the landing prepares, it is the step `explainer` of the proposal of the worktree's tip
(`explainer_round.py`, `explainer_end.py`, chosen by `explainer_run.py`). On a pull request that
is open, the old form: with the task's slug alone,
it names the builder that makes the page of the tip of the newest read that calls the owner, or
says why no page is owed: no read calls him, the skill is not where Claude Code reads it, or the
page of that tip is made or given up; this is the page of a pull request that Lem 0.4.26 opened,
before a page came with each proposal. With `--tip`, it writes the builder's end beside the page,
with the landing's round, and refuses a tip that is not the tip of the newest read that calls him,
so a builder of an earlier tip never writes for a later one. `--made` folds the Markdown version
into the page and writes the page whole (`explainer_made.py`) before the end that says it is made.
The old form takes no step lock and changes no record of the task.
"""

from typing import TYPE_CHECKING

from lem.app.landing import explainer_files, explainer_made, explainer_said, mergeread
from lem.app.landing.explainer_seen import Seen, seen_of
from lem.model.landing import explainer
from lem.model.owner import merges
from lem.records.base import Frozen
from lem.records.landing.explainer import Page
from lem.store import guard, places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.model.landing.page_stands import Fresh
    from lem.model.owner.looks import Look
    from lem.records.base import Moment


class Ended(Frozen, frozen=True, kw_only=True):
    """The builder's end as the session writes it down: the tip, and the drafts of the page it
    made, or why it made none."""

    tip: str
    drafts: explainer_made.Drafts | None = None
    why: str | None = None

    def record(
        self,
        at: Moment,
        landing_round: int | None,
        since: str | None = None,
        fresh: Fresh | None = None,
    ) -> Page:
        """The end on record, written `at` in the landing's round `landing_round`, with the
        owner's last look the page opens with (`since`, the name of its folder) and why the page
        proposed before did not stand after a clean rebase (`fresh`), which a page not made never
        has."""
        made = self.drafts is not None
        return Page(
            tip=self.tip,
            made=made,
            why=self.why,
            at=at,
            round=landing_round,
            since=since if made else None,
            fresh=fresh.cause if made and fresh else None,
            fresh_part=fresh.part if made and fresh else None,
        )


def told(seen: Seen) -> explainer_said.Owed:
    """The page owed for the newest read that calls the owner, or why none is."""
    slug = seen.look.record.task.slug
    read = merges.owner_called(seen.look)
    if read is None:
        why = f"no read of the merge agent calls the owner on {slug}"
        return explainer_said.Owed(task=slug, why=why)
    why = unowed(seen, read.tip)
    drafts = explainer_made.drafts_of(seen.folder, read.tip)
    return explainer_said.Owed(
        task=slug,
        tip=read.tip,
        owed=why is None,
        why=why,
        page=str(explainer_files.page_path(seen.folder, read.tip)),
        draft=str(drafts.page),
        markdown=str(drafts.markdown),
        review=str(seen.folder / (read.review or mergeread.REVIEW)),
        pull=pull_of(seen.look),
    )


def unowed(seen: Seen, tip: str) -> str | None:
    """Why no page of `tip` is owed now."""
    facts = explainer.Facts(
        skill=seen.skill,
        page=explainer_files.page_of(seen.folder, tip, seen.now),
    )
    return explainer.unowed(facts, tip)


def pull_of(look: Look) -> str | None:
    """The address of the task's pull request, when it has one."""
    landing = look.record.landing
    pull = landing.pull if landing else None
    return pull.url if pull else None


def ended(seen: Seen, given: Ended) -> Page:
    """Write the builder's end of the page of `given.tip`, and before it the page made, whole;
    refused for a tip that is not the tip of the newest read that calls the owner, and for
    drafts that cannot be taken, before any write."""
    slug = seen.look.record.task.slug
    read = merges.owner_called(seen.look)
    if read is None or read.tip != given.tip:
        raise explainer_said.not_newest(slug, given.tip, read)
    if given.drafts is not None:
        explainer_made.made(seen.folder, given.tip, given.drafts)
    landing = seen.look.record.landing
    made = given.record(seen.now, landing.round if landing else None)
    explainer_files.written(seen.folder, made)
    return made


def run(folder: Path, slug: str, given: Ended | None) -> Envelope:
    """`lem land explainer SLUG` on a pull request that is open, and with `--tip` the builder's
    end."""
    seen = seen_of(folder, slug)
    if given is None:
        return explainer_said.owed_envelope(told(seen))
    guard.writable(places.workspace(folder).state)
    return explainer_said.ended_envelope(slug, ended(seen, given))
