"""The line after Click's usage error in a session whose plugin is newer than this app (the plan
live-sessions-take-a-new-release-without-a-stop, task 1; criterion 9).

Two versions stop no command: a session whose plugin is newer than the app runs every command the
app has, and only a command or an option that the plugin's texts call and the app lacks ends as
Click's usage error, exit 2. In a session whose `session-start` hook named its plugin in
`LEM_PLUGIN_ROOT`, and whose plugin now (`reloads.plugin_now`: that one, or the newer one a reload
of the session loaded since) is newer than this app (`versions.half_behind`), that error
gets one more line on standard error, the older app's line (`versions.older_app`): Lem's app and
its release, the plugin's release, and the owner's update of the app; in a task's session
(`LEM_TASK`, or the owner's own session while a task's shape runs there, found as the hooks find
it), also `lem task wait-app SLUG`, which holds the task until that update when it cannot go on
without the command. The line writes no hold: the same exit 2 comes from a typo or a missing
argument, which the session puts right and goes on. The exit stays 2, and an older plugin, or
one of the app's release, gets Click's error alone.

This is the one writer of the older app's line after a usage error; the text is
`versions.older_app`, which the `session-start` hook shows too, and `older_words.py` writes the
other lines after a usage error and no copy of this one. Read only on a usage error.
"""

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from lem.hooks import reloads, versions, where
from lem.kernel import paths
from lem.launch import repo_of

if TYPE_CHECKING:
    from collections.abc import Mapping


def line(argv: list[str], environ: Mapping[str, str]) -> str | None:
    """The older app's line for a usage error of `argv` in the session of `environ`; None when
    the session named no plugin, or when the app is not behind it."""
    plugin = reloads.plugin_now(environ)
    if not plugin:
        return None
    agent = environ.get("LEM_AGENT", "claude")
    app = str(paths.root())
    if versions.half_behind(plugin, app, agent=agent) != versions.APP:
        return None
    slug = where.slug_of(environ) or here_task(argv, environ)
    return versions.older_app(plugin, app, agent=agent, slug=slug)


def here_task(argv: list[str], environ: Mapping[str, str]) -> str | None:
    """The task whose shape runs in the owner's own session, the session of this command, by
    its agterm session and pane (`hooks/here.py`), from the folder the command starts in."""
    named = repo_of(argv)
    start = Path.cwd() if named is None else Path(named)
    checkout = where.checkout_here({"cwd": str(start)}, environ)
    return where.here_slug(checkout, environ) if checkout else None


def said(argv: list[str], environ: Mapping[str, str]) -> None:
    """Write the older app's line on standard error when it is due; a failure to tell writes
    nothing, so that the usage error stays Click's own."""
    try:
        found = line(argv, environ)
    except OSError, ValueError:
        return
    if found is not None:
        sys.stderr.write(f"{found}\n")
