# X9, the BlueZ CI bot: round 3, the reviewers' findings and what was done

Round 3 was asked with `2026-12-13T0245Z-x9-round3-review-request.md`: two patch sets in one document, A (the mail
fix) and B (the sync fix). Six answers came back, numbered 1, 2, 3, 6, 7, 8. **The text given as Reviewer 3's is
word for word Reviewer 2's,** so there are five distinct answers; Reviewer 3's own was not received. The texts are
kept outside this repository. Nothing is posted upstream.

## Verdicts

| | A, the mail fix | B, the sync fix | One pull request or two |
|---|---|---|---|
| 1 | commits as they are; changes in the pull request text only | submit after a change in commit 1 | two, A first |
| 2 | submit after small changes | submit after safety changes, or stop at its commit 2 | two, A first |
| 6 | submit after changes | **do not submit now; offer it** | A alone |
| 7 | submit after changes | submit after more safeguards | two, A first |
| 8 | submit after minor changes | submit after changes, or only its commits 1 and 2 | two, A first |

All five now say: two pull requests, A first, and A should not wait for B.

## Pull request A

| # | Finding | Found by | Checked here | Done for round 4 |
|---|---|---|---|---|
| 1 | The mail still needed fields that were read after the close: the first patch's message id, the series' name and its submitter. A series without one of them was closed, got no mail, and failed the step. Commit 2's message claimed the opposite | 2, 6, 7 (ran it), 8; 1 saw it and would not hold A for it | True in the round-3 code | The mail is composed before the close; if that fails the pull request is left alone in that run. 16 shapes are tested. Without an email configuration nothing is composed and the close happens as before |
| 2 | A series whose name is null gives the subject "RE: None" | 6, 7 | True; `sync_patchwork.py` already handles a null name | The first patch's name is used, as there |
| 3 | An answer is not checked to be about the series or the patch that was asked for | 2, 7 (ran it) | True | Checked for both; an answer about another one waits |
| 4 | "There is nothing to resend" says more than the code knows: a series in `changes-requested` may well need a resend | 2, 7, 8 | True | Comment, commit message and pull request text now say only that no patch meets the sync's condition and that no mail about the age is sent |
| 5 | A state with spaces around it passes as a state | 2, 7 | True | Refused, like a blank one |
| 6 | The blank-state condition prevents no failure | 6 | Partly: alone it changes nothing; beside a pending patch it decides between a mail that may list too little and waiting | Kept. The variant without it fails the tests |
| 7 | With the id checks, test fixtures with a wrong id would pass for the wrong reason | 2, 7 | — | The fake fills in the id that was asked for; only the id tests carry a wrong one. Every variant was run again |
| 8 | `test_unreadable_patch_in_an_applied_series` cannot tell "unknown" from "nothing pending" | 6 | True | Its comment says what it shows: that an unreadable patch does not count as pending. A variant that counts it as pending fails it |
| 9 | No test without patchwork, in a dry run, or for a comment posted by mistake | 2, 6 | — | Added |
| 10 | The mail: add "and not archived" | 2, 8 for; 1 against (a submitter does not know that flag) | — | Not added |
| 11 | The mail: add "A change may already be in the tree even if Patchwork lists it as new" | 7; the others keep the text | — | Not added: "If any of the above has not been applied" already says it |
| 12 | The mail: write "Patchwork" with a capital | 8 | — | Not changed; the bot's own messages write it small |
| 13 | Check a series' `received_total` against its list | 7, as a lesser point | — | Not done: an incomplete series is a policy question |
| 14 | The pull request text: the first bullet promises the branch deletion without the limit; "the mail now reads" for a mail no run printed; "GitHub starts it far less often" from one gap; "nothing is done until the next run"; a 404 for a series is not a 404 for its patches; "a limit that this does not change" hides that the outcome changes; too long | 1, 2, 6, 7, 8 | — | Rewritten: the limit is in the bullet, "would read", the two runs are linked, the cleanup "leaves it alone and goes on", "a series and its patches", "an existing limit of the sync, with a changed outcome here", the testing part folded away |

## Pull request B

| # | Finding | Found by | Checked here | Done for round 4 |
|---|---|---|---|---|
| 15 | The id of a series is not checked, in the patch or in the answer for it, while the cleanup compares it as a number: a string id, or a series answered with another one, drops a series that is new, and its pull request is closed | 1, 2, 7 (ran it), 8 | True (`sid_in_series_list()` compares `int(sid) == series['id']`) | Commit 1 refuses both. Tested through the real path, from the answer to the closing |
| 16 | A list entry that is no patch (`{"series": []}`) passes | 7 (ran it) | True | A patch without an id is refused |
| 17 | A well-formed list that is wrong cannot be seen: an empty one, one that is too short, a `Link` header that is lost or written another way | 2, 6, 7 (ran the header forms), 8 | True; no check of the form can see it | Stated in commit 1, commit 3 and the pull request text. The replay now runs `200 []` with every patch new: B closes all 24 |
| 18 | Confirm each closure by reading that series' patches first | 2 and 7 for every closure; 8 for the empty case; 1 and 6 against (it is another policy, it adds requests, its own failure needs a rule) | — | **Not written. The owner's decision** |
| 19 | Or stop B at commit 2 | 2, 7, 8 as a fallback; 1 against (the step would then pass and still close nothing) | — | The same decision |
| 20 | `--dry-run` still closes and deletes; add a guard | 2 | **Deliberate upstream:** `f102fd6`, "sync_patchwork: Close PR even if dry_run is True", 2022-12-06, found by 7 | Not changed |
| 21 | The replay never showed B alone closing an open pull request | 2 | True: the age cleanup had closed it first | New scenario: the applied series' pull request one day old. Original: nothing closed, the step fails. B alone: closed, branch deleted |
| 22 | `test_unreadable_answer_closes_nothing` raises from a mock and passes on `main` | 6 | True | Ten kinds of untrustworthy answer now go through the real reading of patchwork into `main()` |
| 23 | "Pull requests opened by people are not touched" is about the title, not the author | 7, 8 | True (`pr_get_sid()` reads the title) | Said that way |
| 24 | Commit 3's "the previous two commits"; the pull request text's "as it does today" | 6; 2, 7 | True: only commit 1 refuses answers; a patch without its `series` field is skipped today and its series' pull request closed | Both corrected |
| 25 | **B fixes a state that the evidence says does not occur:** both lines date from the script's first commit in 2022, and the project always has new patches | 6 | The date is right (`5d98abf`, 2022-10-19). Whether the state has ever occurred is not known here | Taken as the main argument for not sending B now (below) |

## The replay and the evidence

| # | Finding | Found by | Done |
|---|---|---|---|
| 26 | `compare.py` keeps one mail and one closing per pull request, so a second one would not show | 7 | Counted: no pull request is mailed or closed twice in any run |
| 27 | `run.sh` pipes the comparison through `tee` without `pipefail`: a failed comparison would exit 0 | 7 | `set -euo pipefail` |
| 28 | Report lines wider than their checks ("every run", "the same mails", "as without A") | 7 | The lines say which runs; envelopes are compared too; the lasting error is run on the unmodified bot as well |
| 29 | `patch-vs-commit.py` dropped the sign of a line and counted each text once | 7 | Lines are compared with sign, file and count. The result stands: nine identical, three differing |
| 30 | "By commit date" can be made exact: each commit was the base of a later pull request of the CI | 6 | Repeated here (`test/public-no-later-than.py`): all six series were public before their mails; the shortest margin is 7 hours, not 27 |
| 31 | "Applied from another version" is wrong for the patches whose changes are identical | 6 | Withdrawn for them. What is seen: they were mailed with 8 lines of context where the commits show 3, so the diff text differs. Whether that is why patchwork did not match them is not tested |
| 32 | 2925 differs in one line (`strcmp` became `strcasecmp`) and should not stand unqualified among the seven | 1, 6, 7 | It has its own clause; the count is "at least seven" |
| 33 | "Patchwork had only #2935's patch as accepted" is false: two patches of 2926 are accepted too | 7 | "Only #2935 had no patch listed as new" |

## What this leaves open

- **A** is ready for a last look: its remaining findings were local and are closed above.
- **B** is improved by what was certain (findings 15, 16, 21 to 24) and otherwise waits for a decision that is
  the owner's: send it as it is; add the confirmation of each closure; cut it to its first two commits; or not send
  it now and only offer it in A's text, which is what A's text does at present.
