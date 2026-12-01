"""How long a card of a running board takes to open: a tool run by hand, which asserts nothing.

    .venv/bin/python -I tools/board_timing.py http://127.0.0.1:4536/HOST/WORKSPACE/ \
        [--frames 30] [--opens 32] [--phone] [--rapid] [--json OUT]

`--frames N` asks the server for N task frames (`Turbo-Frame: task`, as a click does), one after
another, 0.3 s apart, over the tasks of the page's cards, and times each answer to its last byte.
`--opens N` clicks N cards in headless Chromium (the venv's Playwright, a throwaway profile) and
times each from the click event to the frame after the panel is in the page (a
`requestAnimationFrame`, then `setTimeout(0)` in it: the usual proxy for "painted", not a paint
event), with the server's part of it (`responseStart - requestStart`). Each panel is closed and
the page left 1.5 s before the next click; `--rapid` clicks the next card as soon as the panel
painted. `--phone` is a 390 x 844 phone that taps. Each kind prints its count, median, 90th
percentile and maximum in ms, and the 1-minute load of the machine at its start and end.

It changes nothing on the board it measures: it sends no request that writes. The browser lets
only GET pass, and stops every request under `/api/server/` and `/api/push/` whatever its method
(the page's update notice posts to take the owner's notice, and the push controller's key is made
at its first read); it prints each request it stopped.
"""

import argparse
import json
import re
import statistics
import subprocess
import tempfile
import time
from functools import partial
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from playwright.sync_api import (
    BrowserContext,
    Page,
    Playwright,
    Request,
    Route,
    sync_playwright,
)

TASK = re.compile(r'class="tc s-[^"]*"[^>]*data-task="([a-z0-9-]+)"')
PHONE = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1"
)
# A throwaway profile's Chromium asks no keychain of the Mac.
ARGS = ["--use-mock-keychain"]
POOL = 8
# What the board's page asks that writes or makes something: the update notice it takes, and the
# push key made at its first read.
WRITES = ("/api/server/", "/api/push/")
CLOSE = "turbo-frame#task a.p-close:visible, turbo-frame#task a.p-back:visible"
# Keeps the click's time, and marks the panel's insert and the frame after it.
ARM = """
(slug) => {
  const t = window.__t = {click: null, painted: null};
  const clicked = ev => { t.click ??= ev.timeStamp };
  document.addEventListener('click', clicked, {capture: true, once: true});
  const panel = () => document.querySelector('turbo-frame#task section#panel');
  const seen = () => panel()?.dataset.task === slug;
  const mo = new MutationObserver(() => {
    if (!seen()) return;
    mo.disconnect();
    requestAnimationFrame(() => setTimeout(() => { t.painted = performance.now() }, 0));
  });
  mo.observe(document.documentElement, {subtree: true, childList: true, attributes: true});
  performance.clearResourceTimings();
}
"""
# The server's part of the frame's fetch.
SERVER = """
(slug) => {
  const fetched = e => ['fetch', 'xmlhttprequest'].includes(e.initiatorType);
  const all = performance.getEntriesByType('resource')
    .filter(e => e.name.includes('/tasks/' + slug) && fetched(e));
  const last = all.at(-1);
  return last ? last.responseStart - last.requestStart : null;
}
"""


def load() -> float:
    """The machine's 1-minute load average."""
    said = subprocess.run(
        ["sysctl", "-n", "vm.loadavg"], capture_output=True, text=True, check=True
    )
    return float(said.stdout.split()[1])


def summary(name: str, values: list[float]) -> dict[str, float | int | str]:
    """The count, median, 90th percentile and maximum of `values`, in ms."""
    ordered = sorted(values)
    deciles = (
        statistics.quantiles(ordered, n=10, method="inclusive")
        if len(ordered) > 1
        else ordered
    )
    return {
        "what": name,
        "n": len(ordered),
        "median": round(statistics.median(ordered), 1),
        "p90": round(deciles[-1], 1),
        "max": round(ordered[-1], 1),
    }


def tasks_of(url: str) -> list[str]:
    """The tasks of the page's cards, Done ones too, at most `POOL`."""
    page = httpx.get(url, follow_redirects=True, timeout=30).text
    return list(dict.fromkeys(TASK.findall(page)))[:POOL]


def frames(url: str, count: int) -> list[float]:
    """The time of each of `count` task frames, to the answer's last byte."""
    slugs = tasks_of(url)
    took = []
    with httpx.Client(timeout=30, headers={"Turbo-Frame": "task"}) as client:
        for index in range(count):
            started = time.perf_counter()
            client.get(f"{url}tasks/{slugs[index % len(slugs)]}").raise_for_status()
            took.append((time.perf_counter() - started) * 1000)
            time.sleep(0.3)
    return took


def opened(page: Page, slug: str, *, phone: bool) -> tuple[float, float | None]:
    """One click on the card of `slug`: the time to the panel painted, and the server's part."""
    link = page.locator(f'.tc[data-task="{slug}"] a.tc-link').first
    link.scroll_into_view_if_needed()
    page.evaluate(ARM, slug)
    if phone:
        link.tap()
    else:
        link.click()
    page.wait_for_function("() => window.__t.painted !== null", timeout=30000)
    marks = page.evaluate("() => window.__t")
    return marks["painted"] - marks["click"], page.evaluate(SERVER, slug)


def closed(page: Page, *, phone: bool) -> None:
    """Close the panel, and leave the page 1.5 s."""
    close = page.locator(CLOSE).first
    if phone:
        close.tap()
    else:
        close.click()
    page.wait_for_function(
        "() => !document.querySelector('turbo-frame#task section#panel')"
    )
    page.wait_for_timeout(1500)


def guarded(route: Route, request: Request, *, stopped: list[str]) -> None:
    """Let a request that reads pass, and stop one that writes or that reaches the server's
    update notice or its push key."""
    path = urlsplit(request.url).path
    if request.method != "GET" or path.startswith(WRITES):
        stopped.append(f"{request.method} {path}")
        route.abort()
        return
    route.continue_()


def launched(pw: Playwright, profile: str, *, phone: bool) -> BrowserContext:
    """Headless Chromium in the throwaway profile `profile`: a 390 x 844 phone that taps, or
    a 1600 x 1000 computer."""
    if phone:
        return pw.chromium.launch_persistent_context(
            profile,
            headless=True,
            args=ARGS,
            viewport={"width": 390, "height": 844},
            user_agent=PHONE,
            is_mobile=True,
            has_touch=True,
            device_scale_factor=3,
        )
    return pw.chromium.launch_persistent_context(
        profile, headless=True, args=ARGS, viewport={"width": 1600, "height": 1000}
    )


def opens(url: str, count: int, *, phone: bool, rapid: bool) -> dict[str, list[float]]:
    """The times of `count` clicks on the cards, in turn."""
    slugs = tasks_of(url)
    found: dict[str, list[float]] = {
        "click to painted": [],
        "the server's answer in the click": [],
    }
    stopped: list[str] = []
    with (
        tempfile.TemporaryDirectory(prefix="lem-board-timing-") as profile,
        sync_playwright() as pw,
    ):
        context = launched(pw, profile, phone=phone)
        context.route("**/*", partial(guarded, stopped=stopped))
        page = context.pages[0]
        page.goto(url, wait_until="load")
        page.wait_for_timeout(2500)
        for index in range(count):
            if not rapid:
                page.wait_for_timeout(300)
            painted, server = opened(page, slugs[index % len(slugs)], phone=phone)
            found["click to painted"].append(painted)
            if server is not None:
                found["the server's answer in the click"].append(server)
            if not rapid:
                closed(page, phone=phone)
        context.close()
    for each in stopped:
        print(json.dumps({"what": "request stopped", "request": each}))
    return found


def main() -> None:
    """Measure what the arguments ask, and print each summary as one JSON line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "url", help="the workspace's board, http://HOST:PORT/HOST/WORKSPACE/"
    )
    parser.add_argument("--frames", type=int, default=0)
    parser.add_argument("--opens", type=int, default=0)
    parser.add_argument("--phone", action="store_true")
    parser.add_argument("--rapid", action="store_true")
    parser.add_argument("--json", type=Path)
    asked = parser.parse_args()
    url = asked.url.rstrip("/") + "/"
    rows: list[dict[str, float | int | str]] = [
        {"what": "load at start", "load": load()}
    ]
    if asked.frames:
        rows.append(summary("frame answer", frames(url, asked.frames)))
    if asked.opens:
        times = opens(url, asked.opens, phone=asked.phone, rapid=asked.rapid)
        rows.extend(summary(name, values) for name, values in times.items())
    rows.append({"what": "load at end", "load": load()})
    for row in rows:
        print(json.dumps(row))
    if asked.json:
        asked.json.write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
