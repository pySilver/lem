"""The check of `rebuild.log` after a stop of the landing during a command
(`is_a_stop` of `tests/unit/landing/shell_notice.py`): the shell's job notice of the stopped
`sleep` may stand between the command's line and the stop's, and no other line may. Whatever
signal stopped the landing, its group got a term (`procs.stop_group`), so the notice names the
term, and the stop's line names the landing's signal."""

import signal

import pytest

from unit.landing.shell_notice import is_a_stop

COMMAND = "sleep 30 & echo $! > child; wait"
CHILD = 84160


def notice(child: int = CHILD, sign: signal.Signals = signal.SIGTERM) -> str:
    """The shell's job notice of the `sleep` numbered `child` that `sign` ended, as the red run of
    the landing check of the task fewer-lem-commands wrote it (2026-12-05, macOS)."""
    return f"/bin/sh: line 1: {child} {signal.strsignal(sign)}          sleep 30\n"


def stopped(sign: signal.Signals, between: str = "") -> str:
    return f"$ {COMMAND}\n{between}stopped by signal {sign.value}\n"


SIGNS = pytest.mark.parametrize(
    "sign", [signal.SIGTERM, signal.SIGINT], ids=["term", "interrupt"]
)


@SIGNS
def test_a_log_with_the_shells_notice_of_the_stopped_sleep_is_a_stop(
    sign: signal.Signals,
) -> None:
    log = stopped(sign, notice())
    assert is_a_stop(log, command=COMMAND, child=CHILD, sign=sign)


@SIGNS
def test_a_log_with_no_notice_is_a_stop(sign: signal.Signals) -> None:
    assert is_a_stop(stopped(sign), command=COMMAND, child=CHILD, sign=sign)


@SIGNS
@pytest.mark.parametrize(
    "log",
    [
        # no stop's line
        f"$ {COMMAND}\n",
        # another command's line
        "$ sleep 60\nstopped by signal {value}\n",
        # a second copy of the command's line
        f"$ {COMMAND}\n$ {COMMAND}\nstopped by signal {{value}}\n",
        # the notice of another job
        f"$ {COMMAND}\n{{other}}stopped by signal {{value}}\n",
        # the notice after the stop's line
        f"$ {COMMAND}\nstopped by signal {{value}}\n{{own}}",
        # a notice of an interrupt, which the group never gets
        f"$ {COMMAND}\n{{interrupt}}stopped by signal {{value}}\n",
    ],
    ids=[
        "no-stop",
        "another-command",
        "two-commands",
        "another-job",
        "after-the-stop",
        "an-interrupt-notice",
    ],
)
def test_a_log_with_a_wrong_line_of_the_rebuild_is_no_stop(
    log: str, sign: signal.Signals
) -> None:
    wrong = log.format(
        value=sign.value,
        other=notice(CHILD + 1),
        own=notice(),
        interrupt=notice(sign=signal.SIGINT),
    )
    assert not is_a_stop(wrong, command=COMMAND, child=CHILD, sign=sign)
