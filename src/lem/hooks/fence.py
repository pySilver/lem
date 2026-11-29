"""The test entry's fence in a hook, on the standard library only: `kernel.fence` holds the rule
and the line of a trip, and a hook, which imports nothing of the app, keeps both here.

While `LEM_TEST_ROOT` names the run's temporary root, a hook writes nothing into a state folder or
a home outside it: `where.task_folder` and `marker.ours` ask here. A hook exits 0 whatever
happens, so a trip cannot fail the case that ran the hook by its exit: it appends the line of
`kernel.fence.Trip` to `ROOT/reached` under the file's lock, with the case that
`PYTEST_CURRENT_TEST` names, and the tests' `Setup` plugin fails that case on it. Outside the tests
the variable is not set, and the look costs one read of the environment.
"""

import os

# The names of `kernel.fence`: the variable of the run's root, its file of trips, and pytest's
# name of the running case.
TEST_ROOT = "LEM_TEST_ROOT"
REACHED = "reached"
CASE = "PYTEST_CURRENT_TEST"
# The file of trips takes lines from every process of the run.
APPEND = os.O_WRONLY | os.O_APPEND | os.O_CREAT
MODE = 0o644


def inside(path: str) -> bool:
    """Whether a hook may touch `path`: True outside the tests, and for a path whose real place
    is in the run's root; else False, with the trip kept in the root."""
    root = os.environ.get(TEST_ROOT, "")
    if not root:
        return True
    real = os.path.realpath(path)
    top = os.path.realpath(root)
    if real == top or real.startswith(f"{top.rstrip('/')}/"):
        return True
    kept(root, real)
    return False


def kept(root: str, real: str) -> None:
    """Append the trip of `real` to the root's file, under its lock; OSError when the file
    does not take it."""
    import fcntl
    import io
    import json

    trip = {"path": real, "root": root, "case": os.environ.get(CASE, "")}
    line = f"{json.dumps(trip, ensure_ascii=False)}\n".encode()
    descriptor = os.open(f"{root}/{REACHED}", APPEND, MODE)
    with io.FileIO(descriptor, "a") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        stream.write(line)
