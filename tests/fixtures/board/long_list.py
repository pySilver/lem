"""A demo list longer than the screen, beside the afternoon: eight tasks that build, all in the
column Building, and fifteen items of the backlog, in a workspace of their own.

The board's views are measured on it at 1440×900 (`tests/browser/test_room.py`): how many cards
the column shows whole, and how many items the Backlog view shows whole. Every card has an ask,
a state line, its time and a chip, and every item has its tags and its place, so that each part
the count names is there on every row. The words are the shop's, as in the afternoon: no real
task, branch or person.
"""

import json
from datetime import timedelta
from typing import TYPE_CHECKING, NamedTuple

from fixtures.board import beside
from fixtures.board.make import RULES, journal, marks, moved, ran, record
from fixtures.board.moments import TODAY, WORKSPACE, ago
from lem.app.sessions import log
from lem.ports.terminal import Pane
from lem.records.task import Shape, Task
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.acts import Open
    from lem.records.record import Record
    from lem.records.task import TaskType


class Build(NamedTuple):
    """A task that builds: its name, what was asked, its type and why, and the minutes since it
    opened."""

    slug: str
    ask: str
    kind: TaskType
    why: str
    minutes: float


BUILDS = (
    Build(
        "invoice-in-the-customer-s-language",
        "Print each invoice in the language of the customer",
        "feat",
        "the invoice gets a new rule",
        48,
    ),
    Build(
        "parcel-weight-on-the-label",
        "Show the weight of the parcel on its label",
        "feat",
        "the label gets a new line",
        62,
    ),
    Build(
        "coupon-ends-at-midnight",
        "A coupon ends at midnight in the shop's zone, not in UTC",
        "fix",
        "the ask says a coupon ends at the wrong hour",
        75,
    ),
    Build(
        "stock-alert-by-mail",
        "Send the warehouse a mail when a product has fewer than five left",
        "feat",
        "the warehouse gets a new mail",
        91,
    ),
    Build(
        "return-label-in-the-order-mail",
        "Put the return label in the mail of each order",
        "feat",
        "the mail of an order gets a new part",
        104,
    ),
    Build(
        "tax-line-for-each-rate",
        "Give the receipt one tax line for each rate",
        "feat",
        "the receipt gets new lines",
        118,
    ),
    Build(
        "search-finds-a-product-by-its-code",
        "The search finds a product by its code, as the old shop did",
        "fix",
        "the ask says the search lost a way it had",
        133,
    ),
    Build(
        "gift-wrap-as-an-option",
        "Offer gift wrap as an option at the checkout",
        "feat",
        "the checkout gets a new option",
        147,
    ),
)


class Item(NamedTuple):
    """An item of the backlog: its file's name, its title, its place and how many days old."""

    slug: str
    title: str
    where: str
    days: int


ITEMS = (
    Item(
        "invoice-total-rounds-twice",
        "The invoice total rounds twice",
        "invoice/total.py:total",
        0,
    ),
    Item(
        "export-reads-every-order-alone",
        "The export reads every order alone",
        "export/orders_csv.py",
        1,
    ),
    Item(
        "label-printer-waits-a-minute",
        "The label printer waits a minute",
        "warehouse/printer.py",
        1,
    ),
    Item(
        "coupon-codes-are-case-sensitive",
        "Coupon codes are case sensitive",
        "checkout/coupons.py:find",
        2,
    ),
    Item(
        "receipt-mail-has-no-plain-text",
        "The receipt mail has no plain text",
        "mail/receipt.py",
        2,
    ),
    Item(
        "stock-count-is-read-twice",
        "The stock count is read twice",
        "stock/count.py:count",
        3,
    ),
    Item("cart-forgets-the-zone", "The cart forgets the zone", "checkout/cart.py", 3),
    Item(
        "search-index-builds-at-noon",
        "The search index builds at noon",
        "search/index.py",
        4,
    ),
    Item(
        "order-page-loads-each-image",
        "The order page loads each image",
        "shop/order_page.py",
        5,
    ),
    Item(
        "refund-mail-says-the-old-total",
        "The refund mail says the old total",
        "mail/refund.py",
        6,
    ),
    Item(
        "tax-rate-has-no-end-date", "A tax rate has no end date", "tax/rates.py:Rate", 7
    ),
    Item(
        "parcel-size-is-a-free-text",
        "The parcel size is a free text",
        "warehouse/parcel.py",
        8,
    ),
    Item(
        "checkout-has-two-back-links",
        "The checkout has two back links",
        "checkout/page.py",
        9,
    ),
    Item(
        "product-code-allows-spaces",
        "A product code allows spaces",
        "catalog/product.py:code",
        11,
    ),
    Item(
        "invoice-number-skips-at-new-year",
        "The invoice number skips at new year",
        "invoice/number.py",
        12,
    ),
)
CARDS = len(BUILDS)


def opened(build: Build) -> Open:
    """The session Lem opened for the task `build` when it opened, which runs: the test gives
    the board's terminal its pane (`panes`)."""
    return beside.opened(build.slug, build.minutes, "build", "new")


def panes(checkout: Path) -> dict[str, Pane]:
    """The terminal's pane of each task's session, so that no card says its session is gone."""
    found = (opened(build) for build in BUILDS)
    return {
        each.session: Pane(
            id=each.session, name=each.name, cwd=str(checkout), workspace=each.workspace
        )
        for each in found
    }


def building(build: Build) -> Record:
    """The task `build` with its lead at work: one span, one move, a branch and its type."""
    since = build.minutes - 1
    spans = (ran("lead", since),)
    task = Task(
        slug=build.slug,
        ask=build.ask,
        opened=ago(build.minutes),
        status="building",
        since=ago(since),
        branch=f"{build.kind}/{build.slug}",
        shape=Shape(type=build.kind, why=build.why, track="full", then="interview"),
        lead="builder",
        spans=spans,
    )
    return record(
        task, None, journal(moved(since, "building", "lead: builder"), *marks(spans))
    )


def place_file(item: Item) -> tuple[str, str]:
    """The file the item's place names, which holds its symbol, so that the place resolves."""
    path, _, symbol = item.where.partition(":")
    name = symbol or "main"
    return path, f"def {name}():\n    return None\n"


def item_file(item: Item) -> str:
    """The item's file, in the form of the backlog's recipe."""
    day = (TODAY - timedelta(days=item.days)).isoformat()
    return (
        f"---\nworth: later\nwhere: {item.where}\nadded: {day}\n---\n\n# {item.title}\n\n"
        f"Seen in a review of the shop: {item.title[0].lower()}{item.title[1:]}.\n"
    )


def lay(folder: Path) -> Path:
    """The long list in a main checkout under `folder`, as `beside.lay` writes the afternoon:
    its `.git` and `.lem`, each task's record through the store, the backlog's items and the
    mark of demo data, each task's session and the file of each item's place. Gives the
    checkout."""
    checkout = folder / WORKSPACE
    (checkout / ".git").mkdir(parents=True)
    beside.write(
        checkout / ".lem/settings.toml",
        f'[branch]\nbase = "{RULES.base}"\nland = "{RULES.land}"\n\n'
        f"[checks]\ncommands = {json.dumps(RULES.commands)}\n",
    )
    state = places.state_of(checkout)
    beside.write(state / "demo", "The tasks in this folder are examples.\n")
    for build in BUILDS:
        tasks.create(state, building(build))
        log.append(places.task_folder(state, build.slug), opened(build))
    for item in ITEMS:
        beside.write(checkout / f"docs/backlog/{item.slug}.md", item_file(item))
        path, body = place_file(item)
        beside.write(checkout / path, body)
    return checkout
