"""The look of an explainer page's folds, kept in the stored page, in a block of its own right
after the fold "Markdown for agents", so every viewer gets it; the fold's readers read only
between the fold's markers (`explainer_fold.markdown_of`), so none of the look is in their read.

The fold sits outside the story; the look matches it and the boxes between to the story's column
at each width, and sizes the text field to its contents by CSS or the script, else it scrolls.

The script adds Copy once at run time: it tries the clipboard, then a copy of the selection, and
where the frame allows neither it leaves the text selected and names the keyboard shortcut.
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
