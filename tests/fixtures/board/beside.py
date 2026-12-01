"""What the afternoon holds beside its task records: Lem's acts on each task's agterm sessions,
the tasks' own files (`task.md`, a breaker's document, the merge review, the checks' output, the
pictures), the backlog's items, and the board server's record of the owner's Inbox.

No record of the rebuild holds these (`notes/board-inputs.md` names each one's owner); a view
reads them through a port or a file, as `main`'s board does. `lay` writes the whole afternoon
into a workspace of its own, its records through the store.
"""

import json
import zlib
from pathlib import Path

import msgspec

from fixtures.board import prose
from fixtures.board.ended import EXPORT, FOOTER, INVOICE
from fixtures.board.held import CHECK, FEE, GIFT, STOCK, STOCK_CRITERIA
from fixtures.board.make import RULES, output_of
from fixtures.board.moments import TODAY, ago
from fixtures.board.receipt import RECEIPT
from fixtures.board.working import CARD, CARD_PROMPT, CART, COUPON, ROUNDING
from lem.app.asking import form, keys, saved
from lem.app.sessions import log
from lem.app.sessions.acts import Act, Close, CloseWhy, Open
from lem.store import places, tasks

RECORDS = (
    CART,
    CHECK,
    COUPON,
    EXPORT,
    FEE,
    FOOTER,
    GIFT,
    INVOICE,
    RECEIPT,
    ROUNDING,
    STOCK,
)
# The tailnet address of the owner's Inbox in the board server's record of it.
INBOX_TAILNET = "https://studio.tail4e2a.ts.net:8443/"
OUTCOME = f"""**A refund shows on the receipt as a line of its own, and the total under it is what the customer paid.**

Today:
1. Order 1042 is 100.00 EUR.
2. A refund of 30.00 EUR comes in.
3. The receipt shows 70.00 EUR, and no line says why.

After:
1. Order 1042 is 100.00 EUR.
2. A refund of 30.00 EUR comes in.
3. The receipt shows `Refund -30.00` under the items, and `Total 70.00` under it.

```mermaid
{prose.DEMO_CHART}
```

| Receipt | Today | After |
| --- | --- | --- |
| The refund | not shown | a line of its own, in green |
| The total | 70.00 | 70.00, under the refund |"""
RECEIPT_TASK = f"""# refund-line-on-receipt

## The ask, verbatim

Show a refund as a line of its own on the receipt

## Type

feat, because the receipt gets a new line

## Outcome

{OUTCOME}
"""
INVOICE_TASK = """# order-date-on-invoice

## The ask, verbatim

Print the order date on the invoice

## Type

feat, because the invoice gets a new line

## Outcome

Each invoice says when its order was placed, under the order's number, in the shop's language.
A customer who asks about an old order finds the date on the paper they already have.
"""
INVESTIGATION = """# Investigation

The export reads every order of the month one query at a time.
A month of 4,000 orders makes 4,000 queries.
Each query waits about 15 ms for the database.
"""
REPORT = """# Report

The refund line is in, under the items, and the total under it.

![The receipt of order 1042 after a refund of 30.00 EUR](media/receipt-after.png)
*The refund reads `-30.00` in green; the total under it is 70.00.*
"""
FILES = (
    (
        "gift-note-in-export",
        "breaker-1.md",
        prose.GIFT_BREAKER.replace("{slug}", "gift-note-in-export"),
    ),
    ("gift-note-in-export", "handoff.md", prose.GIFT_HANDOFF),
    (
        "fee-notice-to-merchants",
        "breaker-1.md",
        prose.FEE_BREAKER.replace("{slug}", "fee-notice-to-merchants"),
    ),
    ("fee-notice-to-merchants", "handoff.md", prose.FEE_HANDOFF),
    ("footer-terms-typo", output_of(1), "212 passed in 2.9s\n"),
    ("footer-terms-typo", output_of(2), "All checks passed!\n"),
    ("order-date-on-invoice", output_of(1), "214 passed in 3.0s\n"),
    ("order-date-on-invoice", output_of(2), "All checks passed!\n"),
    ("footer-terms-typo", "merge-review.md", prose.TYPO_REVIEW),
    ("refund-line-on-receipt", "merge-review.md", prose.MERGE_REVIEW),
    ("refund-line-on-receipt", "task.md", RECEIPT_TASK),
    ("refund-line-on-receipt", "report.md", REPORT),
    (
        "refund-line-on-receipt",
        output_of(1),
        "\x1b[32m....................\x1b[0m\n214 passed in 3.1s\n",
    ),
    ("refund-line-on-receipt", output_of(2), "All checks passed!\n"),
    ("order-date-on-invoice", "task.md", INVOICE_TASK),
    ("why-export-is-slow", "investigation.md", INVESTIGATION),
    ("stock-on-product-page", "criteria.md", STOCK_CRITERIA),
    ("refund-line-on-receipt", "pr.md", prose.RECEIPT_PR),
    ("refund-line-on-receipt", "decisions.md", prose.RECEIPT_DECISIONS),
    ("refund-line-on-receipt", "built.md", prose.RECEIPT_BUILT),
    ("refund-line-on-receipt", "page.html", prose.RECEIPT_PAGE),
)
# The pictures from `receipt()` in `main:tests/board-showcase.py`.
PICTURES = (
    ("refund-line-on-receipt", "media/receipt-before.png"),
    ("refund-line-on-receipt", "media/receipt-after.png"),
)
BACKLOG = (
    (
        "docs/backlog/invoice-footer-wraps.md",
        prose.FOOTER_ITEM.format(today=TODAY.isoformat()),
    ),
    (
        "docs/backlog/export-in-one-query.md",
        (
            f"---\nworth: later\nadded: {TODAY.isoformat()}\n---\n\n# Read the monthly export "
            "in one query\n\nThe investigation of the slow export found one query for each "
            "order. One query for the month would take the minute away.\n"
        ),
    ),
)


def session(slug: str, minutes: float) -> str:
    """The agterm id of the session task `slug` opened `minutes` before now: the form of
    today's showcase, made from the task's name and the minute."""
    crc = zlib.crc32(slug.encode())
    return f"{crc:08X}-0000-4000-8000-{int(minutes * 10):012X}"


def opened(slug: str, minutes: float, phase: str, why: str) -> Open:
    """A session Lem opened for task `slug`, `minutes` before now."""
    return Open(
        at=ago(minutes),
        session=session(slug, minutes),
        name=slug,
        phase=phase,
        why=why,
        workspace="demo",
    )


def closed(slug: str, opened_at: float, minutes: float, why: CloseWhy) -> Close:
    """The session task `slug` opened `opened_at` minutes before now, which Lem closed
    `minutes` before now."""
    return Close(at=ago(minutes), session=session(slug, opened_at), why=why)


INVOICE_SLUG = "order-date-on-invoice"
RECEIPT_SLUG = "refund-line-on-receipt"
# Lem's acts on each task's sessions, as today's afternoon logs them: the task that never had
# a session (`cart-total-after-coupon`) and the reviewer's item the owner parked have none.
ACTS: tuple[tuple[str, tuple[Act, ...]], ...] = (
    (
        "footer-terms-typo",
        (
            opened("footer-terms-typo", 52.5, "fast", "new"),
            closed("footer-terms-typo", 52.5, 31, "ended"),
        ),
    ),
    ("coupon-has-a-slug", (opened("coupon-has-a-slug", 30.5, "fast", "new"),)),
    (
        "gift-note-in-export",
        (
            opened("gift-note-in-export", 150.5, "shape", "new"),
            opened("gift-note-in-export", 127.5, "build", "handoff"),
        ),
    ),
    (
        "fee-notice-to-merchants",
        (
            opened("fee-notice-to-merchants", 260.5, "build", "new"),
            closed("fee-notice-to-merchants", 260.5, 189.5, "owner"),
        ),
    ),
    ("stock-on-product-page", (opened("stock-on-product-page", 31.5, "shape", "new"),)),
    (
        "refund-rounding",
        (
            opened("refund-rounding", 95.5, "shape", "new"),
            opened("refund-rounding", 69.5, "build", "handoff"),
        ),
    ),
    (
        INVOICE_SLUG,
        (
            opened(INVOICE_SLUG, 330.5, "shape", "new"),
            opened(INVOICE_SLUG, 308.5, "build", "handoff"),
            opened(INVOICE_SLUG, 245.5, "land", "handoff"),
            closed(INVOICE_SLUG, 245.5, 158, "ended"),
        ),
    ),
    (
        "why-export-is-slow",
        (
            opened("why-export-is-slow", 205.5, "build", "new"),
            closed("why-export-is-slow", 205.5, 184.5, "ended"),
        ),
    ),
    (
        RECEIPT_SLUG,
        (
            opened(RECEIPT_SLUG, 609.5, "shape", "night"),
            opened(RECEIPT_SLUG, 479.5, "land", "handoff"),
        ),
    ),
)
# The board server's record of what it sent to the owner's Inbox: the breaker of the gift note.
# A page shows it whether he is away or not.
INBOX_MESSAGE = "msg_01DEMOGIFTNOTEBREAKER1"
INBOX_KEY = "breaker:gift-note-in-export:1:20261125T154000Z"
INBOX = {
    "door": {
        "running": True,
        "url": "http://plannotator.localhost:50026/",
        "tailnet_url": INBOX_TAILNET,
    },
    "entries": [
        {
            "wait": {
                "key": INBOX_KEY,
                "task": "gift-note-in-export",
                "kind": "breaker",
                "since": "2026-11-25T15:40:00Z",
                "asks": True,
                "session": "6f1c2a9e-demo",
            },
            "key": INBOX_KEY,
            "sent": {
                "message_id": INBOX_MESSAGE,
                "thread_id": INBOX_MESSAGE,
                "url": f"http://plannotator.localhost:50026/#thread={INBOX_MESSAGE}",
            },
        }
    ],
}
# The reviewer's items of the state folder's backlog, by name, from the night's and the
# retro's proposals: one undecided, one the parked task holds, one refuted.
REVIEWED = (
    (
        "read-the-receipt-s-total-by-its-label.md",
        """---
worth: later
where: AGENTS.md
added: 2026-11-25
proposals: retro of 2026-11-25 #1
---
# Read the receipt's total by its label

The reviewer passed 1 proposal about lessons on 2026-11-25: retro of 2026-11-25 #1.

## Read the receipt's total by its label, never by its row

From the retro of 2026-11-25, proposal 1. Its source: the task refund-line-on-receipt's records. Where: `AGENTS.md`.

A refund line moved the total's row, and a test that read the row failed.
""",
    ),
    (
        "the-export-s-check-fails-by-chance.md",
        """---
worth: later
where: tests/test_export.py:test_monthly
added: 2026-11-25
proposals: night of 2026-11-25 #1
---
# The export's check fails by chance

The reviewer passed 1 proposal about tests on 2026-11-25: night of 2026-11-25 #1.

## Make the check of the monthly export wait for its file

From the night of 2026-11-25, proposal 1. Its source: the checks of coupon-has-a-slug. Where: `tests/test_export.py:test_monthly`.

The check read the export before its file was whole, and failed once in the last ten runs.
""",
    ),
    (
        "run-make-lint-before-each-commit.md",
        """---
worth: no
where: AGENTS.md
added: 2026-11-25
proposals: retro of 2026-11-25 #2
---
# Run make lint before each commit

The reviewer refuted retro of 2026-11-25 #2 on 2026-11-25.

From the retro of 2026-11-25, proposal 2. Its source: the task coupon-has-a-slug's records. Where: `AGENTS.md`.

A builder forgot it once.

Decided against: a first-time lesson, with no question in it
""",
    ),
)


def write(path: Path, body: str | bytes) -> None:
    """Write a file whole, its folder made first."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(body, bytes):
        path.write_bytes(body)
    else:
        path.write_text(body, encoding="utf-8")


def rounding_card(state: Path) -> None:
    """The open card belongs to the current build session of the rounding task."""
    slug = ROUNDING.task.slug
    card = form.metadata(
        {
            "prompt": CARD_PROMPT,
            "options": [
                {"id": "line", "label": "Each line"},
                {"id": "total", "label": "Only the total"},
            ],
        },
        CARD,
        session(slug, 69.5),
    )
    folder = places.task_folder(state, slug)
    write(keys.copies(folder, CARD) / saved.FORM, msgspec.json.encode(card))


def lay(folder: Path) -> Path:
    """The afternoon in a main checkout under `folder`: its `.git` and `.lem`, each task's
    record through the store, Lem's acts on its sessions, its files and pictures, the
    backlog's items and the reviewer's, the Inbox's record and the mark of demo data. Gives
    the checkout."""
    checkout = folder / "shop"
    (checkout / ".git").mkdir(parents=True)
    (checkout / ".lem").mkdir()
    write(
        checkout / ".lem/settings.toml",
        f'[branch]\nbase = "{RULES.base}"\nland = "{RULES.land}"\n\n'
        f"[checks]\ncommands = {json.dumps(RULES.commands)}\n",
    )
    state = places.state_of(checkout)
    write(state / "demo", "The tasks in this folder are examples.\n")
    for each in RECORDS:
        tasks.create(state, each)
    for slug, acts in ACTS:
        for act in acts:
            log.append(places.task_folder(state, slug), act)
    rounding_card(state)
    for slug, name, body in FILES:
        write(places.task_folder(state, slug) / name, body)
    for slug, name in PICTURES:
        picture = Path(__file__).parent / name
        write(places.task_folder(state, slug) / name, picture.read_bytes())
    for name, body in BACKLOG:
        write(checkout / name, body)
    for name, body in REVIEWED:
        write(state / "backlog" / name, body)
    write(state / "inbox.json", json.dumps(INBOX, indent=2) + "\n")
    return checkout
