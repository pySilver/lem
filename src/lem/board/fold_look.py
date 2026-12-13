"""The look of the fold "Markdown for agents" in the copy of an explainer page the board serves
(`taskfiles.raw`; criteria 6 and 7 of
`docs/plans/2026-12-13-one-current-explainer-on-the-panel.md`).

The fold (`model/task/explainer_fold.py`) goes before the page's last `</body>`, after the
story's container, so it sits outside the page's margins with the browser's small text box. The
board's stylesheet cannot reach the page, whose frame is sandboxed and of another origin, so the
served copy carries a style and a small script of its own, right after the fold's end marker.
The style makes the text field as wide as the fold and many lines high. The script finds the
story, the tallest element before the fold beside it, and lines up the fold, and each element
between the story and the fold (the merge page's "Check your read"), with the story's column:
the content box of the story, or of the one element it wraps, narrowed to where its elements
are; the first of them comes up into the story's bottom padding, 16 pixels under its last line.
It lines them up again when the page's width changes. The page's own layout decides the
column, so a page of any width and container takes it.

Only the response changes: the stored file keeps its bytes, which the readers of the fold read
(`explainer_fold.markdown_of`, `lem task explainer --read`, "Check your read" and "what changed
since you saw it"). A page with no fold, or a fold with no text field, is served as stored.
"""

from lem.model.task import explainer_fold

START = explainer_fold.START.encode()
END = explainer_fold.END.encode()
OPEN = explainer_fold.OPEN.encode()
LOOK = b"""<style>
details.lem-markdown { box-sizing: border-box; margin-top: 32px; margin-bottom: 48px;
  padding-bottom: 16px; max-width: none; }
details.lem-markdown > summary { cursor: pointer; }
details.lem-markdown > textarea { display: block; box-sizing: border-box;
  width: calc(100% - 32px); max-width: none; height: min(70vh, 40rem); min-height: 12rem;
  margin: 8px 16px 0; padding: 12px 14px; resize: vertical; overflow: auto;
  white-space: pre-wrap; overflow-wrap: anywhere; tab-size: 4;
  font: 13px/1.55 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  color: inherit; background: transparent;
  border: 1px solid color-mix(in srgb, currentColor 25%, transparent); border-radius: 8px; }
</style>
<script>
(() => {
  const fold = [...document.querySelectorAll('details.lem-markdown')].pop();
  if (!fold || !fold.parentElement) return;
  const skipped = new Set(['SCRIPT', 'STYLE', 'TEMPLATE', 'LINK', 'META', 'NOSCRIPT']);
  const shown = (one) => {
    if (skipped.has(one.tagName)) return false;
    const look = getComputedStyle(one);
    return look.display !== 'none' && look.position !== 'fixed' &&
      look.position !== 'absolute' && one.getBoundingClientRect().width > 0;
  };
  const before = () => {
    const found = [];
    for (let one = fold.previousElementSibling; one; one = one.previousElementSibling) {
      if (shown(one)) found.push(one);
    }
    return found;
  };
  const inner = (one) => {
    const box = one.getBoundingClientRect();
    const look = getComputedStyle(one);
    return [
      box.left + parseFloat(look.borderLeftWidth) + parseFloat(look.paddingLeft),
      box.right - parseFloat(look.borderRightWidth) - parseFloat(look.paddingRight)
    ];
  };
  const block = (one) => shown(one) && !getComputedStyle(one).display.startsWith('inline');
  const column = (story) => {
    let kids = [...story.children].filter(block);
    while (kids.length === 1 && [...kids[0].children].some(block)) {
      story = kids[0];
      kids = [...story.children].filter(block);
    }
    const [left, right] = inner(story);
    if (kids.length === 0) return [left, right];
    const boxes = kids.map((one) => one.getBoundingClientRect());
    return [
      Math.max(left, Math.min(...boxes.map((one) => one.left))),
      Math.min(right, Math.max(...boxes.map((one) => one.right)))
    ];
  };
  const place = () => {
    const found = before();
    if (found.length === 0) return;
    const story = found.reduce((tall, one) =>
      one.getBoundingClientRect().height > tall.getBoundingClientRect().height ? one : tall);
    const moved = [...found.slice(0, found.indexOf(story)).reverse(), fold];
    for (const one of moved) {
      one.style.marginLeft = '';
      one.style.marginTop = '';
      one.style.width = '';
    }
    const [left, right] = column(story);
    if (right - left < 160) return;
    const [start] = inner(fold.parentElement);
    for (const one of moved) {
      one.style.boxSizing = 'border-box';
      one.style.maxWidth = 'none';
      one.style.marginLeft = `${left - start}px`;
      one.style.marginRight = '0';
      one.style.width = `${right - left}px`;
      one.style.justifySelf = 'start';
      one.style.alignSelf = 'flex-start';
    }
    const look = getComputedStyle(story);
    const below = parseFloat(look.paddingBottom) + parseFloat(look.borderBottomWidth);
    if (below > 16) moved[0].style.marginTop = `${16 - below}px`;
  };
  const safely = () => {
    try { place(); } catch (error) { console.warn('Lem: the fold keeps its place', error); }
  };
  safely();
  addEventListener('load', safely);
  if ('ResizeObserver' in window) {
    let width = document.documentElement.clientWidth;
    new ResizeObserver(() => {
      if (document.documentElement.clientWidth === width) return;
      width = document.documentElement.clientWidth;
      safely();
    }).observe(document.documentElement);
  } else {
    addEventListener('resize', safely);
  }
})();
</script>
"""


def served(body: bytes) -> bytes:
    """The explainer page `body` as the board serves it: its fold's look right after the fold's
    end marker, or the page as stored when it has no fold with a text field."""
    start = body.find(START)
    if start < 0:
        return body
    end = body.find(END, start)
    if end < 0 or body.find(OPEN, start, end) < 0:
        return body
    at = end + len(END)
    return b"".join((body[:at], LOOK, body[at:]))
