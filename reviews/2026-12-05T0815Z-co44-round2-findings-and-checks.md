# CO-44, focused round 2: findings, checks and changes (2026-12-05)

The request was `reviews/2026-12-04T1715Z-co44-round2-review-request.md`. Five outside reviewers answered (1, 2, 3, 6 and
7); their answers are stored verbatim in the private research checkout.

## Verdicts

| | R1 | R2 | R3 | R6 | R7 |
|---|---|---|---|---|---|
| Kernel diff | send | send | send | send | send |
| Kernel message | one sentence (K3) | as is | K3 reworded | K3 reworded | as is |
| Testing note | one clause | separate the two campaigns | separate the two claims | as is (no dates) | separate the two revisions |
| BlueZ test | as is | as is | as is | two blank lines (style) | as is |

No reviewer found a defect in either diff. R7 rebuilt both patched files from the mails: the blobs (`a0e2fc78f438`,
`3835c3f31`) and the patch-ids match. R7 also ran the hook and the condition helpers in a small C harness: two drops
leave one condition open, and only a Timeout reply with three zero bytes passes.

## Findings and checks

| # | finding (reviewers) | check here | change |
|---|---|---|---|
| 1 | K3's "direct" is unclear to a reader who has not seen the review (R1, R3, R6; R2 and R7 would keep it) | Agreed: the word only makes sense against the errno path the reader has to reconstruct | **Changed** to "HCI status codes passed to mgmt_status() still go through mgmt_status_table[] and are unchanged." (R6's form; R1's is the same in the singular) |
| 2 | The testing note can be read as one campaign of all eleven testers with the final test on all seven kernels (R1, R2, R3, R7; R6 calls it fair) | True: on 12-04 the full eleven ran only on bluetooth-next; on the other six, the full eleven are from 12-03 (same kernel diff, earlier test), with mgmt-tester and mesh-tester rerun on 12-04 | **Changed:** a second paragraph says which version of the test ran where, without dates (R6 and R3 prefer no dates) |
| 3 | `doc/tester.config` does not enable hung-task detection, so "no hung-task report" needs it on (R6) | Our images add a `hungtask.config` fragment to `tester.config` (the `.versions` records in `send-20261204/evidence-round1/img-versions/`) | **Changed:** "with hung-task detection added" |
| 4 | BlueZ style M1: a statement directly followed by `if` (R6) | **Confirmed:** `doc/coding-style.rst` M1 is mandatory, and its only exception (an `if` checking the result of the line before) does not apply to either place. The in-tree hook check at `mgmt-tester.c:12990` has the blank line | **Fixed:** two blank lines. With them, a one-line comment says why `expect_hci_command_done` is free in this case (R6). New test patch-id `2653a1e97353c8c3`; being re-measured |
| 5 | Reuse of `expect_hci_command_done` (all five accept it; R2 withdraws its dedicated-field proposal) | — | Unchanged |
| 6 | `hciemu_add_hook() < 0` misses its 0-without-btdev path (R1, R2, R3) | The case still cannot pass: with no hook the emulator answers and the case fails on the status, and the open condition is a second backstop | Unchanged |
| 7 | Optional: move `test_add_condition()` after the hook check (R3); reword K4 (R7) | Not needed for correctness; each from one reviewer | Not taken |
| 8 | MakeCheck is skipped by the bot for this file; say "all applicable checks passed" (R2, R7) | Agreed | In the record; the separate `make check` result is kept |

**Checked here, not raised:** BlueZ's M2 (start a multi-line comment on its second line) is not the practice in
`tools/mgmt-tester.c`: 106 multi-line comments open with text on the first line, against 1 that does not. 20 of them
were added recently. The test's comment follows the file.

## The package

`contributions/CO-44-mgmt-timeout-reported-as-auth-failed/send-20261205/` supersedes `send-20261204/`:
- **The kernel patch:** the diff is unchanged (patch-id `63e2170f…`); the message changes as in findings 1 to 3.
- **The BlueZ test:** findings 4 and the dependency note below `---`.
- **Re-measured on the new test's exact bytes** (details in the package README):
  - the compiled `mgmt-tester` object is byte-identical to round 1's without the sanitizer's line numbers;
  - the case fails 0 of 3 on base with 0x05 and passes 3 of 3 patched with 0x08, on bluetooth-next `add478b0177d`;
  - the bot's nine checks pass, and `make check` gives 43 PASS and 1 SKIP.
