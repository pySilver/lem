"""`lem` in a task's session whose hooks no longer reach Lem's app: the one refusal before a
command's dispatch (`lem.__main__`).

An upgrade can remove the keg that held the plugin or `LEM_HOOK_BIN`, and Claude Code then lets
calls through with no reach guard. Only an absolute path is read as gone, the plugin a reload
named too (`reloads.plugin_now`, `reloads.root_of`). Outside a task this guard has no work.

`plugin-gone` gives the hand-over to a fresh session of the same phase, which needs none of the
lost stage files. `cli/gone_words.py` lets through the root words, the task's hand-over and the
caller's own close. Once another session carries the task (`guarded.carrier`), only the root
words and that close go through, so that the old pane cannot write over the new `handoff.md`.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

from lem.cli import gone_words
from lem.hooks import reloads, where
from lem.hooks.main import FAILURES
from lem.kernel.envelope import Envelope, Refused

if TYPE_CHECKING:
    from collections.abc import Mapping

CODE = "plugin-gone"
# The pane's id in a fix, where the session runs outside agterm.
NO_PANE = "ID"
WHY = (
    "{path}, which the hooks of this session run, is gone: an update of Lem removed it, so no "
    "hook of this session reaches Lem's app any more, and its reach guard does not run. The "
    "task's work is kept: its "
    "record, its worktree and its commits stay as they are, and a fresh session of the same "
    "phase takes {slug} on"
)
HANDED_WHY = (
    "{path}, which the hooks of this session run, is gone: an update of Lem removed it. This "
    "session handed {slug} over already, and the task goes on in its session {carrier}"
)
HANDED_FIX = (
    "do nothing more for {slug} in this session: run `{close}` in the background, say in one "
    "line that {slug} goes on in its newer session, and stop"
)
STEPS = (
    "{slug} goes on in a fresh session of the same phase, whose hooks run. A builder or another "
    "subagent does none of this: it ends its work and says in its reply that `lem` refused "
    "with `plugin-gone`. The session's own agent takes these steps, in this order, and runs no "
    "other `lem` command; when one of them refuses with a fix that names another `lem` "
    "command, that command is the owner's: say it in one line, and stop, but for the cases of "
    "step 4. 1. Wait until each builder, subagent and test run that this session started has "
    "ended, or stop it, and start none. 2. Commit the finished work in the task's worktree; "
    "what is not finished goes into the handoff. 3. Write `handoff.md` in the task directory "
    "(`task directory:` in `session.md`), whole: the first line `task: {slug} · from PHASE · "
    "written: YYYY-MM-DDTHH:MMZ`, PHASE the phase this session works in (shape, build, land or "
    "fast), the one it opened in when `lem task show {slug}` refuses with `record-unread`, and "
    "the time UTC now. Keep the useful facts of the handoff you read, even one without "
    "Constraints. Write each heading with at least one line (`none` where there is nothing). "
    "Under `## Settled`, decisions by number and local choices with their reasons. Under "
    "`## Constraints`, only the limits still in force. Under `## Open`, one line for each "
    "span that this session started, or took over "
    "from the `handoff.md` it read at its start, and did not end: its name and job, that its "
    "builder ended, and the commit it left. Under `## Next step`, the one step the fresh "
    "session takes first: the step that the last line `lem: {slug} WHY` this session got asked "
    "for, when it is not done (`lem task sync {slug}` after a `sync` line), else in the landing "
    "`lem land next {slug}` and the step it names. The fresh session runs `lem task show "
    "{slug}` and `lem decisions list {slug}` first and follows the record on every conflict. "
    "Under `## Failed`, each attempt another agent could repeat and its cause in the first "
    "sentence, even after a later success. Under `## Changed files`, one line for each "
    "file not committed yet: a hyphen, its path in backticks, a colon and its status; then the "
    "committed work on one line by its commits, `- the committed work: SHA, SHA`; `none` when "
    "this session changed no file. `lem session handoff {slug} --check` reads the file. 4. Run "
    "`lem probe remove {slug}` when this session made a probe; when the probe still stays, say "
    "in one line what holds it, and stop. Then run `lem session next {slug} --same`. When it "
    "refuses with `plan-limit`, say so in one line and stop: when the wait ends, Lem's server "
    "sends this session `lem: {slug} update`, and you take these steps again. When it refuses "
    "with `ended`, run `lem session close {slug} --session {pane} --why ended "
    "--when-unselected` in the background, and stop. When it refuses with another code, do "
    "what its fix says, then run it again. 5. Run the `close` it gives in the background, say "
    "its `say` in one line, and stop."
)


def refusal(argv: list[str], environ: Mapping[str, str]) -> Envelope | None:
    """The refusal of the command `argv` in the task's session of `environ` whose hooks no
    longer reach the app; None in every other session, and for a command that answers there."""
    slug = where.slug_of(environ)
    path = None if slug is None else gone_of(environ)
    if slug is None or path is None or answers(argv, environ, slug):
        return None
    return cut_off(argv, environ, slug, path)


def answers(argv: list[str], environ: Mapping[str, str], slug: str) -> bool:
    """Whether the command of `argv` answers in any session of the task `slug` whose hooks are
    gone: a root word, or the close of the caller's own pane."""
    return gone_words.rooted(argv) or gone_words.own_close(argv, environ, slug)


def cut_off(
    argv: list[str], environ: Mapping[str, str], slug: str, path: str
) -> Envelope | None:
    """The refusal of the command of `argv` in the session of the task `slug` whose `path`
    is gone: with the session that carries the task for a pane that handed it over, else with
    the steps of the hand-over, but for a command of the hand-over."""
    pane = pane_of(environ)
    carrier = carrier_of(environ, slug)
    if carrier is not None:
        return handed(slug, path, carrier, pane)
    if gone_words.handing(argv, environ, slug):
        return None
    steps = STEPS.format(slug=slug, pane=pane)
    return refused(WHY.format(path=path, slug=slug), steps)


def handed(slug: str, path: str, carrier: str, pane: str) -> Envelope:
    """The refusal in the pane `pane` that handed the task `slug` over to `carrier`: no steps,
    and the close of this pane once the owner has left it."""
    close = f"lem session close {slug} --session {pane} --why handoff --when-unselected"
    why = HANDED_WHY.format(path=path, slug=slug, carrier=carrier)
    return refused(why, HANDED_FIX.format(slug=slug, close=close))


def refused(why: str, fix: str) -> Envelope:
    """The envelope of the refusal `plugin-gone` with `why` and `fix`."""
    return Envelope(ok=False, refusal=Refused(code=CODE, why=why, fix=fix))


def gone_of(environ: Mapping[str, str]) -> str | None:
    """What the session's hooks need and an update removed: the absolute folder of the plugin
    the session runs now, or the absolute `root` of its reload record, that is no folder; or
    an absolute `LEM_HOOK_BIN` that is no program. None while all stand, or where the session
    names none of them as an absolute path."""
    for plugin in (reloads.plugin_now(environ), recorded_root(environ)):
        if plugin.startswith("/") and not Path(plugin).is_dir():
            return plugin
    hook = environ.get("LEM_HOOK_BIN", "")
    if hook.startswith("/") and not os.access(hook, os.X_OK):
        return hook
    return None


def recorded_root(environ: Mapping[str, str]) -> str:
    """The folder that the session's reload record names as `root`; empty where it names
    none, or where the record cannot be read."""
    try:
        return reloads.root_of(environ) or ""
    except FAILURES:
        return ""


def pane_of(environ: Mapping[str, str]) -> str:
    """The caller's pane of agterm, for a close the fix names."""
    from lem.app.sessions import guarded

    return guarded.pane_of(environ) or NO_PANE


def carrier_of(environ: Mapping[str, str], slug: str) -> str | None:
    """The newer session that carries the task `slug`, by its name and id, when Lem opened the
    caller's pane for the task before it (`guarded.carrier`), read from the task's session acts
    in the state of the session's own checkout; None otherwise, and when they do not read."""
    from lem.app.sessions import guarded, log

    checkout = gone_words.checkout_key(gone_words.session_folder(environ))
    acts = Path(checkout, where.STATE, "tasks", slug, log.ACTS)
    try:
        found = log.parsed(acts)
    except OSError:
        return None
    return guarded.carrier(found, guarded.pane_of(environ))
