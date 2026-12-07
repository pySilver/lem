"""Where a change of a criterion puts the owner's Yes or No in the cases of the criteria, when his
help on a breaker led to it: the Inbox of a fake Plannotator, which a change no help led to never
reaches. It stands apart from `world.py`, which the cases of other criteria import, so that they
do not need the change's ask to start."""

from fakes.plannotator import FakePlannotator
from lem.app.asks.change_put import Asking

ASKING = (Asking(), FakePlannotator())
