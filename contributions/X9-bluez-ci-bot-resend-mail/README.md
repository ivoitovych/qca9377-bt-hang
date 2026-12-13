# X9: the BlueZ CI bot asks submitters to resend a series that has been applied (off-topic)

**State (2026-12-12, late): three commits and a pull request text, reworked after the first review round; round 2
is open. Nothing is posted.**

**State (2026-12-13): round 2 is done (six outside reviewers, all "submit after changes"). The commits, the pull
request text and the replay record here are still the round-2 versions, and the work is paused. Nothing is
posted.** Known to be wrong or unqualified in them until the rework:
- pull request 2926 is not "partly applied": all four of its changes are in BlueZ master; patchwork matched
  version 3 and left version 4's patches 3 and 4 "new";
- the 24 mails are those of the list archive's window from 2026-12-03; two are shown to be wrong, and the other
  22 series were not compared with the tree;
- the replay's patch states are reconstructed from commit and repost dates.

Whether the sync script's own defect goes into the same pull request is open: the owner decides it during the
review rounds. `docs/issues.md` X9 and `BRIEF.md` have the list of what is to do.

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
  it is over 14 days old (15 full days). The patches' state is not read.
- `sync_patchwork.py`, `cleanup_pullrequest()` closes the pull request of a series with no "new" patch, sends no mail
  and deletes the branch. It runs after the cleanup, in both `bluez/bluez` and `bluez/bluetooth-next`.
- So the wrong mail needs the state to change between two runs, and the pull request to pass the age limit before the
  next one. The runs are scheduled every 5 minutes, but here they were 16 hours apart.

**How often:** 24 such mails on the list from 2026-12-03 (where our archive copy starts) to 12-12:
- one wholly wrong, ours;
- one partly wrong, pull request 2926, with 2 of its 4 patches applied;
- the others correct when they were sent.

## The fix (`patches/`)

| commit | what |
|---|---|
| 1/3 `cleanup_pr: check the patch state before closing a series PR` | Reads each patch's state, with the sync's own rule (new and not archived). None pending: the pull request is left to `sync_patchwork.py`. The series or a patch cannot be read or judged: it waits for the next run. |
| 2/3 `cleanup_pr: report the patches still pending in patchwork` | One mail text. It no longer says "never applied to the tree", which the CI cannot know. It lists the patches patchwork still has as new. |
| 3/3 `tests: add tests for cleanup_pr` | `tests/test_cleanup_pr.py` (20 cases) and four README lines. Separate, so that it can be dropped. |

**One existing case changes:** a series that could not be read had its pull request closed without a mail. It now
waits. The sync still closes the pull request of a series that is gone.

**Considered and not done:**
- **Only swapping the two steps in the workflows.** It avoids our case. It needs a change in two other repositories,
  and a partly applied series still gets the wrong mail.
- **Closing the applied pull request here.** `pr_close()` does not delete the branch; `sync_patchwork.py` does.
- **Raising an error when the state cannot be read.** The script would exit 1, and in `bluez/bluez` the failed step
  would skip the patchwork sync after it.

**What it does not cover:**
- A patch read as "new" that is applied a moment later. The mail's wording no longer depends on it.
- Branches of pull requests closed for age are left behind, on `main` and with the change (`docs/issues.md` X9).

## Review

- **Round 1** (`reviews/2026-12-12T2000Z-x9-bluez-ci-bot-review-request.md`): one reviewer, "submit after changes".
  Findings and what was done: `reviews/2026-12-12T2300Z-x9-round1-reviewer-2-findings-and-checks.md`.
- **Round 2, open:** `reviews/2026-12-12T2330Z-x9-bluez-ci-bot-round2-review-request.md`.

## Tests (`test/`)

Upstream's code runs only in a container, in the bot's own image (`bluez-action-ci:c7d077f185cd`).

- **`test_cleanup_pr.py`**, the file of commit 3: fakes, no network (`run-in-container.sh <clone> <rev>…`), 20 cases:

  | revision | result |
  |---|---|
  | `main` | 18 fail |
  | commit 1 | 4 fail: the four that check the mail's text |
  | commit 2 | all pass |

- **The replay (`test/replay/`): the whole bot against the 24 real series.**
  - **What runs:** the bot's own `entrypoint.sh`, unmodified, with both steps in the order of `bluez/bluez`'s
    workflow (cleanup, then patchwork). It talks HTTPS and SMTP to stand-ins for `api.github.com`,
    `patchwork.kernel.org` and `smtp.gmail.com` inside the container. No network at run time.
  - **The data (`cases.json`):** every "never applied" mail on the list from 2026-12-03 to 12-12, with its pull
    request, series and 94 patches, recorded by `record.py`. Each patch is put back into the state it had when its
    mail went out. Addresses are replaced; of each patch only the file names are kept, and the pull requests'
    descriptions are left out (`sanitize.py`).
  - **The control:** the unmodified bot must send the mails the real one sent. It does: 24 of 24 equal in subject,
    recipients, `In-Reply-To` and text.
  - **The result (`RESULT-20261212.md`, all checks pass):**

    | pull request | `main` | commit 1 | all commits |
    |---|---|---|---|
    | 2935 (ours, applied) | "never applied" mail; closed by the cleanup, branch left | no mail; closed by the patchwork step, branch deleted | the same |
    | 2926 (2 of 4 applied) | "never applied" mail | "never applied" mail | a mail listing patches 3 and 4 |
    | the other 22 (all new) | "never applied" mail | the same mail | a mail listing all their patches; same recipients and thread |

  - **Patchwork failing** (502 for one series, or for one series' patches): no mail for it, it stays open, both
    steps exit 0, and the other 23 are handled as usual.
  - **The patchwork step makes no new pull request** for a series closed for age.
  - **To repeat it:** `test/replay/run.sh [output dir]`. It builds the image from `test/replay/Dockerfile` (on the
    bot's own image; the Dockerfile's head says how to build that one), applies `patches/` to a fresh clone of the
    bot inside the image, and runs the seven runs and the comparison. The build clones the bot once; the runs need no
    network.
  - **Limits:**
    - Patchwork gives only today's state. "State at the mail" is taken from the commit date (accepted) or the
      repost date (superseded); patchwork itself learned of each a little later.
    - The stand-ins answer only what the bot asks today; a request they do not know is recorded and fails the run.
- **`live_patchwork.py`** (round 1: two real series read live from patchwork.kernel.org) is superseded by the replay
  and was not run again after the rework.
- **Not tested:** the bot on GitHub itself, with the real services.

## To submit (the owner)

After the review rounds: fork `bluez/action-ci`, push the branch `cleanup-pr-check-patch-state`, and open the pull
request with the text in `PULL-REQUEST.md`. The local branch is in `cache/bluez-action-ci-upstream` (the round-1
version is its branch `round0-20261212`); `patches/` applies with `git am`. The repository's commits carry no
Signed-off-by.
