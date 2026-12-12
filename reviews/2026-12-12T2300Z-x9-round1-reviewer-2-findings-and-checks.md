# X9, the BlueZ CI bot: round 1, reviewer 2's findings and what was done (2026-12-12)

One outside reviewer answered the request `2026-12-12T2000Z-x9-bluez-ci-bot-review-request.md` (as at `6cffe56a`,
before the replay existed). Verdict: **submit after changes**, both commits together, with the test included. The
full text is kept outside this repository.

## Findings, each checked

| # | Finding | Check | Done |
|---|---|---|---|
| 1 | `get_pending_patches()` catches a failed request, but not a bad answer: `None`, a missing `state` or `archived`, a null state | True: the filter ran outside the `try`. A null state was read as "not pending", so the pull request would have been left to the sync on no evidence | **Changed:** reading and judging are in one `try`; a state that is not a string, or an `archived` that is not a boolean, counts as unknown. Five unit cases |
| 2 | A series that cannot be read is still closed (without a mail), while an unreadable patch now waits. An outage should not decide | True, and kept from the original on purpose in round 1. Checked that waiting is safe: the sync closes the pull request of any series with no new patch, a missing series included | **Changed:** an unreadable series waits too. This is a change of existing behaviour, and the pull request text says so. Unit case; replay scenario |
| 3 | Leaving a resolved series to the sync is right | — | kept |
| 4 | "new and not archived" is the right rule, because it is the sync's | — | kept; the docstring says so |
| 5 | Commit 2 acts on "some pending", not on "partly applied" (rejected, superseded, archived count too) | True by the code | **Changed:** title "report the patches still pending in patchwork"; unit cases for partly rejected and partly archived |
| 6 | The old mail can still say "never applied" of an applied series: patchwork can lag behind git | True. For our own patch patchwork's notification came 23 hours after the commit | **Changed:** one mail text for every series. It says what the CI knows: the pull request is old, and patchwork still lists these patches as new |
| 7 | The new text said the pull request is open "because" patches are pending, that "no further action is taken on this series", and that patches "must be resent" to be considered | True: the first is not known; the second is true only of the CI; a maintainer can apply without a resend | **Changed:** "the CI takes no further action on this series"; "If these patches have not been applied and should still be considered, they must be resent … so that the CI picks them up again" |
| 8 | `pending=None`, `[]` and "all" selected the same old mail | True by the code; not reachable then | **Changed:** composing a series mail without pending patches raises |
| 9 | Waiting is better than closing blindly; no retry counters | — | as proposed |
| 10 | A race remains between reading the state and closing | True; not solvable here | not changed; the mail's wording no longer depends on it |
| 11 | Are branches of pull requests closed for age ever deleted? Does the sync make a new pull request for a closed series whose patches are still new? | **Replay:** the sync makes none (it finds the closed one). **Branches are left:** in the replay for all 23, and on GitHub the branches of #2935 and #2926 still exist | not in this pull request; recorded in `docs/issues.md` X9 as a separate observation |
| 12 | Missing unit cases: bad answers, a failure on the last patch, a failure that must not stop other pull requests, mixed states, no patchwork request for young or person-made pull requests | — | **Added:** the test has 20 cases |
| 13 | Only one test checked the exit status | True | **Changed:** every run asserts a clean end |
| 14 | The test replaced module globals for good | True | **Changed:** `mock.patch.multiple`, restored after each run |
| 15 | "the same mail" was checked by one phrase | True | **Changed:** the whole text is compared, with subject, `In-Reply-To`, `References`, `Reply-To` and recipients |
| 16 | The unit test shows the cleanup only, not that the sync then closes the pull request and deletes the branch | True of the unit test | **Covered by the replay** (written after the request went out): both steps run, and the applied series is closed by the sync with its branch deleted |
| — | Commit structure: tests with each commit, or a third commit | — | a third commit, so that it can be dropped; every commit leaves the tree working |
| — | Pull request text: exact dates instead of "two days earlier"; "reported applied after the run started"; "crossed the age limit"; say that an unknown state waits; include the tests | Checked: commit 2026-12-10 17:38 UTC, mail 12-12 08:23 UTC, 38 h 45 min. `days_created > 14` on whole days means 15 full days | **Changed** as proposed |
| — | Do not put the count of 24 mails in the pull request text as a failure rate | Agreed: two wrong of 24 in ten unusual days is not a rate | the 24 appear only as the test data |

## Not taken

- **Validating against a list of patchwork states:** the reviewer advises against it too.
- **A distinction between a missing series and a failed request:** the bot's patchwork client reports both the same
  way, and the sync closes the pull request of a missing series anyway.

## Result

Three commits (`contributions/X9-bluez-ci-bot-resend-mail/patches/`):
1. `cleanup_pr: check the patch state before closing a series PR`
2. `cleanup_pr: report the patches still pending in patchwork`
3. `tests: add tests for cleanup_pr`

- **Unit test, 20 cases:** 18 fail on `main`, 4 after commit 1 (the mail's text), none after commit 2.
- **Replay of the whole bot on the 24 real series:** all checks pass
  (`contributions/X9-bluez-ci-bot-resend-mail/test/replay/RESULT-20261212.md`).
- **Next:** round 2, `2026-12-12T2330Z-x9-bluez-ci-bot-round2-review-request.md`.
