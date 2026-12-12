"""A tool that is not there, or that does not answer within its runner's time limit, is a
failure that names the tool, never an empty answer
(`docs/plans/2026-12-11-suite-git-acts-and-cleanup.md`, task 4; X057 of the merged list).

Each of the five runners runs with a PATH that holds no such program, then with a program of
that name that sleeps far past a time limit set to 0.1 seconds. The case asserts no time.
"""

from functools import partial
from typing import TYPE_CHECKING

import pytest

from lem.adapters import (
    agterm_ctl,
    forge_gh_shell,
    git_cli_shell,
    plannotator_run,
    tracker_gh_shell,
)
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

# Each runner: the program it runs, what names the tool when it is absent and when it sleeps
# (the tool of `Unanswered`, or the code of the refusal), and its call.
RUNNERS: dict[str, tuple[str, str, str]] = {
    "git": ("git", "git", "git"),
    "forge": ("gh", "no-gh", "gh"),
    "tracker": ("gh", "no-gh", "gh"),
    "agtermctl": ("agtermctl", "agtermctl", "agtermctl"),
    "plannotator": ("plannotator", "no-plannotator", "plannotator"),
}
LIMITS = (
    (git_cli_shell, "TIMEOUT"),
    (forge_gh_shell, "TIMEOUT"),
    (tracker_gh_shell, "TIMEOUT"),
    (agterm_ctl, "TIMEOUT"),
    (plannotator_run, "SECONDS"),
)


def call_of(runner: str, folder: Path, environ: dict[str, str]) -> Callable[[], object]:
    """One call of the runner, with `environ`, in `folder`."""
    calls: dict[str, Callable[[], object]] = {
        "git": partial(git_cli_shell.Shell(environ=environ).tried, folder, "status"),
        "forge": partial(
            forge_gh_shell.Gh(checkout=folder, environ=environ).tried, "version"
        ),
        "tracker": partial(
            tracker_gh_shell.GhRun(checkout=folder, environ=environ).tried, "version"
        ),
        "agtermctl": partial(agterm_ctl.ctl, environ, "tree"),
        "plannotator": partial(
            plannotator_run.PlannotatorRun(checkout=folder, environ=environ).ran,
            "inbox",
        ),
    }
    return calls[runner]


def named(error: Exception) -> str:
    """What names the tool in the failure: the tool of `Unanswered`, or a refusal's code."""
    if isinstance(error, Unanswered):
        return error.tool
    assert isinstance(error, Refusal)
    return error.code


CASES = [(runner, state) for runner in RUNNERS for state in ("absent", "sleeps")]


@pytest.mark.parametrize(
    ("runner", "state"), CASES, ids=[f"{runner}-{state}" for runner, state in CASES]
)
def test_a_tool_that_is_absent_or_does_not_answer_is_a_failure_that_names_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, runner: str, state: str
) -> None:
    program, absent, sleeps = RUNNERS[runner]
    folder = tmp_path / "bin"
    folder.mkdir()
    if state == "sleeps":
        script = folder / program
        script.write_text("#!/bin/sh\nexec /bin/sleep 600\n")
        script.chmod(0o755)
    for module, name in LIMITS:
        monkeypatch.setattr(module, name, 0.1)
    call = call_of(runner, tmp_path, {"PATH": str(folder)})
    with pytest.raises((Unanswered, Refusal)) as failed:
        call()
    assert named(failed.value) == (absent if state == "absent" else sleeps)
