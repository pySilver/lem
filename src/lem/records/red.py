"""The check that each criterion's tests pass on the branch and fail on the base
(`criteria.cmd_red` on `main`), and a review's verdict on each test's failure on the base."""

from lem.records.base import Frozen, Moment, Sha, TaskPath


class RedTest(Frozen, frozen=True, kw_only=True):
    """One test of one criterion, run on both sides: the exits, what went wrong, the files of
    the task's folder that keep the end of what it printed on each side (`base_output`,
    `branch_output`), the digest of all it printed on the branch, masked (`branch_digest`), and
    the file that keeps all of it when it passed there past the end (`branch_whole`). A run of
    an older release lacks the keys it did not write; the release before reads past the new."""

    criterion: int
    command: str
    files: tuple[str, ...] = ()
    on_branch: int | None = None
    on_base: int | None = None
    problem: str | None = None
    base_output: TaskPath | None = None
    branch_output: TaskPath | None = None
    branch_digest: str | None = None
    branch_whole: TaskPath | None = None


class Proved(Frozen, frozen=True, kw_only=True):
    """The review's verdict on one test of a criterion, by the digest of that test's
    criterion, command, files, exit on the base and whether its branch output was kept
    (`evidence`, `green_proof.evidence`): whether the failure there shows that the behavior the
    change adds is absent and the test ran on the branch (`shows`), and why."""

    evidence: str
    shows: bool
    why: str


class WithoutTest(Frozen, frozen=True, kw_only=True):
    """A criterion with no test, and why."""

    criterion: int
    why: str


class SetupRun(Frozen, frozen=True, kw_only=True):
    """A setup command's run on one side, with its exit, failed or not (`cmd_red` on `main`
    printed each)."""

    on: str
    command: str
    exit: int


class Inputs(Frozen, frozen=True, kw_only=True):
    """The five inputs of a run: the tip and the base as full shas (a view shortens them), the
    plan's path (None on the fast track), the setup and the serial commands."""

    tip: Sha
    base: Sha
    plan: str | None = None
    setup: tuple[str, ...] = ()
    serial: tuple[str, ...] = ()


class Failed(Frozen, frozen=True, kw_only=True):
    """The newest run of the check that did not hold: the tip it ran on, and when it was
    written (`checks_criteria.with_red`). A run that holds after it, on the same tip or with the
    failure on the checked tip, is a later run, and a review before `at` read none of what that
    run printed (`green_proof.fenced`)."""

    tip: Sha
    at: Moment


class Red(Frozen, frozen=True, kw_only=True):
    """One run of the check: whether it holds, its tests, the criteria without a test, the
    changed files not laid over the base, every setup run, and the inputs. A run of the release
    before has a test with no `branch_output` (`checks.unheard`)."""

    ok: bool
    at: Moment
    digest: str
    inputs: Inputs
    tests: tuple[RedTest, ...] = ()
    without_a_test: tuple[WithoutTest, ...] = ()
    run_without: tuple[str, ...] = ()
    setup: tuple[SetupRun, ...] = ()
