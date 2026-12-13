# X9, the BlueZ CI bot: round 2, the reviewers' findings and what was done

Round 2 was asked with `2026-12-12T2330Z-x9-bluez-ci-bot-round2-review-request.md`. Six outside reviewers answered,
all "submit after changes". They then read each other's answers (a cross-review), and answered remarks of the owner
on whether two fixes belong in one pull request. Their texts are kept outside this repository. This page lists what
they found, how each point was checked here, and what round 3 does with it. Nothing is posted upstream.

Reviewers are numbered as in their answers (1, 2, 3, 6, 7, 8).

## What changed in substance

| # | Finding | Found by | Checked here | Done for round 3 |
|---|---|---|---|---|
| 1 | The fix leaves a series with no new patch to the sync step, but the sync does not get to its cleanup when no patch at all is new: `Patchwork.get_series_by_state()` returns the undefined name `series`, and with that fixed `sync_patchwork.main()` returns before `cleanup_pullrequest()` | 1, 2, 6, 7, 8; 3 the early return | Read in the source at `c7d077f185cd`. Reproduced in the replay: with only an applied series in the world, the patchwork step fails | A second, separate patch set (B) fixes it. The first one (A) now says so instead of promising the closure |
| 2 | Fixing those two lines alone is dangerous: an answer `200 {}` to the list of new patches then reads as "no new series", and the cleanup closes every pull request made from a series and deletes its branch. A patch record without its `series` field is skipped and its series dropped the same way | 7 (ran it), 2 | Read in the source (`get_all()` iterates whatever a page decodes to). Reproduced in the replay with the real bot: the two-line fix closes all 24 pull requests | B's first commit refuses an answer that is not a list, and a patch without the list of its series. The replay keeps the two-line fix as a control |
| 3 | Pull request 2926 is not "partly applied (2 of 4)": all four changes are in BlueZ master | 6; confirmed by 2, 3, 7, 8 in the cross-review | In the tree: `9de52c6b51c4`, `b0ffc6b9241f`, `2d690b7b42ed`, `79162c108911`, all committed 2026-11-25. In the list archive: patchwork's notification for version 3 lists the four commits, the one for version 4 says "no matching commit" for patches 3 and 4 | Commit 2's message is rewritten around this. The claim is corrected in the records |
| 4 | "Applied to bluez.git on 12-10 17:38" is the commit's date, not the time it was pushed; "patchwork was 23 hours late" does not follow | 6 | True: only the committer date is known. Patchwork's notification is dated 2026-12-11 16:40:14 UTC in the list archive | Commit 1's timeline starts from patchwork's notification. The 23 hours are gone |
| 5 | All 20 unit tests still pass with both type checks removed: a malformed patch in a one-patch series looks the same as a patch that is not pending | 7 (ran it) | Reproduced by construction in round 3: each check is removed on a scratch branch and the tests are run on it | New cases put the unreadable patch before and after a readable pending one, and in an applied series. Six mutants of A and four of B now all fail the tests |
| 6 | A pending patch without a name would raise after the pull request is closed: closed, no mail, the step fails | 2, 7, 8; 3 proposed the fix | True in the round-2 code (`patch['name']` was read while composing the mail) | The names come from the series' own entries and are checked before the close |
| 7 | An answer that is not a series (a list, a string) makes `get_series()` raise outside its `try`; the step fails | 2, 7 | True: `series.get()` on a list | Checked inside the `try`; such an answer waits for the next run. 14 shapes are tested |
| 8 | The replay's claims were wider than the replay: the mails are "equal" only after the `Created:` line is replaced; the series error was injected in the cleanup step only; a lasting error makes the patchwork step fail | 1, 3, 7 (the `Created:` line); 2, 3, 6, 7 (the error) | True, read in `compare.py` and `fake_world.py` | The report says both. New scenarios: an error that lasts, a second run after the error, a series that is gone (404), no new patch anywhere, a malformed list |
| 9 | The patch states in the replay are reconstructed from commit and repost dates, not patchwork's states at the time | 6, 8 | True (`record.py`) | Stated at the top of the report |

## The mail's wording

| # | Finding | Found by | Done |
|---|---|---|---|
| 10 | "These patches … they" is wrong for a series of one patch, which is most of them | all six | "the following", "any of the above … it" |
| 11 | The list is what patchwork said when the CI looked, not a standing fact | 2, 3, 7, 8 for; 1 and 6 find it harmless | "When the CI checked, patchwork listed the following as new" |
| 12 | "is still open" beside "has been closed" | noted in round 2 | "was still open" |
| 13 | Remove "the CI takes no further action on this series" | 2, 7 for removing; 1, 3, 6, 8 for keeping (a closed pull request is not created again, `pr_exist_sid()`) | Kept |
| 14 | Soften "must be resent" to "please resend" | 2, 7, 8 for; 6 against (it is the maintainer's wording) | Kept |
| 15 | A sentence that patchwork may lag behind the tree | 7 for; 6 against: for 2926 patchwork never catches up | Not added. "If any of the above has not been applied" covers both cases |

## Smaller points

| # | Finding | Found by | Done |
|---|---|---|---|
| 16 | A blank state should not count as a state | 2, 7 for; 6 against | Checked; one more condition in the same `if` |
| 17 | Say that `'new'` is the slug of the state id 1 the sync asks for | 1 | In the docstring |
| 18 | The pull request text: remove "Drop it if you don't want tests"; a stray ")"; name the states that are skipped; show the mail; explain the 16-hour gap between runs; say why the steps are not swapped | 1, 2, 3, 7, 8; 6 (show the mail) | The text is rewritten |
| 19 | The README should name what the tests need (PyGithub, requests) | 2, 6, 7, 8 | Named, with a `docker run` line for the CI image |
| 20 | The test file's mode | noted in round 2 | 100644 in the pull request |
| 21 | "for every way the state of a patch can fail to be read" promises too much | noted in round 2 | "for failed and malformed answers" |
| 22 | Use 12 characters for both hashes | noted in round 2 | Done |
| 23 | The test's expected mail text: keep it written out (1, 2, 3, 7, 8) or build it from the code's template (6) | — | Kept written out: the wording is part of what is tested. A one-patch case is added |
| 24 | The fake patchwork: states per series instead of subclasses; find the list in the mail by its place | noted in round 2 | Done |
| 25 | "The log says 'Try the next time'" | noted in round 2 | "Retry on the next run" |

## The scope question

Should the sync's defect be fixed in the same pull request?

- **Before reading each other:** 1 and 2 said yes, as its own commit; 3 and 7 said separately; 8 said either; 6 called
  it not ours.
- **In the cross-review:** 2, 3 and 8 argued for one pull request with separate commits (by their count the repository's own
  history has 7 multi-commit pull requests of 10 merged). 1, 6 and 7 argued for keeping it out. 7 gave the
  technical reason: the sync fix can close every pull request on one bad answer (finding 2), which is a different
  risk from a mail's wording.
- **After the owner's remarks to them** (that a maintainer should be free to take each fix alone and at its own
  time, and may know more about the second problem than we do): all six favour separate pull requests. 6 would
  also split the decision from the mail; the other five keep those together.
- **The owner's decision:** not taken yet. He decides it during the review rounds (2026-12-13). Round 3 therefore
  shows both patch sets as two pull requests in one review document, with what each does alone and together.

## Found here while reworking, not by a reviewer

- **More of the 24 mails were wrong than two.** Comparing the patches that patchwork had as new with BlueZ master:
  the changes of pull requests 2851, 2856 and 2872, and of six of the seven patches of 2930, are in the tree with
  identical changed lines and commit dates before their mails; 2925's with one line different. With 2926 and 2935
  that is 7 of the 24 mails saying "never applied" about changes that were in the tree, by commit date. The tables
  are in the round-3 request.
- **A patch error is recovered in the same run.** When patchwork cannot return an applied series' patch, the
  cleanup step leaves the pull request and the patchwork step closes it minutes later, because it reads the list
  of new patches and not that patch. The recovery scenario of the replay therefore uses the series error.
