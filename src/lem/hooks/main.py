"""The command `lem-hook SELECTOR`: the plugin's hooks, on the standard library only.

    corrections      UserPromptSubmit: the owner's message for the correction queue
    serve            SessionStart (startup, resume): the board server's start, detached
    session-start    SessionStart (every source): the task's session on record, the plugin's
                     folder for the session's commands, the older app's line, the other `lem`,
                     and the lines of an open that a new conversation of the pane takes off
    precompact       PreCompact: the form of a task's compaction summary
    stop             Stop, async: the waiting mark of an open page
    reach            PreToolUse (Bash and the edit tools): what an agent of a task's session
                     may reach, and the load fence of its test runs, in one process

`hooks/run` starts it with the hook's event on stdin, and passes its output on only when it
exited 0: a hook that fails never fails the session, and says nothing but for `reach`, whose
fault `hooks/run` answers with its own text match and warning. A selector's module is
imported only when it runs. Every selector runs its own work whatever the version of the plugin
the agent loaded (`CLAUDE_PLUGIN_ROOT` in Claude Code, `PLUGIN_ROOT` in Codex, whose hooks set
`LEM_AGENT=codex`), as on Lem's own build of `main` (`switch.py`): a new release stops no live
session (the plan live-sessions-take-a-new-release-without-a-stop, task 1). Only `session-start`
reads the versions, and says the older app's line (`versions.older_app`) when this app is behind
the plugin and is no build of `main`.
"""

import importlib
import os
import sys

from lem.hooks import switch, versions

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

# Each selector and the module that answers it with `answer(environ, behind) -> str`.
SELECTORS = (
    ("corrections", "lem.hooks.corrections"),
    ("serve", "lem.hooks.serve"),
    ("session-start", "lem.hooks.session"),
    ("precompact", "lem.hooks.precompact"),
    ("stop", "lem.hooks.stop"),
    ("reach", "lem.hooks.reach"),
)
# Every failure a hook's work can raise, written out: an `Exception` caught whole is refused by
# the gates, and `contextlib.suppress` costs an import that every hook would pay.
FAILURES = (
    ArithmeticError,
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
# The one selector that reads the versions, and says the older app's line.
SAYS_BEHIND = "session-start"


def run(selector: str, environ: Mapping[str, str]) -> str:
    """What the hook `selector` prints: nothing for a selector Lem has not, nothing from an
    app whose own files are not whole (it cannot tell its version), else the selector's own
    answer, whatever the versions; `session-start` is given the older app's line, when this
    app is behind the plugin and is no build of `main`."""
    module = dict(SELECTORS).get(selector)
    app = versions.app_root()
    if module is None or app is None:
        return ""
    behind = None
    if selector == SAYS_BEHIND and switch.build_of(app, environ) is None:
        behind = version_notice(app, environ)
    return importlib.import_module(module).answer(environ, behind)


def version_notice(app: str, environ: Mapping[str, str]) -> str | None:
    """The older app's line when the app is behind the plugin of the session's agent: Claude
    Code names its plugin `CLAUDE_PLUGIN_ROOT`, Codex `PLUGIN_ROOT`, and a launch line of Lem's
    `LEM_PLUGIN_ROOT`; None for a plugin of the app's release or an older one."""
    agent = environ.get("LEM_AGENT", "claude")
    key = "PLUGIN_ROOT" if agent == "codex" else "CLAUDE_PLUGIN_ROOT"
    plugin = environ.get(key) or environ.get("LEM_PLUGIN_ROOT", "")
    return versions.older_app(plugin, app, agent=agent) if plugin else None


def main() -> None:
    """Answer the hook that the first argument names, on its event, and exit 0 whatever
    happens: a hook that fails says nothing, and a session never fails on one. `os._exit`,
    not `sys.exit`: a flush at the interpreter's exit that fails would print on stderr."""
    selector = "".join(sys.argv[1:2])
    try:
        said(run(selector, os.environ))
    except FAILURES:
        os._exit(0)
    os._exit(0)


def said(words: str) -> None:
    """Print the hook's words, whole."""
    sys.stdout.write(words)
    sys.stdout.flush()
