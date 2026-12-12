"""The answer of `lem land next SLUG --record`: where a landing stands, from the task's record, the
session's acts, the step lock's file and the forge's last look alone (`app/landing/next_record.py`),
with no fetch, no git and no call to the forge.

It names the task's status and hold, the due step and who takes it, the base it was read on and a
newer base a later record names, the job of the task at work (`job`), the end of the checks that
holds the task, whether the forge's last look calls its pull request conflicting, the refusal of
its merge on record, whether a word of the owner's is needed, the run of the checks that takes
longer than the last passed run, and the server's last look. `job` is the one fact a wake that
reaches the session after its step started needs: with a job at work, the session says nothing and
ends its turn.
"""

from typing import Literal

from lem.model.landing.on_record import Known
from lem.model.landing.world import Actor, Builder, Rest, Verb
from lem.records.base import Frozen, Moment, Sha
from lem.records.landing.merge import Refused

type JobKind = Literal["builder", "checks", "step", "merger"]


class Job(Frozen, frozen=True, kw_only=True):
    """A job of the task at work: a builder (`name` its job), the run of the checks, another step
    that holds the task's step lock (`name` the step), or a merge agent that has not answered
    (`name` the number of its start); since when, and the process that holds the lock."""

    kind: JobKind
    name: str | None = None
    since: Moment | None = None
    pid: int | None = None


class End(Frozen, frozen=True, kw_only=True):
    """The end of the checks that holds the task (`fixed.holding`): red, refused after its
    commands ran, or stopped, on the tip on record; its line, its tip and when."""

    outcome: Literal["passed", "red", "refused", "stopped"]
    say: str
    tip: Sha | None = None
    at: Moment


class Looked(Frozen, frozen=True, kw_only=True):
    """The board server's last look at the forge: when, how many seconds ago, whether it saw this
    task's pull request (`pull`) or is the workspace's last look (`workspace`), and why the file
    of the look did not read (`said`)."""

    at: Moment | None = None
    seconds: int | None = None
    of: Literal["pull", "workspace"] | None = None
    said: str | None = None


class Standing(Frozen, frozen=True, kw_only=True):
    """Where the task's landing stands: its status, its landing's phase, its hold and its line;
    the due step, why and who takes it (`actor`, none for a rest), and whether the step is the
    record's row of a landing that prepares (`record_step`) that the world may name otherwise;
    the base the step was read on (`base`) and a newer base a later record names (`moved`); the
    newest tip on record; the job at work; the end of the checks that holds the task; whether the
    forge's last look calls the open pull request conflicting at the proposed tip (`conflict`);
    the refusal of the merge of the proposed tip on record (`refused`); whether the hold waits
    for the owner's word (`hold_owner`), and whether a word of his is needed now (`owner`: that
    hold, his stop of the checks, or a step of his with no job at work); whether the run of the
    checks takes longer than the last passed run, and its line; the server's last look. `job`,
    `end` and `overdue` are printed also when they are none, so that the session reads each one."""

    task: str
    status: str
    phase: str | None = None
    hold: str | None = None
    hold_line: str | None = None
    hold_owner: bool = False
    step: Verb | Rest | Builder
    why: str
    actor: Actor | None = None
    record_step: bool = False
    base: Known | None = None
    moved: Known | None = None
    tip: Sha | None = None
    job: Job | None
    end: End | None
    conflict: bool = False
    refused: Refused | None = None
    owner: bool = False
    overdue: bool
    overdue_say: str | None = None
    looked: Looked = Looked()
