---
worth: later
where: tools/board-kit/controllers/pictures.js:drop
added: 2026-12-10
---
# A Files picture closes as the tab finishes its visit

Open the Files tab of a task with a picture. On a busy page, the tab can show before Turbo
sends `turbo:before-cache`. Click a picture in the new tab before that event. The picture
controller stops the load or closes the viewer. Click the picture again to open it.

The keyboard search test records the late event in `reports/04-browser-case.md` of the
`test-runs-do-not-wait-behind-landings` task. The picture controller still calls `drop` on
that event. The report did not time a real picture click in the gap.
