"""A case that trips the fence on purpose takes its own trips out of the run's file, so that the
`Setup` plugin does not fail it (`lem.kernel.fence`)."""

import os
from pathlib import Path

from lem.kernel import fence


def tripped(*paths: Path) -> None:
    """Take the running case's trips, and fail unless they name `paths`, resolved, in order."""
    nodeid = os.environ[fence.CASE].rpartition(" (")[0]
    trips = fence.taken(Path(os.environ[fence.TEST_ROOT]), nodeid)
    wanted = [str(path.resolve()) for path in paths]
    assert [trip.path for trip in trips] == wanted, trips
    assert {trip.root for trip in trips} <= {os.environ[fence.TEST_ROOT]}
