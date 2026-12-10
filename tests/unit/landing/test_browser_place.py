"""Lem's browser level lends its landing's place and returns ahead of the queue.

The child runs the test entry's real browser lock context without starting Chromium. A
socket pauses it at each wait and inside the context. The same test reaches the landing
gate on a revision where the browser level blocks on the lock without lending a place.
The full run keeps its landing's place while it holds its machine lock.
"""

import os
import socket
import subprocess
import sys
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from fakes.records import record
from lem.app.landing import checks_gate, checks_serial, checks_tellers
from lem.kernel import folders, locks
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Generator

    import pytest


ENTRY = Path(__file__).resolve().parents[2] / "__main__.py"
LANDING_B = "export-notes"
# The stall limit from the places cases. The socket messages, not this limit, order the test.
REACH = 600

RUN_BROWSER = """
import fcntl
import importlib.util
import os
import socket
import sys
import time
from pathlib import Path

def paused(channel, edge):
    channel.sendall(edge)
    if not channel.recv(1):
        sys.exit(0)

source, fd, full_lock = sys.argv[1:]
with socket.socket(fileno=int(fd)) as channel:
    # Give the gate's gauges a pause that ends when the parent answers.
    sleep = time.sleep
    time.sleep = lambda seconds: paused(channel, b"w")
    from lem.app.landing import checks_gate
    time.sleep = sleep

    spec = importlib.util.spec_from_file_location("lem_test_entry", source)
    entry = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = entry
    spec.loader.exec_module(entry)
    sys.path.insert(0, str(entry.HERE))
    entry.ROOT = Path.cwd()
    lock = entry.browser_lock().stat()

    def observe(event, args):
        if event == "fcntl.flock" and args[1] == fcntl.LOCK_EX:
            file = os.fstat(args[0])
            if (file.st_dev, file.st_ino) == (lock.st_dev, lock.st_ino):
                paused(channel, b"w")

    sys.addaudithook(observe)
    if full_lock:
        import levels

        def browser_child(run, name, chosen):
            paused(channel, b"b")
            counts = dict.fromkeys(levels.COUNTED, 0) | {"collected": 1, "passed": 1}
            return levels.Ended(name, 0, counts)

        levels.FULL_LOCK = Path(full_lock)
        levels.full_levels = lambda here: [("browser", [])]
        entry.Run.child = browser_child
        sys.exit(entry.run_full([]))
    else:
        with entry.Run(stop=entry.Stop(), snapshots=[]).held("browser"):
            paused(channel, b"b")
"""


@contextmanager
def browser_level(
    repo: Path, *, full_lock: Path | None = None
) -> Generator[socket.socket]:
    """Run the browser lock context in a child and stop the child when the test ends."""
    parent, child = socket.socketpair()
    with parent, child:
        fd = child.fileno()
        command = [
            sys.executable,
            "-I",
            "-B",
            "-c",
            RUN_BROWSER,
            str(ENTRY),
            str(fd),
            str(full_lock) if full_lock else "",
        ]
        with subprocess.Popen(command, cwd=repo, pass_fds=(fd,)) as process:
            child.close()
            parent.settimeout(REACH)
            try:
                yield parent
            finally:
                parent.close()
                try:
                    process.wait(timeout=REACH)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    raise
        assert process.returncode == 0


def gate(slug: str, repo: Path, now: float) -> checks_gate.Gate:
    return checks_gate.Gate(
        slug=slug,
        repo=repo,
        teller=checks_tellers.Spoken(name=slug),
        gauges=checks_gate.Gauges(
            load=lambda: 12.0, clock=lambda: now, sleep=lambda _: None
        ),
    )


def checkout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[Path, Path, Path]:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setenv("LEM_LANDING", f"{LANDING_B} r1")
    home = folders.home_for_writing(os.environ)
    repo = tmp_path / "shop"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / ".lem").mkdir()
    state = places.state_of(repo)
    tasks.create(state, record(LANDING_B, status="landing"))
    serial = places.locks_folder(state) / checks_serial.LOCK
    (home / "places").mkdir()
    return home, repo, serial


def test_browser_level_lends_its_landing_place_and_returns_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home, repo, serial = checkout(tmp_path, monkeypatch)
    (home / "machine.toml").write_text("[load]\nstart = 40\nslots = 2\n")
    spots = home / "places"
    landing_c = gate("receipt", repo, 1000.0)
    # D looks after the minute between landing starts.
    landing_d = gate("refund", repo, 1061.0)

    with ExitStack() as cleanup:
        cleanup.callback(landing_c.freed)
        cleanup.callback(landing_c.left)
        cleanup.callback(landing_d.freed)
        cleanup.callback(landing_d.left)
        place_a = cleanup.enter_context(locks.held(spots / "1.lock"))
        place_b = cleanup.enter_context(locks.held(spots / "2.lock"))
        place_b.write(str(os.getpid()))
        place_b.flush()
        browser_a = cleanup.enter_context(locks.held(serial))
        before = landing_c.looked(home)
        assert (before.reason, before.held) == ("place", 2)

        with browser_level(repo) as browser_b:
            assert browser_b.recv(1) == b"w"
            admitted = landing_c.looked(home)
            assert admitted.go, admitted
            assert landing_c.place is not None
            landing_c.left()

            browser_a.close()
            browser_b.sendall(b"+")
            assert browser_b.recv(1) == b"w"
            with locks.tried(serial) as held:
                assert held is not None

            place_a.close()
            ahead = landing_d.looked(home)
            assert (ahead.reason, ahead.held) == ("place", 2)
            browser_b.sendall(b"+")
            assert browser_b.recv(1) == b"b"
            with locks.tried(serial) as held:
                assert held is None
            after = landing_d.looked(home)
            assert (after.reason, after.held) == ("place", 2)


def test_a_full_run_keeps_its_place_while_it_waits_for_the_browser(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home, repo, serial = checkout(tmp_path, monkeypatch)
    (home / "machine.toml").write_text("[load]\nstart = 0\nslots = 1\n")
    queued = gate("receipt", repo, 1000.0)
    full_lock = repo / "full-run.lock"

    with ExitStack() as cleanup:
        cleanup.callback(queued.freed)
        cleanup.callback(queued.left)
        place = cleanup.enter_context(locks.held(home / "places" / "1.lock"))
        place.write(str(os.getpid()))
        place.flush()
        browser = cleanup.enter_context(locks.held(serial))

        with browser_level(repo, full_lock=full_lock) as run:
            assert run.recv(1) == b"w"
            with locks.tried(full_lock) as held:
                assert held is None
            blocked = queued.looked(home)
            assert (blocked.reason, blocked.held) == ("place", 1), blocked

            browser.close()
            run.sendall(b"+")
            assert run.recv(1) == b"b"
            with locks.tried(serial) as held:
                assert held is None
            run.sendall(b"+")
            assert run.recv(1) == b""

        with locks.tried(full_lock) as held:
            assert held is not None
        place.close()
        assert queued.looked(home).go
