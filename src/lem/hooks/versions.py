"""The plugin's version and the app's: which half is behind, and the lines that name it.

The plugin a session loaded is named by `LEM_PLUGIN_ROOT`, which the `session-start` hook writes;
the app's own plugin files are its root (`kernel.paths.root`). Two versions stop no command and no
hook (the plan live-sessions-take-a-new-release-without-a-stop, task 1): `half_behind` is the one
rule of which half is behind, and `older_app` the one line of an app behind its plugin, which the
`session-start` hook shows and `lem` writes after a usage error (`cli/older_app.py`). `behind`
names either half for `lem doctor`. A hook reads them, so they are written with the standard
library only, and with no `pathlib`, which a hook's start does not pay for.
"""

import os

from lem.hooks import raw, where

MANIFEST = ".claude-plugin/plugin.json"
# The update command of each half, for the line that names the one that is behind.
APP_UPDATE = "brew upgrade pySilver/tap/lem"
PLUGIN_UPDATE = "claude plugin update lem@lem"
CODEX_MANIFEST = ".codex-plugin/plugin.json"
# What a manifest that does not read is called, and the fix of each half when its manifest is
# damaged (`hooks.version_line` on `main`): that half is installed again.
UNREADABLE = "unreadable"
AGAIN = (
    ("plugin", "installs Lem's plugin again"),
    ("app", "installs Lem again"),
)
# What follows the owner's update in the line, unless the caller names what does.
RESTART = "starts the session again"
# The two halves, as `half_behind` names the one behind.
PLUGIN = "plugin"
APP = "app"
# The words of an app behind its plugin, in the older app's line and in the `why` of the hold of
# `lem task wait-app`.
APP_BEHIND = "Lem's app {app} is behind Lem's plugin {plugin}"
# The command that holds a task until the owner's update of the app, which the older app's line
# names in a task's session.
WAIT_APP = "lem task wait-app {slug}"


def codex_install(release: str) -> str:
    """The line that installs Lem's plugin of `release` in Codex: its marketplace at the tag
    of that release, then the plugin from it."""
    return (
        f"codex plugin marketplace add pySilver/lem --ref v{release} && "
        "codex plugin add lem@lem"
    )


def codex_update(release: str) -> str:
    """The line that brings Lem's plugin in Codex to `release`. Codex installs a plugin from
    its marketplace at the tag that marketplace was added with (`--ref`), so the marketplace
    goes and comes back at the new tag before the plugin is installed again."""
    return f"codex plugin marketplace remove lem && {codex_install(release)}"


def app_root() -> str | None:
    """The folder of the app's plugin files, by the rule of `kernel.paths.root`: `lem/data` in
    an installed app, else the checkout that holds the skill `lem`; None where that rule finds
    none."""
    package = where.parent(where.parent(os.path.realpath(__file__)))
    installed = f"{package}/data"
    if raw.is_folder(installed):
        return installed
    checkout = where.parent(where.parent(package))
    found = os.access(f"{checkout}/skills/lem/SKILL.md", os.F_OK)
    return checkout if found else None


def version_of(folder: str, manifest_name: str = MANIFEST) -> str:
    """The version in the manifest of `folder`; a manifest that does not read is named."""
    import json

    path = f"{folder}/{manifest_name}"
    try:
        manifest = json.loads(raw.read_bytes(path))
    except (OSError, ValueError) as error:
        return f"{UNREADABLE} ({path}: {error})"
    version = manifest.get("version") if isinstance(manifest, dict) else None
    return str(version) if version else f"{UNREADABLE} ({path}: no version)"


def manifest_of(agent: str) -> str:
    """The manifest of the plugin that the agent `agent` loaded: Codex reads its own."""
    return CODEX_MANIFEST if agent == "codex" else MANIFEST


def half_behind(plugin: str, app: str, *, agent: str = "claude") -> str | None:
    """Which half is behind, the plugin at `plugin` or the app at `app`: `PLUGIN` or `APP`;
    None when they are one version, or when one is no version of numbers (a damaged manifest
    too), since then neither is behind the other. Two manifests of the same bytes are one
    version, read with no parse."""
    manifest = manifest_of(agent)
    if same_bytes(f"{plugin}/{manifest}", f"{app}/{MANIFEST}"):
        return None
    theirs = numbers(version_of(plugin, manifest))
    mine = numbers(version_of(app))
    if theirs is None or mine is None or theirs == mine:
        return None
    return PLUGIN if theirs < mine else APP


def older_app(
    plugin: str, app: str, *, agent: str = "claude", slug: str | None = None
) -> str | None:
    """The older app's line: Lem's app at `app` is behind the plugin at `plugin`, and the
    owner's update of the app; in the session of the task `slug`, also the command that holds
    the task until that update, when it cannot go on without a command only the plugin's
    release has. None when the app is not behind."""
    if half_behind(plugin, app, agent=agent) != APP:
        return None
    words = APP_BEHIND.format(
        app=version_of(app), plugin=version_of(plugin, manifest_of(agent))
    )
    line = f"lem: {words}; the owner runs `{APP_UPDATE}`"
    if slug is None:
        return line
    wait = WAIT_APP.format(slug=slug)
    return (
        f"{line}. When the task cannot go on without the command, run `{wait}`: it holds "
        "the task until that update, which lifts the hold"
    )


def numbers(version: str) -> tuple[int, ...] | None:
    """`1.2.0` as (1, 2, 0); None for anything else."""
    parts = version.split(".")
    if not all(part.isdigit() for part in parts):
        return None
    return tuple(int(part) for part in parts)


def behind(
    plugin: str, app: str, then: str = RESTART, *, agent: str = "claude"
) -> str | None:
    """The line for the plugin at `plugin` and the app at `app` when their versions differ,
    naming the one that is behind with its update command, and `then`, what follows it; None
    when they are one version. Two manifests of the same bytes are one version, read with no
    parse."""
    manifest = manifest_of(agent)
    if same_bytes(f"{plugin}/{manifest}", f"{app}/{MANIFEST}"):
        return None
    theirs, mine = version_of(plugin, manifest), version_of(app)
    if theirs == mine:
        return None
    both = (theirs, mine)
    update = codex_update(mine) if agent == "codex" else PLUGIN_UPDATE
    return damaged(theirs, mine, then) or ordered(plugin, app, both, then, update)


def ordered(
    plugin: str, app: str, both: tuple[str, str], then: str, update: str
) -> str:
    """The line for two versions that both read, the plugin's and the app's: the half behind
    and its update command, or both commands when one is no version of numbers."""
    theirs, mine = both
    plugin_numbers, app_numbers = numbers(theirs), numbers(mine)
    if plugin_numbers is None or app_numbers is None:
        return (
            f"lem: Lem's plugin {theirs} ({plugin}) and Lem's app {mine} ({app}) are two "
            f"versions; the owner runs `{APP_UPDATE}` and `{update}`, and {then}"
        )
    if plugin_numbers < app_numbers:
        return (
            f"lem: Lem's plugin {theirs} ({plugin}) is behind Lem's app {mine}; the owner "
            f"runs `{update}` and {then}"
        )
    return (
        f"lem: Lem's app {mine} ({app}) is behind Lem's plugin {theirs}; the owner runs "
        f"`{APP_UPDATE}` and {then}"
    )


def damaged(theirs: str, mine: str, then: str) -> str | None:
    """The line for a half whose manifest does not read: it names the file and why, and the
    fix, to install that half again; None when both read."""
    for (half, fix), version in zip(AGAIN, (theirs, mine), strict=True):
        if version.startswith(UNREADABLE):
            return (
                "lem: Lem cannot tell whether Lem's plugin and Lem's app are two versions: "
                f"the {half}'s manifest is {version}; the owner {fix} and {then}"
            )
    return None


def same_bytes(one: str, other: str) -> bool:
    """Whether the two files hold the same bytes; False when one does not read."""
    try:
        return raw.read_bytes(one) == raw.read_bytes(other)
    except OSError:
        return False
