"""The look of an explainer page's folds, which the stored page carries in a block of its own right
after the fold "Markdown for agents" (`explainer_fold.folded`;
`docs/plans/2026-12-14-explainer-boxes-keep-column-width.md`, task 1, criteria 1 to 4).

The fold goes before the page's last `</body>`, after the story's container, so with no look it
runs from the window's left edge to its right edge with the browser's small text box. Every viewer
shows the stored file (the Inbox's page view, the criteria's review, a browser), and the board
serves it too, so the look goes into the file: a style and a small script between two markers of
their own, after the fold's end marker. The fold's readers read only between the fold's markers
(`explainer_fold.markdown_of`, "Check your read", the merge agent), so nothing of the look lands
in their read.

The style shows the text field as a block of text: as wide as the fold, no border of a form field,
no resize handle and no scroll bar, as high as its whole text (`field-sizing: content` where the
engine has it). Where it has not, the script sets the height from the text's when the fold opens
and when the page's width changes; with no script either, the field is many lines high and
scrolls. The script also finds the story, the tallest element before the fold beside it, and
lines up the fold, and each element between the story and the fold (the merge page's "Check your
read"), with the story's column: the content box of the story, or of the one element it wraps,
narrowed to where its elements are; the first of them comes up into the story's bottom padding,
16 pixels under its last line. It lines them up again when the page's width changes. The page's
own layout decides the column, so a page of any width and container takes it.

The script puts a Copy button in the fold, after its summary. A click writes the field's text to
the clipboard, else selects it and asks the browser to copy the selection; then the button says
"Copied". When the viewer's frame allows neither, the button says that it could not copy and
that Cmd+C (Ctrl+C off a Mac) copies, and the whole text stays selected. Everything the script adds
is made at run time, so the stored page holds no text a person sees beyond the fold's own; and it
runs once on a page however often the look comes after the fold.
"""

START = "<!-- lem:markdown-look -->"
END = "<!-- /lem:markdown-look -->"
STYLE = """<style>
details.lem-markdown { box-sizing: border-box; margin-top: 32px; margin-bottom: 48px;
  padding-bottom: 16px; max-width: none; }
details.lem-markdown > summary { cursor: pointer; }
details.lem-markdown > button.lem-copy { display: block; margin: 8px 16px 0; padding: 4px 12px;
  font: 13px/1.4 system-ui, -apple-system, sans-serif; color: inherit; background: transparent;
  border: 1px solid color-mix(in srgb, currentColor 30%, transparent); border-radius: 6px;
  cursor: pointer; }
details.lem-markdown > textarea { display: block; box-sizing: border-box;
  width: calc(100% - 32px); max-width: none; height: min(70vh, 40rem); min-height: 0;
  margin: 8px 16px 0; padding: 12px 14px; resize: none; overflow: auto; border: 0;
  outline: none; box-shadow: none; appearance: none;
  white-space: pre-wrap; overflow-wrap: anywhere; tab-size: 4;
  font: 13px/1.55 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color: inherit;
  background: color-mix(in srgb, currentColor 5%, transparent); border-radius: 8px; }
@supports (field-sizing: content) {
  details.lem-markdown > textarea { field-sizing: content; height: auto; overflow: hidden; }
}
</style>
"""
SCRIPT = """<script>
(() => {
  const fold = [...document.querySelectorAll('details.lem-markdown')].pop();
  if (!fold || !fold.parentElement || fold.dataset.lemLook) return;
  fold.dataset.lemLook = 'on';
  const field = fold.querySelector(':scope > textarea');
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
  const grown = window.CSS && CSS.supports && CSS.supports('field-sizing', 'content');
  const fit = () => {
    if (!field || grown || !fold.open) return;
    const look = getComputedStyle(field);
    const edges = parseFloat(look.borderTopWidth) + parseFloat(look.borderBottomWidth);
    field.style.overflow = 'hidden';
    field.style.height = 'auto';
    field.style.height = `${field.scrollHeight + edges}px`;
  };
  const safely = () => {
    try { place(); } catch (error) { console.warn('Lem: the fold keeps its place', error); }
    try { fit(); } catch (error) { console.warn('Lem: the text keeps its height', error); }
  };
  const summary = fold.querySelector(':scope > summary');
  if (field && summary) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'lem-copy';
    button.textContent = 'Copy';
    const key = /Mac|iPhone|iPad/.test(navigator.platform) ? 'Cmd+C' : 'Ctrl+C';
    let timer = 0;
    const say = (words, back) => {
      clearTimeout(timer);
      button.textContent = words;
      if (back) timer = setTimeout(() => { button.textContent = 'Copy'; }, 2000);
    };
    const selected = () => {
      field.focus();
      field.select();
      field.setSelectionRange(0, field.value.length);
    };
    const copied = () => {
      field.setSelectionRange(0, 0);
      button.focus();
      say('Copied', true);
    };
    const byCommand = () => {
      selected();
      let done = false;
      try { done = document.execCommand('copy'); } catch (error) { done = false; }
      if (done) {
        copied();
        return;
      }
      selected();
      say(`Could not copy: the text is selected, press ${key}`, false);
    };
    button.addEventListener('click', () => {
      const board = navigator.clipboard;
      if (!board || !board.writeText) {
        byCommand();
        return;
      }
      board.writeText(field.value).then(() => say('Copied', true), byCommand);
    });
    summary.after(button);
  }
  fold.addEventListener('toggle', safely);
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
LOOK = STYLE + SCRIPT
BLOCK = f"{START}\n{LOOK}{END}\n"


def without(rest: str) -> str:
    """`rest`, the page after the fold's end marker, without the line end after that marker and
    without the look's block when the block comes right after it."""
    rest = rest.removeprefix("\n")
    if not rest.startswith(START):
        return rest
    end = rest.find(END)
    if end < 0:
        return rest
    return rest[end + len(END) :].removeprefix("\n")
