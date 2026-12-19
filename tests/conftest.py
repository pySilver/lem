"""Give every test run a home of its own, and report its cases one line each.

The entry (`tests/__main__.py`) registers `Setup` before pytest reads its arguments; a direct run of
pytest, and each worker of pytest-xdist, gets it from `pytest_addoption` below, with a temporary
folder of its own. The lines are the controller's: with xdist it reads the cases each worker
collected and the reports each worker sends, and a worker prints nothing. Run by the entry, the
controller also writes its counts and the names of its failed cases into the entry's root,
where a full run, a landing or a release reads them; a level of any of them prints no `total:`
line, since the run prints the one total of all its levels.
After each phase of a case, the process that ran it takes the case's trips of the fence out of
the run's file and fails that phase with them (`lem.kernel.fence`).
"""

import json
import os
import shlex
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from textwrap import indent
from typing import TYPE_CHECKING

import pytest
from PIL import Image

from lem.adapters import browser_programs
from lem.kernel import fence
from levels import COUNTS, FAILED_CASES, LEVELS, secret_name

if TYPE_CHECKING:
    from collections.abc import Generator, Sequence

HERE = Path(__file__).resolve().parent
SETUP_PLUGIN = "lem-test-setup"
MARKED_TO_FAIL = "a case marked to fail is no check"
# The user property of a report whose case is marked to fail.
MARKED = "lem-marked-to-fail"
# xdist's report of a case whose worker died under it, which has no phase of its own.
CRASHED = "???"
# What a test must never inherit from the shell that started it: the owner's own Lem plugin
# (a version check against it stops every `lem`), his terminal's session, which a test that
# reaches the real agtermctl would change, his keys of Jev and OpenRouter, which a run of the real
# wiring would send, and git's variables, which aim every git a test starts at his configuration
# or at another repository (`tests/fakes/repo.git_env` sets the test's own), and his
# Plannotator's, of which `PLANNOTATOR_PAIRING` sends `inbox call` and `card` to his paired Inbox
# whatever the data folder says and `PLANNOTATOR_SESSION_TAG` names his session (Plannotator's
# `apps/hook/server/inbox-call-command.ts` and `card-command.ts`). Beside these two
# lists, every variable whose name says it holds a secret goes too (`levels.secret_name`): a case
# that fails and prints its environment would put its value into a check's output.
CLEARED_PREFIXES = ("LEM_", "AGTERM_", "JEV_", "OPENROUTER_", "GIT_", "PLANNOTATOR_")
CLEARED_NAMES = ("PYTHONPATH", "CLAUDE_PLUGIN_ROOT", "CLAUDE_ENV_FILE")
# The stand-in of the browser that takes the explainer page's picture (`stand_in_browser`).
STAND_IN = """#!/bin/sh
for word in "$@"; do
  case "$word" in
    --screenshot=*) /bin/cp {picture} "${{word#--screenshot=}}" ;;
  esac
done
"""


def isolate(config: pytest.Config, root: Path | None) -> None:
    """Point HOME, XDG_CONFIG_HOME and TMPDIR into `root`, turn the board server off, start in
    a folder of `root` that is in no repository, name `root` as the one place a test may hold a
    workspace, clear what the caller's shell would leak into a test, each variable whose name
    says it holds a secret among it, and give git an empty template folder. The entry starts
    pytest's child without those variables already; this cut is for a run of pytest that no entry
    started, and for every process it starts."""
    stack = ExitStack()
    config.add_cleanup(stack.close)
    if root is None:
        root = Path(
            stack.enter_context(tempfile.TemporaryDirectory(prefix="lem-test-"))
        )
    patch = stack.enter_context(pytest.MonkeyPatch.context())
    # An xdist worker keeps the root of the run, under which its own root and every case's
    # tmp_path are.
    run_root = (
        os.environ.get(fence.TEST_ROOT) if hasattr(config, "workerinput") else None
    )
    for name in tuple(os.environ):
        if (
            name.startswith(CLEARED_PREFIXES)
            or name in CLEARED_NAMES
            or secret_name(name)
        ):
            patch.delenv(name)
    # A test that runs `git init` or `git clone` with no `fakes.repo.git_env` (a landing's
    # machines, the lent place, the two counts) copies none of the machine's sample hooks
    # either: an empty template folder gives a repository its 2 files in place of 18.
    patch.setenv("GIT_TEMPLATE_DIR", "")
    for variable, folder in (
        ("HOME", root / "home"),
        ("XDG_CONFIG_HOME", root / "config"),
        ("TMPDIR", root / "tmp"),
    ):
        folder.mkdir()
        patch.setenv(variable, str(folder))
    # tempfile may have cached the host's temp root before pytest loaded us.
    patch.setattr(tempfile, "tempdir", str(root / "tmp"))
    patch.setattr(sys, "dont_write_bytecode", True)
    patch.setenv("LEM_SERVE", "off")
    # No case starts the developer's own browser: `lem land explainer --made` and `lem doctor`
    # find the stand-in first, in the Mac's folder of apps that `LEM_APPS` names.
    patch.setenv(browser_programs.APPS_NAMED, str(stand_in_browser(root / "apps")))
    # No test reaches the workspace of the checkout it runs in: the store refuses a workspace
    # outside this root (lem.store.guard), and every test starts in a folder of no repository.
    patch.setenv(fence.TEST_ROOT, run_root or str(root))
    work = root / "work"
    work.mkdir()
    patch.chdir(work)


def stand_in_browser(apps: Path) -> Path:
    """`apps`, a folder of apps whose Google Chrome is a stand-in: a shell script that writes a
    small PNG at the path of its `--screenshot=` word, and does nothing else."""
    program = apps / browser_programs.CHROME
    program.parent.mkdir(parents=True)
    picture = apps / "picture.png"
    Image.new("RGB", (8, 4), "white").save(picture, "PNG")
    program.write_text(
        STAND_IN.format(picture=shlex.quote(str(picture))), encoding="utf-8"
    )
    program.chmod(0o755)
    return apps


class Setup:
    """One plugin for both the entry and direct runs of pytest."""

    __name__ = SETUP_PLUGIN

    def __init__(self, root: Path | None = None) -> None:
        self.root = root
        self.duplicates: dict[str, str] = {}
        # The run's root, which holds the file of the fence's trips (lem.kernel.fence).
        self.run_root: Path | None = None

    def pytest_addoption(self, parser: pytest.Parser) -> None:
        parser.addoption(
            "--lem-lines", action="store_true", help="print a line for each case"
        )
        parser.addoption(
            "--lem-level",
            choices=LEVELS,
            help="the level the entry runs (levels.py); each level of full or landing gets full",
        )

    @pytest.hookimpl(tryfirst=True)
    def pytest_configure(self, config: pytest.Config) -> None:
        isolate(config, self.root)
        self.run_root = Path(os.environ[fence.TEST_ROOT])
        if config.getoption("lem_lines") and not hasattr(config, "workerinput"):
            if config.getoption("capture") != "fd" or config.getoption("runxfail"):
                raise pytest.UsageError(
                    "--lem-lines requires fd capture and normal xfail handling"
                )
            # The terminal plugin stays, for the options other plugins read (inline-snapshot
            # reads --color); its reporter, which would print over the lines, is blocked.
            config.pluginmanager.set_blocked("terminalreporter")
            config.pluginmanager.register(
                Lines(
                    config.rootpath,
                    counts_file=None if self.root is None else self.root / COUNTS,
                    part=config.getoption("lem_level") == "full",
                )
            )

    @pytest.hookimpl(tryfirst=True)
    def pytest_collection_modifyitems(self, items: list[pytest.Item]) -> None:
        # A TestCase imported into a second file is collected there too: one case, two
        # names. Its second name fails, in each xdist worker as in one process.
        seen: dict[str, str] = {}
        for item in items:
            case = shared_case(item)
            if case is None:
                continue
            if case in seen:
                self.duplicates[item.nodeid] = (
                    f"duplicate case: {case} is collected as {seen[case]} too; import "
                    "its module, not its class"
                )
            seen.setdefault(case, item.nodeid)

    @pytest.hookimpl(tryfirst=True)
    def pytest_runtest_setup(self, item: pytest.Item) -> None:
        if item.nodeid in self.duplicates:
            pytest.fail(self.duplicates[item.nodeid], pytrace=False)

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_makereport(
        self, item: pytest.Item, call: pytest.CallInfo[None]
    ) -> Generator[None, pytest.TestReport, pytest.TestReport]:
        # Marked where the item is, so the mark travels with the report to xdist's controller.
        report = yield
        if marked_to_fail(item):
            report.user_properties.append((MARKED, True))
        if self.run_root is not None:
            tripped(report, fence.taken(self.run_root, item.nodeid))
        return report

    @pytest.fixture(scope="module", autouse=True)
    @staticmethod
    def unittest_module_cleanups(request: pytest.FixtureRequest) -> None:
        # Register before the module's xUnit fixture, so that this runs last even
        # when setUpModule fails and the xUnit fixture never reaches its yield.
        request.addfinalizer(unittest.doModuleCleanups)

    @pytest.hookimpl(tryfirst=True)
    def pytest_pycollect_makeitem(
        self, collector: pytest.Collector, name: str, obj: object
    ) -> None:
        if (
            isinstance(collector, pytest.Module)
            and name == "load_tests"
            and callable(obj)
        ):
            raise collector.CollectError(
                f"{collector.obj.__name__}: convert load_tests to discoverable tests"
            )


def tripped(report: pytest.TestReport, trips: Sequence[fence.Trip]) -> None:
    """Fail the phase of `report` when its case reached a path outside the run's root in it:
    the fence faulted where the case may not look (a hook exits 0, a command exits 3, a loop of
    the board logs and goes on), and the trip it kept is the case's failure, its last line."""
    if not trips:
        return
    said = "; ".join(trip.said() for trip in trips)
    before = report.longreprtext if report.failed else ""
    report.outcome = "failed"
    report.longrepr = f"{before}\n{said}" if before else said


def pytest_addoption(pluginmanager: pytest.PytestPluginManager) -> None:
    # Pytest has processed plugin requests by the time it registers this conftest.
    addopts = shlex.split(os.environ.get("PYTEST_ADDOPTS", ""))
    for name, requests_plugin in (
        ("PYTEST_ADDOPTS", any(arg.startswith("-p") for arg in addopts)),
        ("PYTEST_PLUGINS", bool(os.environ.get("PYTEST_PLUGINS"))),
    ):
        if requests_plugin:
            raise pytest.UsageError(
                f"{name} controls pytest plugins. Run .venv/bin/python -I -B tests "
                "--level LEVEL."
            )
    if not pluginmanager.has_plugin(SETUP_PLUGIN):
        pluginmanager.register(Setup())


def dotted(path: Path, rootdir: Path) -> str:
    """A test file's name for its cases: its path from the tests' folder (or from pytest's
    root), with dots, so two folders may each hold a test_store.py."""
    for base in (HERE, rootdir):
        if path.is_relative_to(base):
            return ".".join(path.relative_to(base).with_suffix("").parts)
    return path.stem


def case_name(rootdir: Path, nodeid: str) -> str:
    """`unit.core.test_store.Races.test_stale_expect`, and `[params]` for a parametrized one."""
    where, *names = nodeid.split("::")
    return ".".join((dotted(rootdir / where, rootdir), *names))


def shared_case(item: pytest.Item) -> str | None:
    """A unittest case by the class that defines it, which two files can share."""
    cls = getattr(item, "cls", None)
    if cls is None or not issubclass(cls, unittest.TestCase):
        return None
    return f"{cls.__module__}.{cls.__qualname__}.{item.name}"


def marked_to_fail(item: pytest.Item) -> bool:
    if item.get_closest_marker("xfail") is not None:
        return True
    return isinstance(item, pytest.Function) and any(
        getattr(obj, "__unittest_expecting_failure__", False)
        for obj in (item.obj, item.cls)
    )


def reason(report: pytest.TestReport) -> str:
    if hasattr(report, "wasxfail"):
        detail = MARKED_TO_FAIL
    elif report.skipped and isinstance(report.longrepr, tuple):
        detail = report.longrepr[2].removeprefix("Skipped: ")
    else:
        crash = getattr(report.longrepr, "reprcrash", None)
        detail = crash.message if crash else report.longreprtext
        lines = detail.strip().splitlines()
        if lines:
            detail = lines[0] if isinstance(report, pytest.SubtestReport) else lines[-1]
        else:
            detail = report.outcome
    if isinstance(report, pytest.SubtestReport):
        detail = f"{report.head_line}: {detail}"
    return r"\n".join(detail.splitlines())


class Lines:
    """Count the collected cases, give each one result line, and add them up at the end.
    Each line of a case (its result, its problems, its details) prints in the order of the
    collection, whatever order the workers end the cases in, so two runs with the same
    results print the same text."""

    def __init__(
        self, rootdir: Path, *, counts_file: Path | None = None, part: bool = False
    ) -> None:
        self.rootdir = rootdir
        # Where the counts go for the entry, and whether this run is one level of a full run or a
        # landing.
        self.counts_file = counts_file
        self.part = part
        self.names: dict[str, str] = {}
        # The collected cases in their order, each one's place in it, and how many cases from
        # the first have printed their result lines.
        self.order: tuple[str, ...] = ()
        self.places: dict[str, int] = {}
        self.printed = 0
        # The result lines of each case that ended and whose place has not printed yet.
        self.waiting: dict[str, list[str]] = {}
        self.collections: list[tuple[str, ...]] = []
        self.results: set[str] = set()
        self.reports: dict[str, list[pytest.TestReport]] = {}
        self.counts = {"ok": 0, "SKIP": 0, "FAIL": 0}
        # The node ids of the failed cases, which the counts' file names for the entry.
        self.failures: list[str] = []
        self.deselected = 0
        # The files (or folders) whose collection failed: their cases are in no count.
        self.uncollected: set[str] = set()
        # The problems and details of the collection and of the run as a whole, then those of
        # each case by its node id.
        self.problems: list[str] = []
        self.diagnostics: list[str] = []
        self.case_problems: dict[str, list[str]] = {}
        self.details: dict[str, list[str]] = {}

    def pytest_deselected(self, items: list[pytest.Item]) -> None:
        self.deselected += len(items)

    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        problem = f"collection {report.outcome}: {report.nodeid}"
        if not report.passed:
            self.uncollected.add(report.nodeid)
        if not report.passed and problem not in self.problems:
            # xdist sends each worker's report of one module's failure
            self.problems.append(problem)
            self.diagnostics.append(report.longreprtext)
        self.diagnostics.extend(
            f"{label}\n{content}" for label, content in report.sections
        )

    def collected(self, nodeids: Sequence[str]) -> None:
        """Take the collected cases, once; with xdist, each worker's must be the same."""
        if self.collections:
            if tuple(nodeids) not in self.collections:
                self.problems.append("the workers collected different cases")
            return
        self.collections.append(tuple(nodeids))
        print(f"collected {len(nodeids)}", flush=True)
        names: set[str] = set()
        for nodeid in nodeids:
            name = case_name(self.rootdir, nodeid)
            if name in names:
                self.problems.append(f"duplicate case: {name}")
            self.names[nodeid] = name
            names.add(name)
        self.order = tuple(self.names)
        self.places = {nodeid: at for at, nodeid in enumerate(self.order)}

    def pytest_collection_finish(self, session: pytest.Session) -> None:
        self.collected([item.nodeid for item in session.items])

    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(
        self, node: object, ids: Sequence[str]
    ) -> None:
        self.collected(ids)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if (
            isinstance(report, pytest.SubtestReport)
            and report.passed
            and not report.sections
            and not hasattr(report, "wasxfail")
        ):
            return
        if report.when == CRASHED:
            self.crashed(report)
            return
        self.reports.setdefault(report.nodeid, []).append(report)

    def crashed(self, report: pytest.TestReport) -> None:
        """The worker running a case died: the case fails, with xdist's words."""
        name = self.names.get(report.nodeid, report.nodeid)
        self.reports.pop(report.nodeid, None)
        self.results.add(report.nodeid)
        self.counts["FAIL"] += 1
        self.failures.append(report.nodeid)
        self.ended(report.nodeid, f"FAIL {name}: {reason(report)}")

    def ended(self, nodeid: str, *lines: str) -> None:
        """Hold the lines of the case `nodeid`, then print each case that is next in the order
        of the collection. A later line of a case whose place printed already prints at once:
        a worker that died after the case's end gives it a second line."""
        if self.places.get(nodeid, len(self.places)) < self.printed:
            for line in lines:
                print(line, flush=True)
            return
        self.waiting.setdefault(nodeid, []).extend(lines)
        while (
            self.printed < len(self.order) and self.order[self.printed] in self.waiting
        ):
            for line in self.waiting.pop(self.order[self.printed]):
                print(line, flush=True)
            self.printed += 1

    def in_order(self, by_case: dict[str, list[str]]) -> list[str]:
        """The lines of `by_case`, those of the collected cases in the order of the collection,
        then those of a node id the collection does not hold, sorted by it."""
        known = [nodeid for nodeid in self.names if nodeid in by_case]
        stray = sorted(by_case.keys() - self.names.keys())
        return [line for nodeid in (*known, *stray) for line in by_case[nodeid]]

    def pytest_runtest_logfinish(self, nodeid: str) -> None:
        name = self.names.get(nodeid)
        reports = self.reports.pop(nodeid, [])
        if name is None or nodeid in self.results:
            self.case_problems.setdefault(nodeid, []).append(
                f"unexpected or repeated result: {nodeid}"
            )
            return

        phases = [
            report for report in reports if not isinstance(report, pytest.SubtestReport)
        ]
        expected = (
            ["setup", "call", "teardown"]
            if phases and phases[0].passed
            else ["setup", "teardown"]
        )
        if [report.when for report in phases] != expected:
            self.case_problems.setdefault(nodeid, []).append(
                f"incomplete or repeated reports: {name}"
            )
            # The case ended with no result line: the cases after it need not wait for it.
            self.ended(nodeid)
            return

        self.results.add(nodeid)
        self.say_result(nodeid, name, reports)

    def say_result(
        self, nodeid: str, name: str, reports: list[pytest.TestReport]
    ) -> None:
        bad = [
            report for report in reports if report.failed or hasattr(report, "wasxfail")
        ]
        skips = [report for report in reports if report.skipped]
        marked = any((MARKED, True) in report.user_properties for report in reports)
        if marked or bad:
            self.counts["FAIL"] += 1
            self.failures.append(nodeid)
            why = MARKED_TO_FAIL if marked else reason(bad[0])
            line = f"FAIL {name}: {why}"
        elif skips:
            self.counts["SKIP"] += 1
            line = f"SKIP {name}: {reason(skips[0])}"
        else:
            self.counts["ok"] += 1
            line = f"ok   {name}"

        sections = dict.fromkeys(
            section for report in reports for section in report.sections
        )
        if bad or sections:
            details = self.details.setdefault(nodeid, [])
            details.append(f"== {name}")
            for report in bad:
                title = (
                    report.head_line
                    if isinstance(report, pytest.SubtestReport)
                    else report.when
                )
                if report.longreprtext:
                    details.append(f"{title}\n{report.longreprtext}")
            details.extend(f"{label}\n{content}" for label, content in sections)
        self.ended(nodeid, line)

    def add_up(self) -> str:
        """The run's last line; a problem too when passed and skipped miss the collected."""
        collected = len(self.names)
        passed, skipped, failed = (self.counts[key] for key in ("ok", "SKIP", "FAIL"))
        if not collected:
            self.problems.append("the selection collected no cases")
        if passed + skipped + failed != collected:
            self.problems.append(
                f"{passed} passed and {skipped} skipped and {failed} failed "
                f"are not the {collected} collected"
            )
        total = (
            f"total: collected {collected}, passed {passed}, skipped {skipped}, "
            f"failed {failed}"
        )
        if not self.uncollected:
            return total
        # A file that did not collect leaves its cases out of every count above, so the last
        # line says so, and the run fails whatever pytest's own status was.
        uncollected = len(self.uncollected)
        self.problems.append(
            f"test files that did not collect: {uncollected}; their cases are in no count"
        )
        return f"{total}, not collected {uncollected}"

    def summary(self) -> dict[str, int]:
        """The counts a full run, a landing or a release reads (levels.COUNTED), once `add_up`
        has run."""
        return {
            "collected": len(self.names),
            "passed": self.counts["ok"],
            "skipped": self.counts["SKIP"],
            "failed": self.counts["FAIL"],
            "uncollected": len(self.uncollected),
            "problems": len(self.problems),
        }

    def failed_cases(self) -> list[str]:
        """The name of each failed case, in the order of the collection."""
        order = {nodeid: at for at, nodeid in enumerate(self.names)}
        return [
            self.names.get(nodeid, nodeid)
            for nodeid in sorted(
                self.failures, key=lambda one: order.get(one, len(order))
            )
        ]

    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self, session: pytest.Session) -> None:
        for line in self.in_order(self.waiting):
            print(line, flush=True)
        self.problems.extend(self.in_order(self.case_problems))
        if self.deselected:
            self.problems.append(f"the run deselected {self.deselected} cases")
        self.problems.extend(
            f"no result: {name}"
            for nodeid, name in self.names.items()
            if nodeid not in self.results
        )
        total = self.add_up()

        for detail in [*self.problems, *self.diagnostics, *self.in_order(self.details)]:
            if detail:
                print(indent(detail, "  "), flush=True)
        if self.counts_file is not None:
            written = {**self.summary(), FAILED_CASES: self.failed_cases()}
            self.counts_file.write_text(json.dumps(written))
        if not self.part:
            print(total, flush=True)
        if session.exitstatus in (
            pytest.ExitCode.OK,
            pytest.ExitCode.NO_TESTS_COLLECTED,
        ):
            session.exitstatus = (
                pytest.ExitCode.TESTS_FAILED
                if self.counts["FAIL"] or self.problems
                else pytest.ExitCode.OK
            )
