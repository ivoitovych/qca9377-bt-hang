bot revisions: original c7d077f185cd8916c908b45100792d80e9c8541e; pull request A: commit 1 0970c5297ed748fc92edf53d517c7746b0e91908, all three 19357e3de27fe3722b9c6148bf8752b12bc369c9; pull request B alone e44a17196d65a52f0548fb94d03dba25e40dfa65; A then B a8dd86d66913a1735dbd0094ac8f99ce0335e771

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
       Created:      2026-11-29 02:14:26+00:00
    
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
       Created:      2026-11-28 21:16:38+00:00
    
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
