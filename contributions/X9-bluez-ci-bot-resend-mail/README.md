# X9: the BlueZ CI bot asks submitters to resend a series that has been applied (off-topic)

**State (2026-12-12): two commits and a pull request text ready for review. Nothing is posted.**

- **Project:** `github.com/bluez/action-ci`, branch `main`, base `c7d077f185cd` (2026-11-12). The issue is
  `docs/issues.md` X9.
- **Already reported or fixed?** No (2026-12-12): the repository has no issues, and none of its 11 pull requests is
  about this.

## How it was found

By receiving the mail. On 2026-12-12 a check of the replies to everything we have sent showed two mails about CO-38's
BlueZ test that contradict each other:
- 2026-12-11 16:40 UTC, patchwork's bot: the patch was applied to bluez.git as `766f9ec42a39`;
- 2026-12-12 08:23 UTC, the CI bot: "the series was never applied to the tree", "it must be resent".

BlueZ master has the commit, with the patch-id of the patch as sent. The mail's text led to `cleanup_pr.py`.

## The defect

- `cleanup_pr.py`, `update_pull_request()`: a pull request made from a patchwork series is closed and the mail sent once
  it is over 14 days old. The patches' state is not read.
- `sync_patchwork.py`, `cleanup_pullrequest()` closes the pull request of a series with no "new" patch, sends no mail
  and deletes the branch. It runs after the cleanup, in both `bluez/bluez` and `bluez/bluetooth-next`.
- So the wrong mail needs the state to change between two runs, and the pull request to pass two weeks before the next
  one. The runs are scheduled every 5 minutes, but here they were 16 hours apart.
- The age-based path also leaves the branch behind: `1223785` was still in `bluez/bluez` on 2026-12-12.

**How often:** 24 such mails on the list from 2026-12-03 (where our archive copy starts) to 12-12:
- one wholly wrong, ours;
- one partly wrong, pull request 2926, with 2 of its 4 patches applied;
- the others correct when they were sent.

## The fix (`patches/`)

| commit | what |
|---|---|
| 1/2 `cleanup_pr: check the patch state before asking for a resend` | Reads each patch's state. None pending: the pull request is left to `sync_patchwork.py`. State unreadable: it waits for the next run. |
| 2/2 `cleanup_pr: list the pending patches of a partly applied series` | The mail names the pending patches and asks to resend only those. |

**Considered and not done:**
- **Only swapping the two steps in the workflows.** It avoids our case. It needs a change in two other repositories,
  and a partly applied series still gets the wrong mail.
- **Closing the applied pull request here.** `pr_close()` does not delete the branch; `sync_patchwork.py` does.
- **Raising an error when the state cannot be read.** The script would exit 1, and in `bluez/bluez` the failed step
  would skip the patchwork sync after it.

**What it does not cover:** a patch already in git but still "new" in patchwork. Patchwork learns of it later (our
patch: committed 2026-12-10 17:38 UTC, notification 23 hours later), and within that time the old mail can still go
out.

## Tests (`test/`)

Upstream's code runs only in a container, in the bot's own image (`bluez-action-ci:c7d077f185cd`).
- **`test_cleanup_pr.py`**, fakes, no network (`run-in-container.sh <clone> <rev>…`), 11 cases:

  | revision | result |
  |---|---|
  | `main` | 7 fail: the false mail, and the cases the commits add |
  | commit 1 | 1 fails: the partly applied series |
  | commit 2 | all pass |

  Four of the 11 check behaviour that must not change. They pass on all three.
- **`live_patchwork.py`**, the two real series read from patchwork.kernel.org, GitHub and mail faked
  (`run-live-in-container.sh <clone> <rev>`): `main` produces the mail we received. With the fix there is no mail for
  ours, and pull request 2926's mail lists patches 3 and 4.
- **Not tested:** the real workflow, with GitHub's and the mail server's side.

## To submit (the owner)

After the review: fork `bluez/action-ci`, push the branch `cleanup-pr-check-patch-state`, and open the pull request with
the text in `PULL-REQUEST.md`. The local branch is in `cache/bluez-action-ci-upstream`; `patches/` applies with
`git am`. The repository's merged pull requests carry no Signed-off-by.

**Review request:** `reviews/2026-12-12T2000Z-x9-bluez-ci-bot-review-request.md`.
