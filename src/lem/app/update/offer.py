"""What the update of Lem offers this Mac now, with no ask of GitHub: the newer release and its
notes from the last answer of the look (`look.py`), and the plan of its steps with its digest from
the facts read now (`installs.py`, `model/update/plan.py`). The board's overlay renders it, and its
confirm names the release and the digest it rendered (`lem update --to NUMBER --plan DIGEST`),
which `lem update` checks against its own at its start; `lem update` plans the same way after its
own ask (`planned`).

A list of installs that does not read is the offer's `unread`, its refusal's code, why and fix:
the notice still shows from the app and the lists that read, and the overlay shows that refusal's
words and the steps by hand in place of the confirm. When no install that read is behind and a
list did not read, the board offers `Unknown`, each refusal, and never says that Lem is current.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.update import installs
from lem.app.update import look as release_look
from lem.kernel import paths
from lem.kernel.envelope import Refused
from lem.model.update.news import News, Release, news
from lem.model.update.plan import Plan, digest, plan_of

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.model.update.facts import Mac


class Offer(msgspec.Struct, frozen=True, kw_only=True):
    """The newer release and what it brings, the plan of the update to it, the plan's digest,
    and the refusal of a list of installs that did not read, if one did not."""

    news: News
    plan: Plan
    digest: str
    unread: Refused | None = None


class Unknown(msgspec.Struct, frozen=True, kw_only=True):
    """No install that read is behind the newest release, and these lists did not read: the
    refusal of each."""

    unread: tuple[Refused, ...]


def planned(releases: tuple[Release, ...], found: installs.Gathered) -> Offer | None:
    """The offer of the newest of `releases` to the Mac of `found`; None when every install
    the update takes has it, or there is no release."""
    mac: Mac = found.mac
    told = news(releases, installs.installs_of(mac))
    if told is None:
        return None
    plan = plan_of(mac, told.newest.number)
    unread = found.unread[0] if found.unread else None
    return Offer(news=told, plan=plan, digest=digest(plan), unread=unread)


def offered(
    home: Path, environ: Mapping[str, str], package: Path = paths.PACKAGE
) -> Offer | Unknown | None:
    """The offer of the last answer of the look in Lem's home folder `home` to the Mac of
    `environ`, read now; `Unknown` when no install that read is behind and a list did not
    read; None with no answer, where Lem asks nothing, or when every install has the newest
    release."""
    if release_look.quiet(home, environ, package):
        return None
    looked = release_look.read(home)
    if looked is None:
        return None
    found = installs.gathered(environ, package)
    told = planned(looked.releases, found)
    if told is None and found.unread:
        return Unknown(unread=found.unread)
    return told
