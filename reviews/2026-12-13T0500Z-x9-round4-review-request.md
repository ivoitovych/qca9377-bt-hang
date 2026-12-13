# X9, the BlueZ CI bot: round-4 review request. Pull request A for a last look; pull request B held

**Self-contained.** The defect, both patch sets in full, their tests and results, and both pull request texts are
on this page. Nothing is posted upstream; the project's owner opens the pull request after the review rounds.

**Where round 3 left it** (`reviews/2026-12-13T0400Z-x9-round3-findings-and-checks.md`). Five distinct answers:
- **All five: two pull requests, A first, and A should not wait for B.**
- **A, the mail fix:** nearly ready. One real hole was left (the mail needed fields that were read after the pull
  request was closed), plus checks of identity and several statements that claimed too much.
- **B, the sync fix:** its first commit was not enough of a guard, and the reviewers split on what B should be:
  as it is, with each closure confirmed first, cut to its first two commits, or not sent at all for now.

**What this round asks.**
- **For A: a last look.** Section 2 lists every change since round 3, before and after. Is anything left that
  would stop you from submitting it?
- **For B: only corrections.** B is improved where the reviews were certain and is otherwise held. What it should
  become is the owner's decision (section 7). If you see a reason for or against an option that round 3 did not
  give, say it.
- **Research, requested explicitly, for the owner's two decisions** (added after the request was first published):
  whether A and B go upstream as two pull requests or one, and in which order; and what B becomes. Please do your
  own research for both, as deep as you find useful, and give a recommendation with its reasons. Questions 7 and 8
  say what would help.

Upstream: `github.com/bluez/action-ci`, branch `main`, base `c7d077f185cd` (2026-11-12). The bot is a GitHub
Action; `bluez/bluez` and `bluez/bluetooth-next` run it from `main` on a schedule, so a merge is live at the next
run.

## 1. The defect, in short

The bot mirrors each patch series from patchwork as a pull request, to run the CI on it. `bluez/bluez`'s workflow
runs two of its steps in this order:

1. **`cleanup` (`cleanup_pr.py`).** A pull request made from a series is closed once it is over 14 days old, and
   the submitter is mailed that "the series was never applied to the tree" and "must be resent". Only the age is
   read.
2. **`patchwork` (`sync_patchwork.py`).** It asks patchwork for the patches that are new and not archived, makes
   pull requests for their series, and closes every other series' pull request, deleting its branch, with no mail.

Two ways lead to a false mail:
- **The state changes between two runs** and the pull request passes the age limit before the next one. That
  happened to a patch of ours: patchwork reported it as applied on 2026-12-11 at 16:40 UTC, the run before had
  started at 16:29, the next one started at 08:22 the next day and mailed "never applied".
- **A patch that patchwork has as new is in the tree.** Section 6: of the 24 such mails from 2026-12-03 to 12-12,
  at least seven were about changes that were public in the tree before the mail, and for six of those patchwork
  still listed patches as new.

## 2. What changed since round 3

### Pull request A

| | Round 3 | Now |
|---|---|---|
| The mail's own needs | The first patch's message id, the series' name and its submitter were read after the pull request was closed. A series lacking one was closed, got no mail, and the step failed | The mail is composed before the close. If that fails, the pull request is left alone in that run and the step goes on. Without an email configuration nothing is composed, and the close happens as before |
| A series whose name is null | Subject "RE: None" | The first patch's name, as `sync_patchwork.py` does |
| Whose answer is it | Not checked | The series' id must be the one asked for, and each patch answer's id the one asked for; otherwise the pull request waits |
| A state with spaces around it | Passed as a state other than `new` | Waits, like a blank one |
| "Nothing to resend" | In a comment, the commit message and the pull request text | Gone: the code only knows that no patch meets the sync's condition, so no mail about the age is sent |
| Commit 2's message | "so that a bad answer cannot leave a closed pull request without its mail" | Says what is composed before the close and which cases wait |
| The pull request text | See finding 14 of the round-3 page | Rewritten; the two workflow runs are linked; the testing part is folded away; the sync fix is offered, not announced |
| Tests | 23 | 32. New: answers about another series or patch, the mail's needs (16 shapes), a null name, a submitter without an address, no email configuration, no patchwork, a dry run. "Left alone" now also means no comment was posted |
| Variants with one check removed or one decision changed | 6, all failing the tests | 12, all failing the tests |

Not changed, with the reason in the round-3 page: the mail's text (no "and not archived", no sentence about the
tree, "patchwork" written small); no check of a series' `received_total`.

### Pull request B

| | Round 3 | Now |
|---|---|---|
| The id of a series | Not checked: a string id, or a series answered with another one, dropped a series that is new, and its pull request was closed | Commit 1 refuses both, and a patch without an id |
| Commit 3's message | "Since the previous two commits …", "pull requests opened by people" | "Since the first commit …"; the pull requests "whose title carries a `[PW_SID:...]` mark" |
| What B does not solve | Offered as an option at the end of the text | Stated in commit 1, commit 3 and the text: a well-formed list that is wrong (empty, too short, a page not followed) cannot be seen, and with an empty one every series pull request is closed |
| `--dry-run` | — | Unchanged on purpose: upstream made the sync close pull requests in a dry run deliberately (`f102fd6`, 2022-12-06) |
| Tests | 13 | 19. New: series ids, a patch without an id, and ten kinds of untrustworthy answer taken through the real reading of patchwork into `main()` |
| Variants | 4, all failing | 7, all failing |

### The replay and the evidence

| | Round 3 | Now |
|---|---|---|
| A second mail or closing for one pull request | Would not have shown | Counted in every run |
| A failed comparison | The script would still exit 0 (a pipe through `tee`) | `set -euo pipefail` |
| B alone | Never shown closing an open pull request | New run: the applied series' pull request one day old |
| A well-formed wrong answer | Not run | New run: `200 []` with every patch new |
| The lasting error | Run on A only | Run on the unmodified bot too |
| "In the tree by commit date" | Commit dates | Each commit was the base of a later pull request of the CI: public before the mail, by 7 hours at the least |
| "Another version was applied" | Said of six series | Kept for 2926 only, where patchwork's notifications show it. For the nine patches with identical changes: they were mailed with 8 lines of context where the commits show 3; whether that is why patchwork did not match them is not tested |

## 3. Pull request A as it is now

Branch `cleanup-pr-check-patch-state`, three commits on `c7d077f185cd`. The full commits are in section 9.

**The decision** (`update_pull_request()`, for a series pull request over 14 days old):

| What patchwork answers | What the bot does |
|---|---|
| The series or a patch cannot be read; or the answer is not what patchwork sends, or is about another series or patch (not that series; a patch without a state, with a blank, padded or non-text state, or without a true/false `archived`); or patchwork is not set up | Nothing. Logged as an error; the cleanup step goes on and does not fail |
| No patch is new and not archived | Nothing, and no mail. Left to the sync step's cleanup, which closes it and deletes its branch whenever some patch is new in the project |
| Some patch is new and not archived, but the mail cannot be composed from what patchwork sent (a pending patch without a name; no message id of the first patch; no name of the series and none of its first patch; no submitter) | Nothing. Logged as an error; tried again on the next run |
| Some patch is new and not archived, and the mail can be composed | The pull request is closed and the mail sent, listing those patches |

**What is still as before:** a mail that fails to send after the close (SMTP) leaves a closed pull request without
its mail. That is two outside operations, and not this change's subject.

**The mail** is unchanged since round 3:

```
This is an automated email and please do not reply to this email.

Dear Submitter,

This series was picked up by the CI more than 2 weeks ago and the pull
request created for it was still open.

   Series:       {title}
   Pull Request: {url}
   Created:      {created_at}

When the CI checked, patchwork listed the following as new:

{pending}

The pull request has been closed and the CI takes no further action on
this series.

If any of the above has not been applied and should still be considered,
it must be resent to the Linux Bluetooth mailing list
(linux-bluetooth@vger.kernel.org) so that the CI picks it up again.

---
Regards,
Linux Bluetooth
```

**Unit tests** (`tests/test_cleanup_pr.py`, 32 test methods, several with many sub-cases; run in the bot's image,
no network). A method with failing sub-cases counts once:

| revision | failing test methods |
|---|---|
| `main` | 27 of 32 |
| commit 1 | 9: the mail's text, its list, and what is checked before the close |
| commit 2 | none |

**One check removed or one decision changed at a time** (scratch commits, never proposed). Every variant fails:

| variant of A | failing test methods |
|---|---|
| no type check of state and archived | 3 |
| no blank or padded state check | 2 |
| no check of the series answer | 3 |
| no check of the series' id | 1 |
| no check of the patch answer's id | 5 |
| no name check | 1 |
| names taken from the patch answer | 6 |
| archived ignored | 2 |
| an unreadable patch counts as pending | 8 |
| the mail not composed before the close | 1 |
| no check of the mail's fields | 1 |
| no fallback to the first patch's name | 1 |

## 4. Pull request B as it is now: held

Branch `sync-empty-new-series`, four commits on `c7d077f185cd`, independent of A.

| | |
|---|---|
| 1 `patchwork: don't take a malformed answer for fewer series` | A page that is not a list raises. A patch without an id or without the list of its series raises. A series without a numeric id, or answered with another one, raises. The run then fails and closes nothing |
| 2 `patchwork: return an empty list when no patch is new` | `return series_list` where the undefined `series` was returned |
| 3 `sync_patchwork: clean up the pull requests when no series is new` | The early return goes; the cleanup runs with the empty list |
| 4 `tests: add tests for sync_patchwork with no new series` | `tests/test_sync_patchwork.py`, 19 test methods |

**Unit tests:**

| revision | failing test methods |
|---|---|
| `main` | 11 of 19 |
| commit 1 | 4 |
| commit 2 | 3 |
| commit 3 | none |

**Variants,** all failing: no page check (3 methods), the old skip of a patch without its series (3), no patch id
check (2), no series id check (1), no check of the series answer (2), the undefined name back (2), the early
return back (3).

**What B cannot do.** It cannot tell a well-formed list that is wrong from a true one. With `200 []` while every
patch is new, B closes all 24 pull requests and deletes their branches (the replay below runs it). The cleanup
already trusts a list that is merely too short; B extends that trust to the empty list.

**Why it is held.** Section 7.

## 5. The replay: the whole bot in a container

**What runs.** The bot's own `entrypoint.sh`, unmodified, both steps in `bluez/bluez`'s order, in the bot's own
image. It talks HTTPS and SMTP to stand-ins for `api.github.com`, `patchwork.kernel.org` and `smtp.gmail.com`
inside the container, with no network and no capabilities. A request the stand-ins do not know is recorded and
fails the comparison.

**The data.** The 24 series whose mails are in our copy of the list archive (it started on 2026-12-03), with their
pull requests and 94 patches, read from patchwork, GitHub and the archive. Addresses are replaced and patch texts
dropped in the copy kept in the repository.

**Six variants of the bot, ten scenarios, 23 runs.** The report
(`contributions/X9-bluez-ci-bot-resend-mail/test/replay/RESULT-20261213-round4.md`), as printed by the run:

```text
bot revisions: original c7d077f185cd8916c908b45100792d80e9c8541e; pull request A: commit 1 d836dfd67923eff083de6e25e0afe848637aacee, all three a33673cb858550089775829978bacf722422b07d; pull request B alone b8c954da2de75ee4fdb758e5a0e953d766fb68ab; A then B 2b96d2c13a70ae2cba3c230a43b0bf3f11403e19

## How to read this

- The data: the 24 series that got the mail in the list archive's window, with their 94 patches.
- **The state of each patch at the time of its mail is reconstructed, not recorded:** a patch that patchwork has
  as accepted today counts as accepted then if its commit's date is earlier than the mail; a superseded one counts
  as superseded then if the same submitter had reposted it before the mail; everything else counts as new.
  By that, 91 patches were new and 3 were not.
- Each pull request is given the age it had when its mail was sent, so its creation time is shifted to today.
  The mails are therefore compared with the real ones after their `Created:` line is replaced.
- "fixed" is pull request A (the decision, the mail, its tests). "sync" is pull request B alone. "both" is A, then B.
  "naive" is the two-line fix of the sync without B's checks of the answer: a control, not a proposal.

## Checks

the environment itself (the original bot must do what the real one did):
  ok   no request the stand-ins did not know, in any of the 23 runs
  ok   no pull request is mailed twice or closed twice, in any run
  ok   original: 24 pull requests closed, 24 mails
  ok   original: 24 of 24 mails equal the real ones (subject, recipients, In-Reply-To, and the text but for its Created: line)
  ok   original: all closed by the cleanup step, no branch deleted
  ok   original: both steps exit 0, and the patchwork step makes no new pull request

pull request A, its first commit alone (the decision):
  ok   a series with nothing pending ([2935]): no mail; closed by the patchwork step, branch deleted
  ok   the other 23: closed by the cleanup step with the original's mail, unchanged

pull request A, all commits (the decision and the mail):
  ok   a series with nothing pending ([2935]): no mail; closed by the patchwork step, branch deleted
  ok   the other 23: each mail lists exactly the patches that count as new, 91 in all
  ok   same subject, recipients, In-Reply-To and References as the original's mail
  ok   no mail says "never applied"
  ok   every pull request is closed by the end of the run
  ok   both steps exit 0 in each of the four runs on this data

pull requests A and B together, the same data:
  ok   the same closures, deletions and mails (text, subject, recipients, thread) as with A alone

patchwork answers 502 for the patches of pull request 2935:
  ok   original: does not read them, sends the false mail as before
  ok   A: no mail, and the cleanup step leaves the pull request
  ok   A: the cleanup step still exits 0, so the patchwork step runs
  ok   A: the patchwork step closes it in the same run (it reads the list of new patches, not this patch)
  ok   A: the other pull requests are handled as usual

patchwork answers 502 for the series of pull request 2926, during the cleanup step only:
  ok   original: closes the pull request without a mail
  ok   A: leaves it open, no mail (patchwork has its patches 3 and 4 as new, so the patchwork step keeps it too)
  ok   A: both steps exit 0
  ok   A: the other pull requests are handled as usual

the same, and a second workflow run without the error:
  ok   A: the first run leaves pull request 2926 open
  ok   A: the second run closes it in the cleanup step and sends its mail, listing its patches 3 and 4
  ok   A: all four steps exit 0

patchwork answers 502 for the series of pull request 2926 in both steps (an error that lasts):
  ok   original: the cleanup step closes pull request 2926 without a mail, and the patchwork step FAILS
  ok   A: the cleanup step leaves pull request 2926 open, sends no mail for it and exits 0
  ok   A: the patchwork step FAILS, as it does without A: it needs that series for its list of new series
  ok   A: so the patchwork step closes nothing in that run, and [2935] stays open until patchwork answers
  ok   A: the other pull requests with pending patches are handled as usual

the series of pull request 2926 is gone from patchwork (404), with its patches:
  ok   original: the cleanup step closes the pull request without a mail
  ok   A: no mail; the cleanup step leaves it, the patchwork step closes it and deletes its branch
  ok   A: both steps exit 0

no patch at all is new in patchwork (only the series with nothing pending, [2935]):
  ok   original: the false mail, closed by the cleanup step; the patchwork step FAILS (the undefined name)
  ok   A alone: no mail; the pull request STAYS OPEN, and the patchwork step fails as before (A's stated limit)
  ok   B alone: the false mail and the closing by the cleanup step, as original; the patchwork step now exits 0; branch left
  ok   A and B: no mail; the patchwork step closes the pull request and deletes its branch; both steps exit 0

no patch at all is new, and the pull request of the applied series is one day old (B's subject, without A):
  ok   original: nothing is closed, and the patchwork step FAILS (the undefined name)
  ok   B alone: no mail; the patchwork step closes the pull request and deletes its branch; both steps exit 0

every pull request one day old, and patchwork answers the list of new patches with 200 and the body {}:
  ok   original: the patchwork step FAILS (the undefined name) and closes nothing
  ok   the two-line fix WITHOUT B's checks: the patchwork step exits 0 after closing all 24 pull requests and deleting their branches, 22 of them series with every patch new
  ok   B: the patchwork step FAILS on the answer and closes nothing

the same, but the answer is 200 and [] although the patches are new (well-formed and wrong):
  ok   B: takes the list at its word and closes all 24 pull requests, deleting their branches. This is the limit B states: no check of the answer's form can see it

## What changes, per pull request (the data of the mails)

| pull request | its patches in patchwork at mail time (reconstructed) | original | A, first commit | A | A and B |
|---|---|---|---|---|---|
| 2926 | 2 accepted, 2 new | "never applied"; closed by cleanup, branch left | "never applied"; closed by cleanup, branch left | pending listed; closed by cleanup, branch left | pending listed; closed by cleanup, branch left |
| 2935 | 1 accepted | "never applied"; closed by cleanup, branch left | no mail; closed by patchwork, branch deleted | no mail; closed by patchwork, branch deleted | no mail; closed by patchwork, branch deleted |
| the other 22 | all new | "never applied"; closed by cleanup, branch left | "never applied"; closed by cleanup, branch left | pending listed; closed by cleanup, branch left | pending listed; closed by cleanup, branch left |

## When no patch at all is new

| | original | A alone | B alone | A and B |
|---|---|---|---|---|
| pull request 2935 | "never applied"; closed by cleanup, branch left | no mail; closed by nobody, branch left | "never applied"; closed by cleanup, branch left | no mail; closed by patchwork, branch deleted |
| the patchwork step | FAILS | FAILS | exits 0 | exits 0 |

The mail of pull request A for pull request 2926, whose four changes are in the tree while patchwork has two patches of this version as new:

    This is an automated email and please do not reply to this email.
    
    Dear Submitter,
    
    This series was picked up by the CI more than 2 weeks ago and the pull
    request created for it was still open.
    
       Series:       [BlueZ,v4,1/4] shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
       Pull Request: https://github.com/bluez/bluez/pull/2926
       Created:      2026-11-28 01:23:00+00:00
    
    When the CI checked, patchwork listed the following as new:
    
       [BlueZ,v4,3/4] bap: Don't leak the io of a PA sync that failed
       [BlueZ,v4,4/4] bap: Close a pending PA or BIG sync when a sink session ends
    
    The pull request has been closed and the CI takes no further action on
    this series.
    
    If any of the above has not been applied and should still be considered,
    it must be resent to the Linux Bluetooth mailing list
    (linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
    
    ---
    Regards,
    Linux Bluetooth

The mail of pull request A for pull request 2847, a series of one patch:

    This is an automated email and please do not reply to this email.
    
    Dear Submitter,
    
    This series was picked up by the CI more than 2 weeks ago and the pull
    request created for it was still open.
    
       Series:       [BlueZ] shared/ad: Return NULL instead of false in bt_ad_has_data
       Pull Request: https://github.com/bluez/bluez/pull/2847
       Created:      2026-11-27 20:25:12+00:00
    
    When the CI checked, patchwork listed the following as new:
    
       [BlueZ] shared/ad: Return NULL instead of false in bt_ad_has_data
    
    The pull request has been closed and the CI takes no further action on
    this series.
    
    If any of the above has not been applied and should still be considered,
    it must be resent to the Linux Bluetooth mailing list
    (linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
    
    ---
    Regards,
    Linux Bluetooth

ALL CHECKS PASS
```

## 6. How many mails were wrong

`contributions/X9-bluez-ci-bot-resend-mail/test/tree-comparison-20261213.md` has the method and the tables.

| pull request | its mail (UTC) | what was public in the tree before it |
|---|---|---|
| 2935 | 12-12 08:23 | its one patch; patchwork had reported it as applied the day before |
| 2926 | 12-11 01:16 | all four changes; public no later than 11-26 04:31. Patchwork matched version 3 and found no commit for version 4's patches 3 and 4, where a comment is laid out differently |
| 2872 | 12-07 23:22 | its one patch, identical changes; public no later than 11-25 22:47 |
| 2851 | 12-04 23:19 | its one patch, identical changes; public no later than 12-04 16:16 |
| 2856 | 12-05 21:32 | its one patch, identical changes; public no later than 12-04 16:16 |
| 2930 | 12-11 16:30 | six of its seven patches, identical changes; public no later than 12-04 16:16 |
| 2925 | 12-11 01:16 | its one patch with one line different (`strcmp` in the patch, `strcasecmp` in the commit); public no later than 12-02 17:07 |

- **At least seven of 24.** "Public no later than" is the creation time of a later pull request of the CI whose
  recorded base already contains the commit. Changes are compared as added and removed lines with their sign, file
  and count.
- **Only 2935 had no patch listed as new.** So A's first commit alone would have stopped one of the seven; the
  other six need its second commit.
- **Why patchwork still had them as new** is established only for 2926. For the nine patches with identical
  changes there is an observation: they were mailed with 8 lines of context where the commits show git's default
  of 3, so the diff text of the mail is not that of the commit. Whether that is the reason was not tested.
- **A floor, not a count.** For 75 of the 91 patches that counted as new, no commit of the same subject is in
  either tree, which does not show they are not applied. The weeks before 2026-12-03 are not surveyed.

## 7. Pull request B: the owner's decision

Round 3 gave four answers to "what should B be":

| Option | For | Against |
|---|---|---|
| **Do not send B now; offer it in A's text** (reviewer 6) | The defect is a state nobody has observed: both lines date from the script's first commit in 2022 (`5d98abf`), and this project always has new patches. Its commit 3 is the only change here that closes pull requests for good on one answer. A maintainer's first question would be "has this ever happened?" | The sync step does fail in that state, and A leaves a pull request open in it |
| **Send B as it is now** (reviewer 1, with the id check that is now in) | It is the fix as described; the trust in an empty list is the trust the cleanup already puts in a short one, and the text says so | One wrong empty answer closes everything; three reviewers want more before commit 3 |
| **Confirm each closure first** by reading that series' patches (reviewers 2 and 7 for every closure, 8 for the empty case) | Absence from a list would no longer be enough to close for good; it also covers a list that is too short | More code and requests; it needs a rule for a series that is gone (404) and for a failed read; it changes the existing cleanup, which nobody reported as broken |
| **Cut B to its first two commits** (a fallback of reviewers 2, 7, 8) | No crash, stricter reading of answers, no new closing | The step then passes and still closes nothing (reviewer 1) |

At present A's text offers the fix and B is not sent, which is the first option. Nothing in A depends on it.

## 8. Questions

1. **A: is anything left that would stop you from submitting it?** A verdict, and any correction.
2. **A, the mail composed before the close.** Is there still an answer of patchwork after which A closes without
   a mail or mails falsely, other than a mail that fails to send? Is anything now refused that patchwork really
   sends (the id checks, the padded state, the mail's fields)?
3. **A's pull request text** (section 10): would a maintainer send anything back?
4. **B's corrections:** are the id checks right, and is every statement about what B does not solve true?
5. **Section 6:** is "at least seven … public in the tree before the mail" fair as stated? Is the observation
   about the context lines worded without claiming a cause?
6. **Section 7:** a reason for or against an option that is not in the table yet.
7. **Research for the owner's decision on B** (section 7). Which of the four options do you recommend, and why?
   Evidence that would help, from sources you can check yourself: whether the state B repairs (no new patch in the
   project, so that the sync step fails) has ever occurred, for example in the public logs of `bluez/bluez`'s and
   `bluez/bluetooth-next`'s Sync workflow runs; how often a list of patchwork can be wrong or incomplete (an empty
   or short answer, a page not followed); how this maintainer has handled reconciliation, closing and dry runs in
   this repository's history (`f102fd6` is one example); and how similar bots that mirror patchwork to GitHub decide
   to close a pull request.
8. **Research for the owner's decision on scope:** two pull requests or one, and in which order. Round 3 was
   unanimous for two, A first; the owner has not decided yet. What in this repository's and this maintainer's
   practice, or in the risks of each patch set as they stand now, supports or weakens that? If B is not sent now,
   is offering it in A's text the right way to tell the maintainer about the defect, or would an issue, or nothing,
   be better?

For 7 and 8, please say what you checked yourself and what you infer, and where you could not find out. The
decisions stay with the owner; your research is what he will decide on.

## 9. The commits in full

### Pull request A (`cleanup-pr-check-patch-state`)

#### A, commit 1

```diff
cleanup_pr: check the patch state before closing a series PR

A pull request created from a patchwork series is closed once it is older
than 2 weeks, and the submitter is told that the series was never applied
and must be resent. Only the age is checked, so this is also sent for a
series that has been applied (UTC):

  2026-12-11 16:29  Sync workflow run starts
  2026-12-11 16:40  patchwork reports the patch as applied (766f9ec42a39)
  2026-12-12 08:22  next Sync workflow run starts
  2026-12-12 08:23  #2935 closed, "the series was never applied to the tree"

The cleanup of sync_patchwork closes the pull request of a series that
has no new patch anymore and deletes its branch, but sync_patchwork runs
after cleanup_pr. If the state changes between two runs and the pull
request crosses the age limit meanwhile, cleanup_pr handles it first, and
the branch is left behind as well. The runs are scheduled every 5 minutes
but these two were nearly 16 hours apart.

Read the state of the patches first, with the condition sync_patchwork
uses to pick the series: new and not archived. If no patch meets it, send
no mail about the age and leave the pull request to the cleanup of
sync_patchwork.

If the series or a patch cannot be read, or the answer is not what
patchwork sends for them or is about another series or patch, leave the
pull request alone in this run: such an answer says nothing about the
series. This changes the case of a series that cannot be read, whose pull
request was closed without a mail.

sync_patchwork doesn't get to its cleanup when no patch at all is new in
the project, so in that case the pull request stays open until one is.
That is not changed here.

Link: https://github.com/bluez/bluez/pull/2935


diff --git a/cleanup_pr.py b/cleanup_pr.py
index b38a4d2..2bae626 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -175,23 +175,60 @@ def get_archive_receivers(submitter=None):
 def get_series(pw_sid):
     """
     Get the patchwork series for the given series id. Returns None if the
-    series cannot be retrieved.
+    series cannot be retrieved or the answer is not that series.
     """
     if not pw or not pw_sid:
         return None
 
     try:
         series = pw.get_series(pw_sid)
+        if not isinstance(series, dict) or \
+           not isinstance(series.get('patches', None), list) or \
+           type(series.get('id', None)) is not int or \
+           series['id'] != int(pw_sid):
+            raise ValueError("not that series")
     except Exception as e:
         log_error(f"Failed to get the series {pw_sid} from patchwork: {e}")
         return None
 
-    if not series or not series.get('patches', None):
+    if not series['patches']:
         log_error(f"No patch found in the series {pw_sid}")
         return None
 
     return series
 
+def get_pending_patches(series):
+    """
+    Get the patches of the series that sync_patchwork still takes as new:
+    in the state 'new' and not archived. Returns their entries in the
+    series, or None if the state of any patch cannot be determined.
+
+    The patches listed in the series don't include the state, so each of
+    them has to be read. 'new' is the slug of the state that sync_patchwork
+    asks patchwork for by its id, 1.
+    """
+    pending = []
+    patch_id = None
+
+    try:
+        for entry in series['patches']:
+            patch_id = entry['id']
+            patch = pw.get_patch(patch_id)
+            if type(patch['id']) is not int or patch['id'] != patch_id:
+                raise ValueError(f"answer for the patch {patch['id']!r}")
+            state = patch['state']
+            archived = patch['archived']
+            if not isinstance(state, str) or not state or \
+               state != state.strip() or not isinstance(archived, bool):
+                raise ValueError(f"state {state!r}, archived {archived!r}")
+            if state == 'new' and not archived:
+                pending.append(entry)
+    except Exception as e:
+        log_error(f"Failed to read the patch {patch_id}: {e}")
+        return None
+
+    return pending
+
 def compose_archive_email(pr, series):
     """
     Compose the archive notification email. If the PR was created from a
@@ -345,16 +382,25 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
     # the mailing list. Only close them once they get too old.
     if pw_sid:
         if days_created > 14:
-            log_debug("PR from patchwork series is more than 2 weeks. Closing")
+            log_debug("PR from patchwork series is more than 2 weeks")
             series = get_series(pw_sid)
+            pending = get_pending_patches(series) if series else None
+            if pending is None:
+                # A failed or a malformed answer says nothing about the
+                # series: don't close its PR and don't tell anything to
+                # the submitter.
+                log_error(f"Unknown state of SID {pw_sid}. "
+                          "Retry on the next run")
+                return
+            if not pending:
+                # No patch meets the condition sync_patchwork picks the
+                # series by. Send no mail about the age: the cleanup of
+                # sync_patchwork closes such a PR and deletes its branch.
+                log_info(f"No pending patch in SID {pw_sid}. Skip PR")
+                return
+            log_debug("Closing PR")
             pr_close(gh, pr)
-            if series:
-                send_archive_email(pr, series)
-            else:
-                # Without the series there is no message to reply to and
-                # the generic notification doesn't apply to a PR created
-                # by the CI itself.
-                log_error(f"No series for SID {pw_sid}. Skip sending email")
+            send_archive_email(pr, series)
         return
 
     if days_created < 7:
```

#### A, commit 2

```diff
cleanup_pr: report the patches that patchwork has as new

The mail sent when the pull request of a series is closed says that the
series was never applied to the tree. The CI doesn't know that: it knows
that its pull request is old and what patchwork says about the patches.
And a patch that is new in patchwork can be in the tree.

  https://github.com/bluez/bluez/pull/2926

is v4 of a series whose 4 changes are in bluez.git, in commits dated
2026-11-25:

  9de52c6b51c4 shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
  b0ffc6b9241f unit/test-bap: Check that a broadcast sink PAC can be removed
  2d690b7b42ed bap: Don't leak the io of a PA sync that failed
  79162c108911 bap: Close a pending PA or BIG sync when a sink session ends

Patchwork matched the 4 commits to the patches of v3. For v4 it found no
matching commit for 3/4 and 4/4, where a comment is laid out differently,
so those stayed new, and on 2026-12-11 the mail about v4 said that the
series was never applied.

List the patches that patchwork had as new when the CI looked, and ask to
resend what has not been applied.

Take the names from the series, and compose the mail before the pull
request is closed. If what patchwork sent is not enough for it (a pending
patch without a name, a series without the message id of its first patch
or without its submitter), the pull request is left alone in this run
instead of being closed without its mail. A series whose name is null
gets the name of its first patch, as in sync_patchwork. Without an email
configuration no mail is composed, and the pull request is closed as
before.


diff --git a/cleanup_pr.py b/cleanup_pr.py
index 2bae626..2f24e2c 100755
--- a/cleanup_pr.py
+++ b/cleanup_pr.py
@@ -136,19 +136,22 @@ ARCHIVE_SERIES_EMAIL_MESSAGE = '''This is an automated email and please do not r
 Dear Submitter,
 
 This series was picked up by the CI more than 2 weeks ago and the pull
-request created for it is still open, which means the series was never
-applied to the tree.
+request created for it was still open.
 
    Series:       {title}
    Pull Request: {url}
    Created:      {created_at}
 
-The pull request has been closed and no further action is taken on this
-series.
+When the CI checked, patchwork listed the following as new:
 
-If the change should still be considered, it must be resent to the Linux
-Bluetooth mailing list (linux-bluetooth@vger.kernel.org) so that it is
-picked up again.
+{pending}
+
+The pull request has been closed and the CI takes no further action on
+this series.
+
+If any of the above has not been applied and should still be considered,
+it must be resent to the Linux Bluetooth mailing list
+(linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
 
 ---
 Regards,
@@ -222,6 +225,11 @@ def get_pending_patches(series):
                state != state.strip() or not isinstance(archived, bool):
                 raise ValueError(f"state {state!r}, archived {archived!r}")
             if state == 'new' and not archived:
+                # The name goes into the mail: check it before the PR is
+                # closed, not after
+                name = entry['name']
+                if not isinstance(name, str) or not name.strip():
+                    raise ValueError(f"name {name!r}")
                 pending.append(entry)
     except Exception as e:
         log_error(f"Failed to read the patch {patch_id}: {e}")
@@ -229,25 +237,44 @@ def get_pending_patches(series):
 
     return pending
 
-def compose_archive_email(pr, series):
+def compose_archive_email(pr, series=None, pending=None):
     """
     Compose the archive notification email. If the PR was created from a
     patchwork series, the email is sent as a reply to the first patch of
-    the series so that it lands in the original thread.
+    the series so that it lands in the original thread, and it lists the
+    pending patches of the series, which are required in that case.
+    Raises if what patchwork sent for the series is not enough for it.
     """
     headers = {}
 
     if series:
+        if not pending:
+            raise ValueError("No pending patch to notify about")
+
         patch_1 = series['patches'][0]
+        # The name of a series can be null: use the one of its first
+        # patch then, as sync_patchwork does
+        title = series['name']
+        if title is None:
+            title = patch_1['name']
+        msgid = patch_1['msgid']
+        submitter = series['submitter']['email']
+        for what, value in (('name', title), ('msgid', msgid)):
+            if not isinstance(value, str) or not value.strip():
+                raise ValueError(f"{what} {value!r}")
+        if submitter is not None and not isinstance(submitter, str):
+            raise ValueError(f"submitter {submitter!r}")
+
         # Reply to the original submission instead of starting a new thread
-        headers['In-Reply-To'] = patch_1['msgid']
-        headers['References'] = patch_1['msgid']
+        headers['In-Reply-To'] = msgid
+        headers['References'] = msgid
 
-        subject = f"RE: {series['name']}"
-        body = ARCHIVE_SERIES_EMAIL_MESSAGE.format(title=series['name'],
+        subject = f"RE: {title}"
+        names = "\n".join(f"   {patch['name']}" for patch in pending)
+        body = ARCHIVE_SERIES_EMAIL_MESSAGE.format(title=title,
                                                    url=pr.html_url,
-                                                   created_at=pr.created_at)
-        submitter = series['submitter']['email']
+                                                   created_at=pr.created_at,
+                                                   pending=names)
     else:
         subject = ARCHIVE_EMAIL_SUBJECT.format(number=pr.number,
                                                title=pr.title)
@@ -264,7 +291,7 @@ def compose_archive_email(pr, series):
 
     return subject, body, headers, submitter
 
-def send_archive_email(pr, series=None):
+def send_archive_email(pr, series=None, pending=None):
     """
     Send an email notification when the PR is archived(closed)
     """
@@ -272,7 +299,8 @@ def send_archive_email(pr, series=None):
         log_debug("No email configuration. Skip sending email")
         return
 
-    subject, body, headers, submitter = compose_archive_email(pr, series)
+    subject, body, headers, submitter = compose_archive_email(pr, series,
+                                                              pending)
 
     receivers = get_archive_receivers(submitter)
     if not receivers:
@@ -398,9 +426,18 @@ def update_pull_request(gh, pr, days_created, magic_line, pw_sid=None):
                 # sync_patchwork closes such a PR and deletes its branch.
                 log_info(f"No pending patch in SID {pw_sid}. Skip PR")
                 return
+            # Compose the mail before the PR is closed: if what patchwork
+            # sent is not enough for it, the PR would be closed without it
+            if email_config:
+                try:
+                    compose_archive_email(pr, series, pending)
+                except Exception as e:
+                    log_error(f"Failed to compose the mail for SID {pw_sid}: "
+                              f"{e}. Retry on the next run")
+                    return
             log_debug("Closing PR")
             pr_close(gh, pr)
-            send_archive_email(pr, series)
+            send_archive_email(pr, series, pending)
         return
 
     if days_created < 7:
```

#### A, commit 3

```diff
tests: add tests for cleanup_pr

Run manage_pr() with fake GitHub, Patchwork and email objects and check
which pull requests are closed and which emails are sent, to whom and in
reply to what: for series with no, some and all patches pending, for
failed and malformed answers of patchwork about a series or one of its
patches, and for the pull requests that are not created from a series.

No network and no token is needed, only what the scripts import (PyGithub
and requests):

  python3 -m unittest discover -s tests


diff --git a/README.md b/README.md
index a693abc..303d049 100644
--- a/README.md
+++ b/README.md
@@ -13,3 +13,15 @@ To run kernel CI locally for eg. PR 707, do:
     export IMG=$(docker build -q .)
     docker run --device /dev/kvm --volume $PWD/work:/work/base:O $IMG localci kernel bluez/bluetooth-next 707
     docker run --device /dev/kvm --volume $PWD/work:/work/base:O $IMG localci user bluez/bluez 2491
+
+## Tests
+
+The tests of the scripts use fake GitHub, Patchwork and email objects. They
+need no network and no token, only the Python packages the scripts import
+(PyGithub and requests):
+
+    python3 -m unittest discover -s tests
+
+or in the CI image:
+
+    docker run --rm --volume $PWD:/src:ro --workdir /src --entrypoint python3 $IMG -m unittest discover -s tests
diff --git a/tests/test_cleanup_pr.py b/tests/test_cleanup_pr.py
new file mode 100644
index 0000000..238f40a
--- /dev/null
+++ b/tests/test_cleanup_pr.py
@@ -0,0 +1,471 @@
+#!/usr/bin/env python3
+"""Tests for cleanup_pr.py with fake GitHub, Patchwork and email objects.
+
+They need no network and no token:
+
+    python3 -m unittest discover -s tests
+"""
+import os
+import sys
+import unittest
+from datetime import datetime, timedelta, timezone
+from types import SimpleNamespace
+from unittest import mock
+
+sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
+
+import cleanup_pr  # noqa: E402
+
+# The text of the mail, written out here on purpose: a change of the wording
+# in cleanup_pr.py has to be made here as well.
+SERIES_MAIL = '''This is an automated email and please do not reply to this email.
+
+Dear Submitter,
+
+This series was picked up by the CI more than 2 weeks ago and the pull
+request created for it was still open.
+
+   Series:       {title}
+   Pull Request: {url}
+   Created:      {created_at}
+
+When the CI checked, patchwork listed the following as new:
+
+{pending}
+
+The pull request has been closed and the CI takes no further action on
+this series.
+
+If any of the above has not been applied and should still be considered,
+it must be resent to the Linux Bluetooth mailing list
+(linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
+
+---
+Regards,
+Linux Bluetooth
+'''
+
+MISSING = object()
+SID = "1223785"
+EMAIL_CONFIG = {"default-to": "list@example.com"}
+
+
+def changed(obj, changes):
+    """A copy of the dict with the fields replaced, or removed (MISSING)."""
+    obj = dict(obj)
+    for field, value in changes.items():
+        if value is MISSING:
+            obj.pop(field, None)
+        else:
+            obj[field] = value
+    return obj
+
+
+class FakePatchwork:
+    """Like Patchwork: the series lists its patches without their state.
+
+    states      the state of each patch of a series, by series id; the
+                series not named have default
+    archived    the ids of the archived patches
+    series      series id -> what get_series() returns instead, or the
+                exception it raises
+    fields      series id -> fields of the series to replace, or to remove
+                (MISSING)
+    entries     patch id -> fields of the patch's entry in the series to
+                replace, or to remove (MISSING)
+    patches     patch id -> what get_patch() returns instead, or the
+                exception it raises. A dict without an id gets the id that
+                was asked for: only a test of the id itself has a wrong one
+
+    The patches of the series named in states are numbered from 101, 201,
+    etc. in the order of the dict; those of the others from 1.
+    """
+
+    def __init__(self, default=("new",), states=None, archived=(),
+                 series=None, fields=None, entries=None, patches=None):
+        self.default = list(default)
+        self.states = states or {}
+        self.archived = archived
+        self.series = series or {}
+        self.fields = fields or {}
+        self.entries = entries or {}
+        self.patches = patches or {}
+        self.state_of = {}
+        self.requests = []
+
+    def get_series(self, sid):
+        self.requests.append(("series", sid))
+        if sid in self.series:
+            reply = self.series[sid]
+            if isinstance(reply, Exception):
+                raise reply
+            return reply
+        base = 0
+        if sid in self.states:
+            base = 100 * (list(self.states).index(sid) + 1)
+        states = self.states.get(sid, self.default)
+        entries = []
+        for i, state in enumerate(states, base + 1):
+            self.state_of[i] = state
+            entry = {"id": i, "msgid": f"<{i}@example.com>",
+                     "name": f"patch {i}"}
+            entries.append(changed(entry, self.entries.get(i, {})))
+        series = {
+            "id": int(sid),
+            "name": "[BlueZ,1/%d] the series" % len(states),
+            "submitter": {"email": "submitter@example.com"},
+            "patches": entries,
+        }
+        return changed(series, self.fields.get(sid, {}))
+
+    def get_patch(self, pid):
+        self.requests.append(("patch", pid))
+        if pid in self.patches:
+            reply = self.patches[pid]
+            if isinstance(reply, Exception):
+                raise reply
+            if isinstance(reply, dict) and "id" not in reply:
+                reply = {"id": pid, **reply}
+            return reply
+        # The name is not the one of the series on purpose: the mail has
+        # to take it from the series
+        return {"id": pid, "name": f"reply {pid}",
+                "state": self.state_of[pid],
+                "archived": pid in self.archived}
+
+
+class FakeGithub:
+    def __init__(self, prs):
+        self.prs = prs
+        self.closed = []
+        self.comments = []
+
+    def get_prs(self, force=False):
+        prs = type("Paginated", (list,), {})(self.prs)
+        prs.totalCount = len(self.prs)
+        return prs
+
+    def pr_get_issue_comments(self, pr):
+        return SimpleNamespace(totalCount=0, reversed=[])
+
+    def pr_post_comment(self, pr, comment):
+        self.comments.append((pr.number, comment))
+
+    def pr_close(self, pr):
+        self.closed.append(pr.number)
+
+
+def make_pr(days, sid=SID, number=2935):
+    prefix = f"[PW_SID:{sid}] " if sid else ""
+    created = datetime.now(timezone.utc) - timedelta(days=days, hours=1)
+    return SimpleNamespace(number=number, title=prefix + "the series",
+                           html_url=f"https://example.com/pull/{number}",
+                           user=SimpleNamespace(login="someone"),
+                           created_at=created)
+
+
+def patch(state="new", archived=False, **more):
+    return {"name": "reply", "state": state, "archived": archived, **more}
+
+
+class CleanupTest(unittest.TestCase):
+
+    def run_cleanup(self, pw, *prs, email_config=EMAIL_CONFIG,
+                    dry_run=False):
+        """Run the cleanup over the pull requests. Returns the fake GitHub
+        and the emails sent. The run has to end without an error."""
+        sent = []
+
+        class FakeEmail:
+            def __init__(self, token=None, config=None):
+                pass
+
+            def set_receivers(self, receivers):
+                self.receivers = receivers
+
+            def compose(self, subject, body, headers):
+                self.mail = SimpleNamespace(subject=subject, body=body,
+                                            headers=headers,
+                                            receivers=self.receivers)
+
+            def send(self):
+                sent.append(self.mail)
+
+        gh = FakeGithub(prs)
+        with mock.patch.multiple(
+                cleanup_pr, pw=pw, dry_run=dry_run, email_token="token",
+                email_config=email_config, EmailTool=FakeEmail):
+            try:
+                cleanup_pr.manage_pr(gh)
+            except SystemExit as e:
+                self.assertIn(e.code, (None, 0))
+        return gh, sent
+
+    def assertLeftAlone(self, pw, *prs, **how):
+        gh, sent = self.run_cleanup(pw, *prs, **how)
+        self.assertEqual((gh.closed, sent, gh.comments), ([], [], []))
+
+    def listed(self, mail):
+        """The lines between "... as new:" and the next empty line."""
+        lines = mail.body.splitlines()
+        start = next(n for n, line in enumerate(lines)
+                     if line.endswith("as new:"))
+        self.assertEqual(lines[start + 1], "")
+        block = []
+        for line in lines[start + 2:]:
+            if not line:
+                break
+            block.append(line)
+        return block
+
+    # A series with no pending patch is left to sync_patchwork
+
+    def test_applied_series(self):
+        self.assertLeftAlone(FakePatchwork(["accepted"]), make_pr(15))
+
+    def test_applied_series_of_several_patches(self):
+        self.assertLeftAlone(FakePatchwork(["accepted", "accepted"]),
+                             make_pr(15))
+
+    def test_superseded_series(self):
+        self.assertLeftAlone(FakePatchwork(["superseded", "superseded"]),
+                             make_pr(15))
+
+    def test_series_in_other_states(self):
+        self.assertLeftAlone(
+            FakePatchwork(["under-review", "changes-requested", "rejected"]),
+            make_pr(15))
+
+    def test_archived_new_patch_is_not_pending(self):
+        self.assertLeftAlone(FakePatchwork(["new"], archived=(1,)),
+                             make_pr(15))
+
+    def test_applied_series_does_not_stop_the_others(self):
+        pw = FakePatchwork(states={"1": ["accepted"], "2": ["new"]})
+        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    # An unknown state waits for the next run
+
+    def test_no_patchwork(self):
+        self.assertLeftAlone(None, make_pr(15))
+
+    def test_series_cannot_be_read(self):
+        pw = FakePatchwork(series={SID: RuntimeError("GET 502")})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_answer_is_not_a_series(self):
+        for reply in (None, [], "", "Bad Gateway", 0, {}, {"name": "x"},
+                      {"patches": None}, {"patches": {}}, {"patches": "x"},
+                      {"id": int(SID), "patches": None},
+                      {"id": int(SID), "patches": []},
+                      {"id": int(SID), "patches": [None]},
+                      {"id": int(SID), "patches": [{}]},
+                      {"id": int(SID), "patches": ["x"]}):
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(series={SID: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_answer_for_another_series(self):
+        for sid in (MISSING, None, 99, SID, float(SID), True):
+            with self.subTest(id=sid):
+                pw = FakePatchwork(["new"], fields={SID: {"id": sid}})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_patch_cannot_be_read(self):
+        pw = FakePatchwork(["new"], patches={1: RuntimeError("GET 502")})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    # One readable pending patch is not enough: as long as the state of
+    # any patch of the series is unknown, nothing is closed and nothing is
+    # sent. The unreadable patch is tried before and after a pending one.
+    BAD_PATCHES = (
+        RuntimeError("GET 502"), None, [], "", "new",
+        {"archived": False},                            # no state
+        {"state": "new"},                               # no archived
+        patch(state=None), patch(state=""), patch(state=" "),
+        patch(state=" new"), patch(state="new\n"),
+        patch(state=1), patch(state=["new"]), patch(state=True),
+        patch(archived=None), patch(archived="false"), patch(archived=0),
+        patch(archived=1),
+        # the answer is about another patch, or about none
+        patch(id=99), patch(id="2"), patch(id=None), patch(id=2.5),
+    )
+
+    def test_unreadable_patch_after_a_pending_one(self):
+        for reply in self.BAD_PATCHES:
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(["new", "new"], patches={2: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+                self.assertIn(("patch", 1), pw.requests)
+
+    def test_unreadable_patch_before_a_pending_one(self):
+        for reply in self.BAD_PATCHES:
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(["new", "new"], patches={1: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_unreadable_patch_in_an_applied_series(self):
+        # Left alone whether the patch counts as unknown or as not
+        # pending: what this shows is that it does not count as pending
+        for reply in self.BAD_PATCHES:
+            with self.subTest(reply=reply):
+                pw = FakePatchwork(["accepted", "accepted"],
+                                   patches={2: reply})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_answer_with_the_id_as_a_boolean(self):
+        # True == 1 in Python
+        pw = FakePatchwork(["new", "new"], patches={1: patch(id=True)})
+        self.assertLeftAlone(pw, make_pr(15))
+
+    def test_entry_without_a_usable_id(self):
+        for pid in (MISSING, None, "2", 2.0, True):
+            with self.subTest(id=pid):
+                pw = FakePatchwork(["new", "new"],
+                                   entries={2: {"id": pid}})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_pending_patch_without_a_name(self):
+        for name in (MISSING, None, "", "  ", 7, ["patch"]):
+            with self.subTest(name=name):
+                pw = FakePatchwork(["new", "new"],
+                                   entries={2: {"name": name}})
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_name_of_a_patch_that_is_not_pending_is_not_needed(self):
+        pw = FakePatchwork(["accepted", "new"], entries={1: {"name": 7}})
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(self.listed(sent[0]), ["   patch 2"])
+
+    # What the mail needs is checked before the pull request is closed.
+    # Patch 1 is applied here: its msgid is needed all the same.
+
+    def test_series_without_what_the_mail_needs(self):
+        for fields, entries in (
+                ({"name": MISSING}, {}), ({"name": ""}, {}),
+                ({"name": 7}, {}), ({"name": ["x"]}, {}),
+                ({"submitter": MISSING}, {}), ({"submitter": None}, {}),
+                ({"submitter": "someone"}, {}), ({"submitter": {}}, {}),
+                ({"submitter": {"email": 7}}, {}),
+                ({"submitter": {"email": ["a@example.com"]}}, {}),
+                ({}, {1: {"msgid": MISSING}}), ({}, {1: {"msgid": None}}),
+                ({}, {1: {"msgid": ""}}), ({}, {1: {"msgid": 7}}),
+                ({"name": None}, {1: {"name": MISSING}}),
+                ({"name": None}, {1: {"name": ""}})):
+            with self.subTest(fields=fields, entries=entries):
+                pw = FakePatchwork(["accepted", "new"],
+                                   fields={SID: fields}, entries=entries)
+                self.assertLeftAlone(pw, make_pr(15))
+
+    def test_series_without_a_name_gets_the_one_of_its_first_patch(self):
+        pw = FakePatchwork(["accepted", "new"], fields={SID: {"name": None}})
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(sent[0].subject, "RE: patch 1")
+        self.assertIn("   Series:       patch 1\n", sent[0].body)
+
+    def test_submitter_without_an_address_gets_no_copy(self):
+        pw = FakePatchwork(["new"],
+                           fields={SID: {"submitter": {"email": None}}})
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(sent[0].receivers, ["list@example.com"])
+
+    def test_without_an_email_configuration_the_mail_is_not_needed(self):
+        pw = FakePatchwork(["new"], entries={1: {"msgid": MISSING}})
+        gh, sent = self.run_cleanup(pw, make_pr(15), email_config=None)
+        self.assertEqual((gh.closed, sent), ([2935], []))
+
+    def test_dry_run(self):
+        self.assertLeftAlone(FakePatchwork(["new"]), make_pr(15),
+                             dry_run=True)
+
+    def test_unknown_state_does_not_stop_the_others(self):
+        pw = FakePatchwork(states={"1": ["new"], "2": ["new"]},
+                           patches={101: RuntimeError("GET 502")})
+        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    def test_unreadable_series_does_not_stop_the_others(self):
+        pw = FakePatchwork(states={"2": ["new"]}, series={"1": []})
+        gh, sent = self.run_cleanup(pw, make_pr(15, "1", 1),
+                                    make_pr(15, "2", 2))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(len(sent), 1)
+
+    # Pending patches: the pull request is closed and they are listed
+
+    def assertSeriesMail(self, mail, pr, title, pending):
+        self.assertEqual(mail.body, SERIES_MAIL.format(
+            title=title, url=pr.html_url, created_at=pr.created_at,
+            pending=pending))
+        self.assertEqual(mail.subject, "RE: " + title)
+        self.assertEqual(mail.headers["In-Reply-To"], "<1@example.com>")
+        self.assertEqual(mail.headers["References"], "<1@example.com>")
+        self.assertEqual(mail.headers["Reply-To"], "list@example.com")
+        self.assertEqual(mail.receivers,
+                         ["list@example.com", "submitter@example.com"])
+
+    def test_pending_series(self):
+        pr = make_pr(15)
+        gh, sent = self.run_cleanup(FakePatchwork(["new", "new"]), pr)
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertSeriesMail(sent[0], pr, "[BlueZ,1/2] the series",
+                              "   patch 1\n   patch 2")
+
+    def test_pending_series_of_one_patch(self):
+        pr = make_pr(15)
+        gh, sent = self.run_cleanup(FakePatchwork(["new"]), pr)
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertSeriesMail(sent[0], pr, "[BlueZ,1/1] the series",
+                              "   patch 1")
+
+    def assertListsOnly(self, pw, pending):
+        gh, sent = self.run_cleanup(pw, make_pr(15))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertEqual(self.listed(sent[0]), pending)
+        self.assertNotIn("never", sent[0].body)
+        # In the thread of the series, also when patch 1 is not pending
+        self.assertEqual(sent[0].headers["In-Reply-To"], "<1@example.com>")
+
+    def test_series_with_some_patches_pending(self):
+        self.assertListsOnly(
+            FakePatchwork(["accepted", "accepted", "new", "new"]),
+            ["   patch 3", "   patch 4"])
+
+    def test_partly_rejected_series(self):
+        self.assertListsOnly(FakePatchwork(["rejected", "new"]),
+                             ["   patch 2"])
+
+    def test_partly_archived_series(self):
+        self.assertListsOnly(FakePatchwork(["new", "new"], archived=(1,)),
+                             ["   patch 2"])
+
+    # Not concerned
+
+    def test_young_series_is_left_alone(self):
+        pw = FakePatchwork(["new"])
+        self.assertLeftAlone(pw, make_pr(14))
+        self.assertEqual(pw.requests, [])
+
+    def test_github_pull_request_is_closed_with_its_mail(self):
+        pw = FakePatchwork(["new"])
+        gh, sent = self.run_cleanup(pw, make_pr(15, sid=None))
+        self.assertEqual(gh.closed, [2935])
+        self.assertEqual(len(sent), 1)
+        self.assertEqual(len(gh.comments), 1)
+        self.assertIn("Pull Request #2935 was closed", sent[0].subject)
+        self.assertEqual(pw.requests, [])
+
+
+if __name__ == "__main__":
+    unittest.main(verbosity=2)
```

### Pull request B (`sync-empty-new-series`), held

#### B, commit 1

```diff
patchwork: don't take a malformed answer for fewer series

get_all() iterates over whatever a page decodes to. An answer that is not
a list is then not noticed: an object like {} or {"detail": "..."} gives
no items or its keys, an empty string gives no items.

get_series_by_state() skips a patch that has no 'series' field, although
patchwork always sends that list, empty for a patch that is in no series.
It doesn't check the id of a series either, in the patch or in what
get_series() returns for it, while sync_patchwork compares that id as a
number. The series of such a patch, a series whose id comes as a string
or a series answered with another one is then missing from the result.

cleanup_pullrequest() in sync_patchwork closes the pull request of every
series that is not in the result of get_series_by_state() and deletes its
branch, and a closed pull request is not created again. So an answer that
cannot be read must not read as "no series" or as "fewer series". Raise
instead: that ends the run with an error and closes nothing.

This cannot tell a well-formed list that is too short from a true one.


diff --git a/libs/patchwork.py b/libs/patchwork.py
index 6aeb3c8..dd5d48b 100755
--- a/libs/patchwork.py
+++ b/libs/patchwork.py
@@ -78,7 +78,12 @@ class Patchwork():
 
         response = self._get(f'{type}/?{params}')
         while response:
-            for entry in response.json():
+            # A page that is not a list is not an answer. Taken as it
+            # comes, it gives no items at all or the keys of an object.
+            page = response.json()
+            if not isinstance(page, list):
+                raise ValueError(f"PW GET {type}: the answer is not a list")
+            for entry in page:
                 items.append(entry)
 
             if 'Link' not in response.headers:
@@ -148,15 +153,33 @@ class Patchwork():
             return series
 
         for patch in patches:
-            # Skip if patch has no series
-            if 'series' not in patch:
-                continue
+            # A patch can be in no series, but it always says so with an
+            # empty list. Without the list or without an id this is not a
+            # patch, and skipping it would drop its series from the result.
+            if not isinstance(patch, dict) or \
+               type(patch.get('id', None)) is not int or \
+               not isinstance(patch.get('series', None), list):
+                raise ValueError("PW patch without an id or the list of its series")
 
             for series in patch['series']:
+                # sync_patchwork keeps the PR of a series by the id of what
+                # is returned here, compared as a number. A series without
+                # such an id, or answered with another one, would be dropped
+                # from the result as well.
+                sid = series['id'] if isinstance(series, dict) and \
+                    'id' in series else None
+                if type(sid) is not int:
+                    raise ValueError(f"PW patch {patch['id']}: series id {sid!r}")
+
                 # Check if series id already exist
-                if series['id'] not in series_ids:
-                    series_ids.append(series['id'])
-                    series_list.append(self.get_series(series['id']))
+                if sid not in series_ids:
+                    detail = self.get_series(sid)
+                    if not isinstance(detail, dict) or \
+                       type(detail.get('id', None)) is not int or \
+                       detail['id'] != sid:
+                        raise ValueError(f"PW GET series/{sid}: not that series")
+                    series_ids.append(sid)
+                    series_list.append(detail)
 
         return series_list
 
```

#### B, commit 2

```diff
patchwork: return an empty list when no patch is new

get_series_by_state() returns 'series' when no patch is in the given
state. That name is not assigned at that point, so the call fails with an
UnboundLocalError and sync_patchwork ends with an error whenever no patch
at all is new in the project.

Return the empty list.


diff --git a/libs/patchwork.py b/libs/patchwork.py
index dd5d48b..0a91d2f 100755
--- a/libs/patchwork.py
+++ b/libs/patchwork.py
@@ -150,7 +150,7 @@ class Patchwork():
 
         patches = self.get_patches_by_state(state, archived)
         if len(patches) == 0:
-            return series
+            return series_list
 
         for patch in patches:
             # A patch can be in no series, but it always says so with an
```

#### B, commit 3

```diff
sync_patchwork: clean up the pull requests when no series is new

When no series is new, main() returns before cleanup_pullrequest(). The
pull requests of the series that were applied, superseded or archived
last then stay open with their branches until some other series turns up
as new.

Run the cleanup in that case as well. With no new series, every pull
request whose title carries a [PW_SID:...] mark is closed and its branch
is deleted. The other pull requests are not touched.

Since the first commit of this series an answer of patchwork that is not
a list of patches naming their series ends the run with an error, so it
is not taken for "no new series". A well-formed empty list is taken at
its word, as a well-formed shorter list already is.


diff --git a/sync_patchwork.py b/sync_patchwork.py
index 4e6b790..4085010 100755
--- a/sync_patchwork.py
+++ b/sync_patchwork.py
@@ -473,13 +473,13 @@ def main():
     # Process the series, state 1 = NEW
     new_series = ci_data.pw.get_series_by_state(1)
     if len(new_series) == 0:
-        log_info("No new patches/series found. Done. Exit")
-        return
+        log_info("No new patches/series found")
 
     # Process Series
     failed = run_series(ci_data, new_series)
 
-    # Cleanup PR
+    # Cleanup PR. With no new series, the PRs created from a series are
+    # all closed.
     failed += cleanup_pullrequest(ci_data, new_series)
 
     log_debug("----- DONE -----")
```

#### B, commit 4

```diff
tests: add tests for sync_patchwork with no new series

Check the answers of patchwork that get_all() and get_series_by_state()
accept and refuse, and run main() with a fake GitHub, over a given list
of new series and over answers of patchwork: with no new series the pull
requests created from a series are closed and the others are kept, and an
answer that cannot be read closes nothing.

No network and no token is needed, only what the scripts import (PyGithub
and requests):

  python3 -m unittest discover -s tests


diff --git a/tests/test_sync_patchwork.py b/tests/test_sync_patchwork.py
new file mode 100644
index 0000000..a4258ea
--- /dev/null
+++ b/tests/test_sync_patchwork.py
@@ -0,0 +1,297 @@
+#!/usr/bin/env python3
+"""Tests for what sync_patchwork.py does when no series is new, with fake
+answers of patchwork and a fake GitHub.
+
+They need no network and no token:
+
+    python3 -m unittest discover -s tests
+"""
+import os
+import sys
+import unittest
+from types import SimpleNamespace
+from unittest import mock
+
+sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
+
+import sync_patchwork  # noqa: E402
+from libs.patchwork import Patchwork  # noqa: E402
+
+SERVER = "https://patchwork.example.com"
+NEW_PATCHES = f"{SERVER}/api/patches/?project=395&state=1&archived=false&"
+
+
+class Answer:
+    """What Patchwork._request() returns: a decoded body and the headers."""
+
+    def __init__(self, body, next_url=None):
+        self.body = body
+        self.headers = {}
+        if next_url:
+            self.headers["Link"] = f'<{next_url}>; rel="next"'
+
+    def json(self):
+        return self.body
+
+
+def make_pw(answers):
+    """A Patchwork object that is not connected to anything: _request()
+    hands out the answers by their URL."""
+    pw = Patchwork.__new__(Patchwork)
+    pw._server = SERVER
+    pw._api = "/api"
+    pw._project_id = 395
+    pw.asked = []
+
+    def request(url):
+        pw.asked.append(url)
+        answer = answers[url]
+        if isinstance(answer, Exception):
+            raise answer
+        return answer
+
+    pw._request = request
+    return pw
+
+
+def series_url(sid):
+    return f"{SERVER}/api/series/{sid}/"
+
+
+class GetAllTest(unittest.TestCase):
+
+    def test_pages_are_joined(self):
+        pw = make_pw({
+            NEW_PATCHES: Answer([{"id": 1}, {"id": 2}], SERVER + "/page2"),
+            SERVER + "/page2": Answer([{"id": 3}]),
+        })
+        self.assertEqual(pw.get_patches_by_state(1),
+                         [{"id": 1}, {"id": 2}, {"id": 3}])
+
+    def test_empty_list(self):
+        pw = make_pw({NEW_PATCHES: Answer([])})
+        self.assertEqual(pw.get_patches_by_state(1), [])
+
+    def test_answer_that_is_not_a_list(self):
+        for body in ({}, {"detail": "Bad Gateway"}, "", "Bad Gateway",
+                     None, 0):
+            with self.subTest(body=body):
+                pw = make_pw({NEW_PATCHES: Answer(body)})
+                with self.assertRaises(ValueError):
+                    pw.get_patches_by_state(1)
+
+    def test_later_page_that_is_not_a_list(self):
+        pw = make_pw({
+            NEW_PATCHES: Answer([{"id": 1}], SERVER + "/page2"),
+            SERVER + "/page2": Answer({}),
+        })
+        with self.assertRaises(ValueError):
+            pw.get_patches_by_state(1)
+
+
+class SeriesByStateTest(unittest.TestCase):
+
+    def test_no_new_patch(self):
+        pw = make_pw({NEW_PATCHES: Answer([])})
+        self.assertEqual(pw.get_series_by_state(1), [])
+
+    def test_series_of_the_new_patches(self):
+        pw = make_pw({
+            NEW_PATCHES: Answer([
+                {"id": 1, "series": [{"id": 7}]},
+                {"id": 2, "series": [{"id": 7}]},
+                {"id": 3, "series": []},
+                {"id": 4, "series": [{"id": 8}]},
+            ]),
+            series_url(7): Answer({"id": 7, "name": "seven"}),
+            series_url(8): Answer({"id": 8, "name": "eight"}),
+        })
+        self.assertEqual(pw.get_series_by_state(1),
+                         [{"id": 7, "name": "seven"},
+                          {"id": 8, "name": "eight"}])
+        self.assertEqual(pw.asked,
+                         [NEW_PATCHES, series_url(7), series_url(8)])
+
+    def test_patch_without_the_list_of_its_series(self):
+        good = {"id": 1, "series": [{"id": 7}]}
+        for bad in ({"id": 2}, {"id": 2, "series": None},
+                    {"id": 2, "series": {}}, {"id": 2, "series": "7"},
+                    "patch", None, 7):
+            with self.subTest(patch=bad):
+                pw = make_pw({NEW_PATCHES: Answer([good, bad]),
+                              series_url(7): Answer({"id": 7})})
+                with self.assertRaises(ValueError):
+                    pw.get_series_by_state(1)
+
+    def test_patch_without_an_id(self):
+        for bad in ({"series": []}, {"id": None, "series": []},
+                    {"id": "2", "series": []}, {"id": True, "series": []}):
+            with self.subTest(patch=bad):
+                pw = make_pw({NEW_PATCHES: Answer([bad])})
+                with self.assertRaises(ValueError):
+                    pw.get_series_by_state(1)
+
+    def test_series_without_a_usable_id(self):
+        # sync_patchwork keeps a pull request by comparing this id as a
+        # number: "7" would not keep the pull request of the series 7
+        for bad in ({}, {"id": None}, {"id": "7"}, {"id": 7.0},
+                    {"id": True}, "7", None, 7):
+            with self.subTest(series=bad):
+                pw = make_pw({NEW_PATCHES: Answer([{"id": 1,
+                                                    "series": [bad]}]),
+                              series_url(7): Answer({"id": 7})})
+                with self.assertRaises(ValueError):
+                    pw.get_series_by_state(1)
+
+    def test_answer_for_another_series(self):
+        for detail in ({"id": 8}, {"id": "7"}, {"name": "seven"}, {},
+                       [], None, "seven", {"id": True}):
+            with self.subTest(detail=detail):
+                pw = make_pw({NEW_PATCHES: Answer([{"id": 1,
+                                                    "series": [{"id": 7}]}]),
+                              series_url(7): Answer(detail)})
+                with self.assertRaises(ValueError):
+                    pw.get_series_by_state(1)
+
+    def test_patchwork_cannot_be_read(self):
+        pw = make_pw({NEW_PATCHES: RuntimeError("GET 502")})
+        with self.assertRaises(RuntimeError):
+            pw.get_series_by_state(1)
+
+
+class FakeGithub:
+    def __init__(self, prs, fail=()):
+        self.prs = prs
+        self.fail = fail
+        self.closed = []
+
+    def get_prs(self, force=False):
+        return list(self.prs)
+
+    def close_pr(self, number):
+        if number in self.fail:
+            raise RuntimeError("PATCH 502")
+        self.closed.append(number)
+
+
+def make_pr(number, sid=None):
+    title = f"[PW_SID:{sid}] the series" if sid else "A change of someone"
+    return SimpleNamespace(number=number, title=title)
+
+
+class SyncTest(unittest.TestCase):
+    PRS = (make_pr(1, sid=7), make_pr(2, sid=8), make_pr(3))
+
+    def run_sync(self, new_series=None, fail=(), answers=None):
+        """Run main() with the given answer of get_series_by_state(), an
+        exception included, or with the real get_series_by_state() over
+        the given answers of patchwork. Returns the fake GitHub and the
+        exit code."""
+        gh = self.gh = FakeGithub(self.PRS, fail)
+
+        def get_series_by_state(state):
+            self.assertEqual(state, 1)
+            if isinstance(new_series, Exception):
+                raise new_series
+            return new_series
+
+        pw = SimpleNamespace(get_series_by_state=get_series_by_state)
+        if answers is not None:
+            pw = make_pw(answers)
+        ci_data = SimpleNamespace(
+            gh=gh, src_dir=".", pw=pw,
+            config={"space": "user", "space_details": {"user": {}}})
+        args = SimpleNamespace(config="config.json", repo="bluez/bluez",
+                               src_dir=".", branch="master", space="user",
+                               dry_run=False, disable_pr=False)
+        code = None
+        with mock.patch.multiple(
+                sync_patchwork, init_logger=mock.DEFAULT,
+                # main() only takes a directory name from it
+                tempfile=mock.DEFAULT,
+                parse_args=mock.Mock(return_value=args),
+                check_args=mock.Mock(return_value=True),
+                Context=mock.Mock(return_value=ci_data),
+                # The series themselves are not the subject here
+                run_series=mock.Mock(return_value=0)):
+            try:
+                sync_patchwork.main()
+            except SystemExit as e:
+                code = e.code
+        return gh, code
+
+    def test_no_new_series(self):
+        gh, code = self.run_sync([])
+        self.assertEqual(gh.closed, [1, 2])
+        self.assertIn(code, (None, 0))
+
+    def test_pr_of_a_new_series_is_kept(self):
+        gh, code = self.run_sync([{"id": 8, "name": "eight"}])
+        self.assertEqual(gh.closed, [1])
+        self.assertIn(code, (None, 0))
+
+    def test_all_series_new(self):
+        gh, code = self.run_sync([{"id": 7}, {"id": 8}])
+        self.assertEqual(gh.closed, [])
+        self.assertIn(code, (None, 0))
+
+    def test_unreadable_answer_closes_nothing(self):
+        for error in (ValueError("not a list"), RuntimeError("GET 502")):
+            with self.subTest(error=error):
+                with self.assertRaises(type(error)):
+                    self.run_sync(error)
+                self.assertEqual(self.gh.closed, [])
+
+    def test_failed_close_does_not_stop_the_others(self):
+        gh, code = self.run_sync([], fail=(1,))
+        self.assertEqual(gh.closed, [2])
+        self.assertEqual(code, 1)
+
+    # The same over the answers of patchwork, through the real
+    # get_series_by_state()
+
+    def test_answers_no_new_patch(self):
+        gh, code = self.run_sync(answers={NEW_PATCHES: Answer([])})
+        self.assertEqual(gh.closed, [1, 2])
+        self.assertIn(code, (None, 0))
+
+    def test_answers_one_series_new(self):
+        gh, code = self.run_sync(answers={
+            NEW_PATCHES: Answer([{"id": 1, "series": [{"id": 7}]}]),
+            series_url(7): Answer({"id": 7, "name": "seven"})})
+        self.assertEqual(gh.closed, [2])
+        self.assertIn(code, (None, 0))
+
+    def test_answers_that_cannot_be_trusted_close_nothing(self):
+        new_7 = Answer([{"id": 1, "series": [{"id": 7}]}])
+        for name, answers in (
+                ("the list is an object", {NEW_PATCHES: Answer({})}),
+                ("the list is a string", {NEW_PATCHES: Answer("")}),
+                ("a later page is an object",
+                 {NEW_PATCHES: Answer([], SERVER + "/page2"),
+                  SERVER + "/page2": Answer({})}),
+                ("the list cannot be read",
+                 {NEW_PATCHES: RuntimeError("GET 502")}),
+                ("a patch without its series", {NEW_PATCHES: Answer(
+                    [{"id": 1, "series": [{"id": 7}]}, {"id": 2}]),
+                    series_url(7): Answer({"id": 7})}),
+                ("a patch without an id",
+                 {NEW_PATCHES: Answer([{"series": []}])}),
+                ("the series id is a string", {NEW_PATCHES: Answer(
+                    [{"id": 1, "series": [{"id": "7"}]}]),
+                    series_url("7"): Answer({"id": "7"})}),
+                ("the series is answered with another one",
+                 {NEW_PATCHES: new_7, series_url(7): Answer({"id": 8})}),
+                ("the series is answered with its id as a string",
+                 {NEW_PATCHES: new_7, series_url(7): Answer({"id": "7"})}),
+                ("the series cannot be read",
+                 {NEW_PATCHES: new_7,
+                  series_url(7): RuntimeError("GET 502")})):
+            with self.subTest(name):
+                with self.assertRaises((ValueError, RuntimeError)):
+                    self.run_sync(answers=answers)
+                self.assertEqual(self.gh.closed, [])
+
+
+if __name__ == "__main__":
+    unittest.main(verbosity=2)
```

## 10. The two pull request texts

### A

> **Pull request A. Title:** cleanup_pr: don't tell submitters that an applied series was never applied
>
> **Body:**
>
> On 2026-12-12 at 08:23 UTC the CI closed bluez/bluez#2935 and mailed:
>
> > This series was picked up by the CI more than 2 weeks ago and the pull
> > request created for it is still open, which means the series was never
> > applied to the tree.
>
> Patchwork had reported that patch as applied on 2026-12-11 at 16:40 UTC (`766f9ec42a39`).
>
> `cleanup_pr.py` only checks the age of a pull request created from a patchwork series. `sync_patchwork.py` closes the pull request of a series that has no new patch, without a mail, but it runs after the cleanup. Here the [Sync run before the mail](https://github.com/bluez/bluez/actions/runs/48825494483) started at 16:29 UTC on 2026-12-11, eleven minutes before patchwork's report, and the [next one](https://github.com/bluez/bluez/actions/runs/48951866457) nearly 16 hours later. The pull request crossed the age limit in between, so the cleanup handled it first.
>
> **The first commit** reads the state of the patches, with the condition `sync_patchwork.py` uses (new and not archived).
> - If no patch meets it, no mail is sent and the pull request is left to the cleanup of `sync_patchwork.py`, which closes it and deletes its branch whenever some patch is new in the project (see the limit below).
> - If the series or a patch cannot be read, or the answer is not what patchwork sends for them or is about another series or patch, the cleanup step leaves the pull request alone and goes on.
> - This changes one existing case: a series that could not be read had its pull request closed without a mail.
>
> **The second commit** changes the mail. It no longer says that the series was never applied, which the CI cannot know: a patch that patchwork has as new can be in the tree.
> - bluez/bluez#2926 is v4 of a series whose four changes are in bluez.git in commits dated 2026-11-25. Patchwork matched the commits to v3 and reported "no matching commit" for v4's patches 3 and 4, where a comment is laid out differently. They stayed new, and the mail of 2026-12-11 said the series was never applied.
> - It is not rare. Of the 24 such mails on the list from 2026-12-03 to 12-12, at least seven were about changes that were public in the tree before the mail: #2935, #2926, #2851, #2856, #2872, six of the seven patches of #2930, and #2925 with one line different. Only #2935 had no patch listed as new, so the state check alone would have stopped one of the seven.
>
> The mail is composed before the pull request is closed. If what patchwork sent is not enough for it, the pull request is left alone in that run instead of being closed without its mail. For #2926 the mail would read:
>
> ```
> This is an automated email and please do not reply to this email.
>
> Dear Submitter,
>
> This series was picked up by the CI more than 2 weeks ago and the pull
> request created for it was still open.
>
>    Series:       [BlueZ,v4,1/4] shared/bap: Remove broadcast sink PACs in bt_bap_remove_pac()
>    Pull Request: https://github.com/bluez/bluez/pull/2926
>    Created:      2026-11-25 22:47:39+00:00
>
> When the CI checked, patchwork listed the following as new:
>
>    [BlueZ,v4,3/4] bap: Don't leak the io of a PA sync that failed
>    [BlueZ,v4,4/4] bap: Close a pending PA or BIG sync when a sink session ends
>
> The pull request has been closed and the CI takes no further action on
> this series.
>
> If any of the above has not been applied and should still be considered,
> it must be resent to the Linux Bluetooth mailing list
> (linux-bluetooth@vger.kernel.org) so that the CI picks it up again.
>
> ---
> Regards,
> Linux Bluetooth
> ```
>
> **The third commit** adds unit tests for `cleanup_pr.py` with fake GitHub, Patchwork and email objects (`python3 -m unittest discover -s tests`).
>
> Pull requests opened by people are handled as before.
>
> **An existing limit of the sync, with a changed outcome here.** `sync_patchwork.py` does not get to its cleanup when no patch at all is new in the project: `get_series_by_state()` returns a name that is not assigned, and `main()` returns before `cleanup_pullrequest()`. In that case the pull request of an applied series now stays open until some patch is new, where before it was closed with the false mail. I have a fix for that path with tests. It changes when pull requests are closed, so I kept it out of this pull request, and can send it if you want it.
>
> **Why the two steps are not swapped instead.** The order is set in the workflows of the repositories that use this action, and swapping would not help the series whose patches stay new in patchwork.
>
> <details>
> <summary>Testing</summary>
>
> Besides the unit tests, I ran the whole action in the CI image (`cleanup`, then `patchwork`, as in bluez/bluez's `sync.yml`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network. The data is the 24 series above. Each patch's state at the time of its mail is reconstructed from commit and repost dates, not recorded.
>
> - Unmodified, the action closes the 24 pull requests and sends the 24 mails it really sent (compared after normalizing their `Created:` line, which the replay shifts).
> - With these commits there is no mail for #2935, which `sync_patchwork.py` then closes, deleting its branch. The other 23 mails go to the same recipients in the same threads and list the patches that count as new.
> - If patchwork returns 502 for a series during the cleanup, that pull request is left open and the others are handled as usual. The next run without the error closes it with its mail. If the error lasts into the patchwork step, that step fails, as it does today.
> - If a series and its patches are gone from patchwork (404), the cleanup leaves its pull request and `sync_patchwork.py` closes it.
>
> It was not run on GitHub itself. I can share the replay setup.
>
> </details>

### B (held)

> **Pull request B. Title:** sync_patchwork: clean up the pull requests when no series is new
>
> **Body:**
>
> When no patch at all is new in the project, the Sync step fails, and no pull request is closed:
>
> - `Patchwork.get_series_by_state()` returns `series`, a name that is not assigned at that point (`UnboundLocalError`);
> - with that fixed, `sync_patchwork.main()` returns before `cleanup_pullrequest()`.
>
> So the pull requests of the last series to be applied, superseded or archived stay open with their branches until some other series turns up as new.
>
> **Commits 2 and 3** fix those two places: an empty list is returned, and the cleanup runs with it.
>
> **Commit 1 comes first because of what commit 3 makes possible.** With no new series, `cleanup_pullrequest()` closes every pull request created from a series and deletes its branch, and a closed pull request is not created again. Today an answer of patchwork that is not a list is not noticed by `get_all()`: `{}` or an empty string gives no items. And `get_series_by_state()` skips a patch that has no `series` field, and does not check the id of a series, in the patch or in the answer for it, although the cleanup compares that id as a number. Each of these drops a series from the result. With the two lines fixed and nothing else, such an answer reads as "no new series" or as fewer series. I ran that: with every pull request one day old and the list of new patches answered by `200` and `{}`, the step exits 0 after closing all 24 pull requests and deleting their branches, 22 of them for series with every patch new. Commit 1 makes these cases an error, so the run fails and closes nothing. For `{}` that is what happens today, by accident of the undefined name. A patch without its `series` field is skipped today, and the pull request of its series is closed: commit 1 corrects that as well.
>
> **Commit 4** adds unit tests (`python3 -m unittest discover -s tests`): the answers `get_all()` and `get_series_by_state()` accept and refuse, and `main()` with a fake GitHub.
>
> **What this does not solve, and a decision for you.** Commit 3 extends the cleanup to the case of no new series at all. The list of new patches can be well-formed and wrong (an empty list, a page that is not followed), and no check of its form can see that. The cleanup already trusts a list that is merely too short; with an empty one, every pull request made from a series is closed and its branch deleted. I ran that as well: `200` and `[]` while the patches are new closes all 24. Whether each closure should first be confirmed by reading that series' patches is your decision; I can add it, or stop this pull request at commit 2.
>
> **Relation to the mail fix.** The pull request "cleanup_pr: don't tell submitters that an applied series was never applied" leaves a series with no new patch to this cleanup. The two are independent: each applies and passes its tests alone. With only that one, the pull request of an applied series stays open while no patch is new. With only this one, it is still closed by the age check with the old mail.
>
> **Testing.** I ran the whole action in the CI image (`cleanup`, then `patchwork`) against local stand-ins for the GitHub API, Patchwork and the SMTP server, with no network, with patchwork holding no new patch:
> - unmodified: the patchwork step fails;
> - with these commits: it exits 0, and closes the pull request of an applied series that is one day old, deleting its branch. An old one is still closed first by the age check, unless the mail fix is in as well.
>
> It was not run on GitHub itself. I can share the replay setup.
