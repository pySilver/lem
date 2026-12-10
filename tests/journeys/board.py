"""The board's app over a journey's workspace, for a journey that reads the board."""

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from journeys.test_skeleton import World


class Board:
    """The board's app over the journey's workspace, which the case reads."""

    def __init__(self, world: World) -> None:
        """Put the workspace on the list of Lem's home folder, and make the server's app."""
        from starlette.testclient import TestClient

        from fakes.records import MOMENT
        from lem.board import app, boards, install, machine, workspaces
        from lem.board.facts import Facts
        from lem.board.serving import Serving
        from lem.kernel import paths

        home = paths.home(os.environ)
        workspaces.noted(home, world.checkout)
        facts = Facts(
            pid=os.getpid(),
            port=4998,
            url="http://127.0.0.1:4998/",
            host=machine.machine_name(),
            install=install.install_of(),
            home=str(home),
            started=MOMENT,
        )
        serving = Serving(
            home=home, environ=os.environ, listen="127.0.0.1", stop=lambda: None
        )
        self.client = TestClient(
            app.made(facts, serving),
            base_url="http://127.0.0.1:4998",
            client=("127.0.0.1", 50000),
        )
        address = boards.board_of(home, facts.host, world.checkout)
        self.base = "/" + address.rstrip("/")
