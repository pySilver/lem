"""The job notice that the shell of a stopped command may write into `rebuild.log`
(`app/landing/rebuild_run.py`). A signal that stops the command's group ends its background
`sleep` and its shell both; when the shell reaps the `sleep` before its own signal ends it, it
writes a line for that job into the log, between the command's line and the stop's
(`/bin/sh: line 1: 84160 Terminated: 15          sleep 30`, in the landing check of the task
fewer-lem-commands, 2026-12-05, on macOS). Which of the two comes first is a race, so a case that
compares the whole log takes that one line out first, and only that line."""

import re
import signal

from lem.app.landing import rebuild_run


def without_notice(log: str, *, child: int, sign: signal.Signals) -> str:
    """`log` without the shell's job notice of the `sleep` numbered `child` that `sign` ended,
    when that notice is its second line; any other text is left as it is. The notice names the
    signal as the system's `strsignal` does: `Terminated: 15` on macOS, `Terminated` on Linux."""
    shell = re.escape(rebuild_run.SHELL)
    ended = re.escape(str(signal.strsignal(sign)))
    notice = rf"{shell}: line \d+: {child} {ended} +sleep \d+\n"
    return re.sub(rf"\A([^\n]*\n){notice}", r"\g<1>", log, count=1)


def is_a_stop(log: str, *, command: str, child: int, sign: signal.Signals) -> bool:
    """Whether `log` is that of `command` stopped by `sign`: its command line, then the stop's
    line, with the shell's job notice of the `sleep` numbered `child` between them or not. The
    stop's line names `sign`, the landing's signal; the notice names a term whatever `sign` is,
    since the landing ends the command's group with a term (`procs.stop_group`), and the group,
    a session of its own, gets no signal sent to the landing."""
    stopped = f"$ {command}\nstopped by signal {sign.value}\n"
    return without_notice(log, child=child, sign=signal.SIGTERM) == stopped
