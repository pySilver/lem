---
worth: later
where: src/lem/kernel/folders.py:form
added: 2026-12-10
---
# Two first writes of a folder at one moment refuse old-state

Two `lem` processes write first into a home folder or a `.lem/state/` folder that is absent, at
the same moment. The first one runs `folders.marked`: it makes the folder and publishes
`lem-state.json` with `files.publish`, which first writes a temporary file
`.lem-state.json.XXXX` into the folder and then links it to the name. The second one runs
`folders.form` in that moment: it finds no marker and a name that is not in `empty`, the
temporary file, and gives `old`. Its command refuses with `old-state` ("Lem's home folder ...
holds the files of Lem 0.3"), which is false. The builder of hung-test-run-frees-its-place saw
it once in a test run on 2026-12-10.
