"""Write a small page at each old address of a guide, which leads to its page under /docs/.

Until 2026-11-27 the guides were at /lem/NAME/; since then they are at /lem/docs/NAME/, and the
landing page is at /lem/. The Pages workflow runs this after the docs are built, as
`.venv/bin/python -I landing/redirects.py _site`. It reads the guides from the nav of
zensical.toml and writes _site/NAME/index.html for each: a meta refresh to ../docs/NAME/ and a
canonical link to the guide's address, with no script. A guide that went into another one (MOVED)
gets such a page at both of its old addresses, /lem/NAME/ and /lem/docs/NAME/, which leads to its
part of the page that holds it. A guide whose parts went to more than one page (PARTS) gets one
line of script beside the refresh: an old address with the fragment of a part leads to the page
and the heading that took it, since a refresh cannot read the fragment. It prints the addresses
it wrote as JSON.
"""

import json
import sys
import tomllib
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}: Lem</title>{script}
<link rel="canonical" href="{canonical}">
<meta http-equiv="refresh" content="0; url={target}">
<meta name="robots" content="noindex">
</head>
<body>
<p>{title} is now at <a href="{target}">{canonical}</a>.</p>
</body>
</html>
"""


# A guide that went into another page: its old name, and the page and the heading that hold it.
MOVED = {
    "main": ("Run main", "update", "run-main"),
    "two-computers": ("Two computers", "board", "two-computers"),
    "linear": ("Connect Linear", "tickets", "linear"),
    "github-issues": ("Connect GitHub Issues", "tickets", "github-issues"),
    "away": ("While you are away", "when-lem-needs-you", "when-you-do-not-answer"),
}
# The parts of a moved guide that went elsewhere: the fragment of its old heading, and the page
# and the heading that hold it now ("" for the page's top).
PARTS = {
    "away": {
        "answer-from-the-inbox": ("phone", "answer-from-the-inbox"),
        "the-night-and-the-retro": ("night", ""),
    },
}
# The one line that leads an old address with a part's fragment to that part.
ROUTE = (
    "\n<script>var to={routes};var key=location.hash.slice(1);"
    "if(Object.prototype.hasOwnProperty.call(to,key)){{location.replace(to[key]);}}</script>"
)


def guides(config: dict) -> list[tuple[str, str]]:
    """Each guide of the nav but the docs' first page: its folder name and its title."""
    return [
        (source.removesuffix(".md"), title)
        for entry in config["project"]["nav"]
        for title, source in entry.items()
        if source != "index.md"
    ]


def built(site: Path, name: str) -> None:
    """Stop unless the docs' page `name` is in `site`."""
    if not (site / "docs" / name / "index.html").is_file():
        raise SystemExit(
            f"{site}/docs/{name}/index.html is not there: build the docs first "
            "(.venv/bin/zensical build --clean --strict)"
        )


def lead(
    folder: Path,
    title: str,
    canonical: str,
    target: str,
    routes: dict[str, str] | None = None,
) -> None:
    """Write the page in `folder` that leads to `target`, and with `routes` the fragment of
    each part to its own address."""
    folder.mkdir(exist_ok=True)
    script = ROUTE.format(routes=json.dumps(routes, sort_keys=True)) if routes else ""
    (folder / "index.html").write_text(
        PAGE.format(
            title=escape(title),
            canonical=escape(canonical),
            target=escape(target),
            script=script,
        ),
        encoding="utf-8",
    )


def routes_of(name: str, up: str) -> dict[str, str] | None:
    """The address of each part of the moved guide `name` by its old fragment, from a page
    `up` below the docs' root."""
    parts = PARTS.get(name)
    if parts is None:
        return None
    return {
        fragment: f"{up}{page}/" + (f"#{heading}" if heading else "")
        for fragment, (page, heading) in parts.items()
    }


def write(site: Path, config: dict) -> list[str]:
    """Write the page of each old address into `site`, and return the folders written."""
    docs_url = config["project"]["site_url"]
    written = []
    for name, title in guides(config):
        built(site, name)
        lead(site / name, title, f"{docs_url}{name}/", f"../docs/{name}/")
        written.append(f"{name}/")
    for name, (title, page, heading) in MOVED.items():
        built(site, page)
        if (site / "docs" / name).exists():
            raise SystemExit(
                f"{site}/docs/{name}/ is a page of the docs: drop it from MOVED"
            )
        canonical = f"{docs_url}{page}/#{heading}"
        target = f"{page}/#{heading}"
        lead(
            site / name,
            title,
            canonical,
            f"../docs/{target}",
            routes_of(name, "../docs/"),
        )
        lead(
            site / "docs" / name,
            title,
            canonical,
            f"../{target}",
            routes_of(name, "../"),
        )
        written += [f"{name}/", f"docs/{name}/"]
    return written


def main() -> None:
    args = sys.argv[1:]
    if len(args) != 1:
        raise SystemExit(
            "usage: redirects.py SITE_DIR (the folder the Pages workflow publishes)"
        )
    config = tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))
    print(json.dumps({"written": write(Path(args[0]), config)}))


if __name__ == "__main__":
    main()
