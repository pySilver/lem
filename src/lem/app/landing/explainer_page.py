"""`lem land explainer`: the explainer page of a merge that is the owner's
(`model/landing/explainer.py`).

    lem land explainer SLUG
    lem land explainer SLUG --tip TIP --made
    lem land explainer SLUG --tip TIP --missing WHY

With the task's slug alone, it names the builder that makes the page of the tip of the newest
read that calls the owner, or says why no page is owed: no read calls him, `branch.explainer =
false`, the skill is not where Claude Code reads it, the page of that tip is made or given up, or
its time passed. With `--tip`, it writes the builder's end beside the page, and refuses a tip
that is not the tip of the newest read that calls him, so a builder of an earlier tip never
writes for a later one. It is no step of the landing: it takes no step lock, changes no record,
and `lem land next` names what it named before.
"""

from typing import TYPE_CHECKING

from lem.app.landing import explainer_files, explainer_said, mergeread
from lem.app.landing.explainer_seen import Seen, seen_of
from lem.model.landing import explainer
from lem.model.owner import merges
from lem.records.base import Frozen
from lem.records.landing.explainer import Page
from lem.store import guard, places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.model.owner.looks import Look
    from lem.records.base import Moment


class Ended(Frozen, frozen=True, kw_only=True):
    """The builder's end as the session writes it down: the tip, and the page made, or why
    not."""

    tip: str
    made: bool
    why: str | None = None

    def page(self, at: Moment) -> Page:
        """The end on record, written `at`."""
        return Page(tip=self.tip, made=self.made, why=self.why, at=at)


def told(seen: Seen) -> explainer_said.Owed:
    """The page owed for the newest read that calls the owner, or why none is."""
    slug = seen.look.record.task.slug
    read = merges.owner_called(seen.look)
    if read is None:
        why = f"no read of the merge agent calls the owner on {slug}"
        return explainer_said.Owed(task=slug, why=why)
    why = unowed(seen, read.tip, read.at)
    return explainer_said.Owed(
        task=slug,
        tip=read.tip,
        owed=why is None,
        why=why,
        page=str(explainer_files.page_path(seen.folder, read.tip)),
        review=str(seen.folder / (read.review or mergeread.REVIEW)),
        pull=pull_of(seen.look),
    )


def unowed(seen: Seen, tip: str, read_at: Moment) -> str | None:
    """Why no page of `tip`, of a read made at `read_at`, is owed now; the file that turns it
    off named."""
    setting = seen.setting
    facts = explainer.Facts(
        on=setting.on,
        skill=setting.skill,
        live=True,
        page=explainer_files.page_of(seen.folder, tip, seen.now),
        read_at=read_at,
        now=seen.now,
    )
    why = explainer.unowed(facts, tip)
    if why is None or setting.on:
        return why
    return f"{why} in {setting.source}"


def pull_of(look: Look) -> str | None:
    """The address of the task's pull request, when it has one."""
    landing = look.record.landing
    pull = landing.pull if landing else None
    return pull.url if pull else None


def ended(seen: Seen, given: Ended) -> Page:
    """Write the builder's end of the page of `given.tip`; refused for a tip that is not the
    tip of the newest read that calls the owner, and for a page said made that is not there."""
    slug = seen.look.record.task.slug
    read = merges.owner_called(seen.look)
    if read is None or read.tip != given.tip:
        raise explainer_said.not_newest(slug, given.tip, read)
    page = explainer_files.page_path(seen.folder, given.tip)
    if given.made and not page.is_file():
        raise explainer_said.no_page(slug, given.tip, page)
    made = given.page(seen.now)
    explainer_files.written(seen.folder, made)
    return made


def run(folder: Path, slug: str, given: Ended | None) -> Envelope:
    """`lem land explainer SLUG`, and with `--tip` the builder's end."""
    seen = seen_of(folder, slug)
    if given is None:
        return explainer_said.owed_envelope(told(seen))
    guard.writable(places.workspace(folder).state)
    return explainer_said.ended_envelope(slug, ended(seen, given))
