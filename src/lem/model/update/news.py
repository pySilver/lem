"""Whether a newer release of Lem is out for this Mac, and what it brings: the rule of the
board's notice and of `lem update` (`docs/plans/2026-12-13-board-offers-the-new-release-with-
its-changelog.md`, criteria 1 and 2).

Its facts are the releases of GitHub's last answer (`board/release_look.py`) and the releases of
each install of Lem that the update takes (`Installs`): the app, and each install of its plugin,
Claude Code's in each scope and Codex's. Each install is counted, not the app alone: after a brew
step the app reads the new release, and a plugin install still behind keeps the notice up, so a
failed plugin step can run again. An install whose release cannot be read is no fact here, but
an install left as it is, which the update names; a half-done update of Codex is an install
behind with no release (`version` None), which keeps the notice up until Codex lists Lem at the
newest release.
"""

import msgspec

from lem.kernel.release import numbers


class Release(msgspec.Struct, frozen=True, kw_only=True):
    """One published release of Lem on GitHub: its tag (`v0.4.33`), its title and the body of
    its GitHub release, the notes the release script writes."""

    tag: str
    title: str
    body: str

    @property
    def number(self) -> str:
        """The release's number, its tag with no `v`: `0.4.33`."""
        return self.tag.removeprefix("v")


class Install(msgspec.Struct, frozen=True, kw_only=True):
    """One install of Lem's plugin that the update takes: the words that name it to the owner
    (`lem@lem for the user`, `lem@lem in /Users/x/shop`, `Lem in Codex`) and its release, a
    number as `0.4.32`, or None for an install behind with no release (a half-done update of
    Codex)."""

    name: str
    version: str | None


class Installs(msgspec.Struct, frozen=True, kw_only=True):
    """The facts of this Mac: the release of Lem's app, and each install of its plugin that the
    update takes, each with a release that reads, or None for a half-done update of Codex."""

    app: str
    plugins: tuple[Install, ...] = ()


class News(msgspec.Struct, frozen=True, kw_only=True):
    """A newer release for this Mac: the newest release, the releases newer than the app, newest
    first (none when only a plugin install is behind), and each plugin install behind the
    newest."""

    newest: Release
    notes: tuple[Release, ...]
    behind: tuple[Install, ...]


def order_of(found: Release) -> tuple[int, ...]:
    """The release's place in the order of releases."""
    return numbers(found.number)


def behind_of(
    plugins: tuple[Install, ...], top: tuple[int, ...]
) -> tuple[Install, ...]:
    """The plugin installs older than the release `top`, or with no release."""
    return tuple(
        one for one in plugins if one.version is None or numbers(one.version) < top
    )


def news(releases: tuple[Release, ...], installs: Installs) -> News | None:
    """The newest of `releases` and what it brings, when the app or an install of the plugin is
    older than it or has no release; None when every install has it, or there is no release."""
    ordered = sorted(releases, key=order_of, reverse=True)
    if not ordered:
        return None
    top = order_of(ordered[0])
    behind = behind_of(installs.plugins, top)
    app = numbers(installs.app)
    if app >= top and not behind:
        return None
    notes = tuple(one for one in ordered if order_of(one) > app)
    return News(newest=ordered[0], notes=notes, behind=behind)


def oldest(installs: Installs) -> str:
    """The oldest release among the app and the plugin installs that have one: the look at
    GitHub reads its pages of releases down to it."""
    versions = (
        installs.app,
        *(one.version for one in installs.plugins if one.version is not None),
    )
    return min(versions, key=numbers)
