# Compatibility tests across releases

Status: Built in `263095101` from the plan in `2cc8893e7`. The plan talk added the receipt and backlog checks in decisions 4 and 5 (`5e7f60a53`, `302b06e1d`).

careful: yes. Task 1 could let a pull request say green when it should not if a compatibility check accepts lost text or an item in the wrong checkout.

## Acceptance criteria

Size: full, because two release checks must still detect data loss and an item in the wrong checkout.

1. The explainer test passes with Lem 0.4.33 and 0.4.34 as the previous release and detects a lost first blank line.
   1. The checkout and the previous release each write an explainer page. The Markdown starts with a blank line.
   2. Each reads the other’s Markdown byte for byte. The test includes a page without the style block even when both writers add it.
   3. The checkout replaces the Markdown on pages with and without the block. Each page then has exactly one style block after the Markdown end marker.
   4. The previous release reads the replacement text byte for byte. The test fails if a reader loses the first blank line.
   - no test: The existing compatibility test is the change. A copy of `tests/contract/test_explainer_read_by_release.py` on the base would include the repair. On `c343ccb79` the case rejected the style block of 0.4.34. On `263095101` it passed with both tags and failed at line 97 when the reader lost the first blank line.
2. Lem 0.4.33 lists only `shop`, and 0.4.34 also lists `blog` to prevent a repeat proposal, but only `shop` gets a backlog item.
   1. Both `shop` and `blog` have a finding named `scan of 2026-12-08 #1`. The owner keeps the one in `shop` and leaves the other open.
   2. Lem 0.4.33 lists only `shop` as filed. Lem 0.4.34 also lists `blog` so the scan does not propose it again.
   3. The test checks each listed finding by checkout and item path. Only `shop` has an item. The test fails if the item goes to `blog`.
   4. Each release reads both scan records and the receipt for the review. The review needs no second message.
   - no test: The existing compatibility test is the change. A copy of `tests/contract/test_review_read_by_release.py` on the base would include the repair. On `c343ccb79` the case rejected the open proposal in `blog` with 0.4.34. On `263095101` it passed with both tags and failed at line 299 when Keep wrote to `blog`. Both tags also caught a missing `message_id` and an extra item in `blog` in separate runs. The base missed both faults with 0.4.33.

## Tasks

1. **Run both contracts across the release change** (criteria 1 and 2, tests first). The tests are the change. The tester repairs the existing cases together because the release moves their input together. No app code follows.
   - `tests/contract/test_explainer_read_by_release.py`: keep the real tag's fold and its read of the checkout's first and replacement pages. Add an independent page in the form without a look block. Check the original Markdown before replacement and the replacement on each page. Check the one complete look block after the fold on each page the checkout writes.
   - `tests/contract/test_review_read_by_release.py`: keep the day, claim, run, checkout, verdict and receipt checks. In the home review case compare the full list of checkout paths, names and item paths. Check the complete list of Markdown files in each checkout's `docs/backlog` after Keep. Expect just `proposal-scan-2026-12-08-1.md` in `shop` and none in `blog`.
   - In that case's `SCAN_CHILD`, take the one ended run from `past.ended_runs`. Decode the bytes at `told.path_of(folder, run).with_suffix(".json")` with `msgspec.json.decode` and the tag's `lem.records.scan_runs.Receipt`. Check `receipt.run` against `run.at`. Return `receipt.message_id` for the parent to compare with the fake Inbox's `sent.message_id`. Keep the check for zero untold runs. Keep the child import checks in both files.

## Plan talk

The defender and the one reviewer both ran Codex, GPT 6.3 Astra at high effort, as their pane status lines showed. Same family. This machine's `.lem/settings.local.toml` chose the reviewer seat `codex/gpt-6.3-astra:high`.

The reviewer's account agreed with the approved criteria and the code, so the list starts at 2. In four turns the pair settled both questions. Both repairs changed the proof in task 1 at the cause. Neither added a layer. No decision came up twice, no addition went unpriced and no later question came up. Nothing went to the ladder.

2. Would the tag notice a receipt without `message_id`? The old check counted untold runs. On both tags, `telling.received` checks only for a file. Task 1 now decodes that file with the tag's `scan_runs.Receipt` and checks the run and message against the ones that produced it (`told.receipt_written`, decision 4, `5e7f60a5`). The reviewer marked the repair “at the cause.” The question is settled by the two, not checked by the review.
3. Would the test catch an extra item in `blog/docs/backlog`? The two tags read the state copy (`notes_listed.passed_one`). Task 1 now checks both backlog folders after the home review. Only `shop` has the expected file (`review_keep.items_written`, decision 5, `5e7f60a5`). The reviewer marked the repair “at the cause.” The question is settled by the two, not checked by the review.

## Decisions

1. Keep the old page as test data. The tag is free to write the look block (`cec9bbe3c`, `explainer_fold.with_look`). A page stored before that change still needs to read and fold again. Keep the first blank line, literal end marker, textarea end and entity in the example.
2. Expect the scan list the reader supports, independently of the list it returned. In 0.4.33 only a present item counts. From 0.4.34 an open proposal counts too, with a null item path (`b8e9af98e`, `reading.filed_of`). Check both directions of the distinction. The two tags read the kept item's copy under `.lem/state/backlog` from the pass. The checkout writes the item in `docs/backlog` as well (`review_keep.items_written`). A later reader can report the kept path (`notes_listed.item_path_of`). The expected name in these empty checkouts is `proposal-scan-2026-12-08-1.md` (`planning.passed_items`, `item_files.stem_of`).
3. Prove the tests by the tag change and by separate faults. A test line that overlays either changed file on the base would copy the repair there too (`skills/lem/stages/build.md`, “The report”). Give each criterion a `- no test:` line with that reason and the evidence, as in `docs/plans/2026-12-11-suite-plugin-and-versions.md`.
4. Read the scan receipt itself for criterion 2.4. The check for a second send answers a different question. On both tags, `telling.received` calls only `is_file()`. If `told.receipt_written` drops a required field such as `message_id` on a release change, the run still counts as told and the contract would pass with an unreadable receipt. The tag's child already has the run and its folder.
5. Check both backlog folders for criterion 2.3. The two proposals share a name and a file name. If Keep also writes the item in `blog/docs/backlog`, a check of `shop` alone misses it. On both tags, `notes_listed.passed_one` reads the state copy, so even the exact rows of decision 2 can pass. The folder checks use the same home review and its empty checkouts.

## Checks

Use a disposable Lem probe. Run the command below with `BEFORE` at 0.4.33, then run `.venv/bin/python -I -B tests/unit/store/move_before.py 0.4.34` and repeat it. Show both original failures on the latter tag before the repair. After the repair all cases must pass on both tags.

```sh
.venv/bin/python -I -B tests --level contract tests/contract/test_explainer_read_by_release.py tests/contract/test_review_read_by_release.py
```

In the probe, lose the first blank line on read and show the Markdown comparison fails. Separately assign the kept item to the wrong checkout and show the scan comparison fails. Keep the failures and the clean results in the report. The release owns the version and record edits. The task runs no publication step because it changes only the tests.

## The bar

- tests/contract/test_explainer_read_by_release.py: the absence of a look block describes one input, not every previous writer. Keep that input explicitly and check the content and the block after replacement.
- tests/contract/test_review_read_by_release.py: the exact list of 0.4.33 excludes the open proposal that 0.4.34 must list. Check the exact rows for each reader and the item path in each row.
