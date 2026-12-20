"""The team's settings draft, checked before init replaces either file."""

from typing import TYPE_CHECKING

from lem.app.init import legacy, origin, template
from lem.kernel import paths
from lem.records.base import Frozen
from lem.settings import effective, files, places, reading
from lem.settings.team import Team

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


class Draft(Frozen, frozen=True, kw_only=True):
    """The text, the settings reported by init, and the result of any import."""

    text: str
    team: Team
    reviewer: str
    migration: legacy.Migration | None = None


def prepared(
    path: Path,
    old: Path | None,
    base: str | None,
    codex: str,
    environ: Mapping[str, str],
) -> Draft:
    """Refuse a draft that the normal reader for the team's file would refuse."""
    where = reading.Where(
        checkout=path.parent.parent, home=paths.home(environ), environ=environ
    )
    personal = reading.read(where, places.OWN)
    text, migration = generated(path, old, base, codex, personal)
    return checked(text, migration, where, personal)


def generated(
    path: Path,
    old: Path | None,
    base: str | None,
    codex: str,
    personal: list[effective.Named],
) -> tuple[str, legacy.Migration | None]:
    """Only explicit team settings override the developer's defaults."""
    sources = effective.sources(personal)
    own = frozenset(key for key in sources if sources[key] != places.DEFAULT)
    if old is not None:
        return legacy.migrated(path, old, base, codex, own=own)
    target = origin.base_of(path.parent.parent, base)
    return template.written(target, codex, own=own), None


def checked(
    text: str,
    migration: legacy.Migration | None,
    where: reading.Where,
    personal: list[effective.Named],
) -> Draft:
    """Check the team draft and report the seat the normal reader will use."""
    name = str(places.TEAM)
    if migration is not None:
        name = f"{name} draft from {places.LEGACY_TEAM}"
    tables = files.decoded(text.encode("utf-8"), name)
    reading.check(tables, places.Scope.team, name, where)
    reviewer = reviewer_of(personal, (tables, name))
    return Draft(
        text=text,
        team=files.converted(tables, Team, name),
        migration=migration,
        reviewer=reviewer,
    )


def reviewer_of(personal: list[effective.Named], team: effective.Named) -> str:
    """Apply local, team and home in the usual order before init writes the file."""
    local, home = personal
    settings = effective.merged([local, team, home])
    return files.converted(settings, effective.Effective, team[1]).seats.reviewer
