# X9: the BlueZ CI bot asks submitters to resend a series that has been applied (off-topic)

**State (2026-12-13): two patch sets, ready for review round 3. Nothing is posted.**
- **Pull request A, the mail fix** (`patches/`, 3 commits, text in `PULL-REQUEST.md`): reworked after round 2.
- **Pull request B, the sync fix** (`patches-sync/`, 4 commits, text in `PULL-REQUEST-sync.md`): new, from round 2's
  main finding.
- **Open, the owner's decision during the review rounds:** whether they go upstream as two pull requests or one.
  Round 3 reviews both in one document: `reviews/2026-12-13T0245Z-x9-round3-review-request.md`.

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
- **First way to the false mail:** the state changes between two runs, and the pull request passes the age limit
  before the next one. The runs are scheduled every 5 minutes, but here they were 16 hours apart.
- **Second way, the commoner one:** a patch that patchwork has as new is in the tree, because the maintainer applied
  another version of the series or touched the patch up. Patchwork matches by content and never catches up.

**How often** (`test/tree-comparison-20261213.md`): 24 such mails on the list from 2026-12-03, where our archive copy
started, to 12-12. **Seven were about changes that were in the tree by commit date:** ours (2935), 2926 (all four
changes, from its version 3), 2851, 2856, 2872, 2925, and six of the seven patches of 2930. For six of the seven,
patchwork still listed patches as new. Three more series have commits dated after their mails. For 75 of the 91
patches that counted as new, no commit of the same subject is in the trees, which does not show they are not applied.

## Pull request A: the mail fix (`patches/`)

| commit | what |
|---|---|
| 1/3 `cleanup_pr: check the patch state before closing a series PR` | Reads each patch's state, with the sync's own rule (new and not archived). None pending: the pull request is left to `sync_patchwork.py`. The series or a patch cannot be read, or the answer is malformed: it waits for the next run |
| 2/3 `cleanup_pr: report the patches that patchwork has as new` | One mail text. It no longer says "never applied to the tree", which the CI cannot know. It lists the patches patchwork had as new when the CI looked, with names taken from the series and checked before the close |
| 3/3 `tests: add tests for cleanup_pr` | `tests/test_cleanup_pr.py` (23 tests) and a README section |

- **One existing case changes:** a series that could not be read had its pull request closed without a mail. It now
  waits. The sync still closes the pull request of a series that is gone.
- **Its limit:** when no patch at all is new in the project, the sync fails before its cleanup, so the pull request
  of an applied series stays open until some patch is new. That is pull request B's subject.

## Pull request B: the sync fix (`patches-sync/`)

| commit | what |
|---|---|
| 1/4 `patchwork: don't take a malformed answer for an empty one` | A page that is not a list raises; a patch without the list of its series raises. The run fails and closes nothing |
| 2/4 `patchwork: return an empty list when no patch is new` | `return series_list` where the undefined `series` was returned |
| 3/4 `sync_patchwork: clean up the pull requests when no series is new` | The early return goes: the cleanup runs with the empty list |
| 4/4 `tests: add tests for sync_patchwork with no new series` | `tests/test_sync_patchwork.py` (13 tests) |

- **Why commit 1 comes first:** with only the two lines fixed, an answer `200 {}` to the list of new patches reads as
  "no new series", and the cleanup closes every series pull request and deletes its branch. The replay shows it:
  all 24 closed, 22 of them series with every patch new.
- **Left open on purpose:** one valid empty answer closes every series pull request. Confirming each closure by
  reading that series' patches first is possible and is not written; the review and the maintainer are asked.

**Considered and not done:**
- **Only swapping the two steps in the workflows.** It avoids our case. It needs a change in two other repositories,
  and a series whose patches stay new in patchwork still gets the wrong mail.
- **Closing the applied pull request in the cleanup.** `pr_close()` does not delete the branch; the sync does.
- **Raising an error when the state cannot be read.** The script would exit 1, and in `bluez/bluez` the failed step
  would skip the patchwork sync after it.

**What neither covers:**
- A patch read as "new" that is applied a moment later. The mail's wording no longer depends on it.
- Branches of pull requests closed for age are left behind (`docs/issues.md` X9).
- A patchwork error that lasts still fails the sync step, as today.

## Review

- **Round 1** (`reviews/2026-12-12T2000Z-x9-bluez-ci-bot-review-request.md`): one reviewer, "submit after changes".
  Findings and what was done: `reviews/2026-12-12T2300Z-x9-round1-reviewer-2-findings-and-checks.md`.
- **Round 2** (`reviews/2026-12-12T2330Z-x9-bluez-ci-bot-round2-review-request.md`): six reviewers, all "submit after
  changes", then a cross-review. Findings and what was done:
  `reviews/2026-12-13T0230Z-x9-round2-findings-and-checks.md`.
- **Round 3, to ask:** `reviews/2026-12-13T0245Z-x9-round3-review-request.md`, both patch sets.

## Tests (`test/`)

Upstream's code runs only in a container, in the bot's own image (`bluez-action-ci:c7d077f185cd`).

- **Unit tests,** the files of the two test commits, with fakes and no network
  (`TESTS="…" test/run-in-container.sh <clone> <rev>…`):

  | | `main` | after its first commit | second | third |
  |---|---|---|---|---|
  | A, `test_cleanup_pr.py`, 23 tests | 21 fail | 7 fail | all pass | — |
  | B, `test_sync_patchwork.py`, 13 tests | 6 fail | 3 fail | 2 fail | all pass |

- **Each check removed in turn** (scratch branches `mutant/*` in the local clone, never proposed): six variants of
  A and four of B. Every one fails the tests.
- **The replay (`test/replay/`): the whole bot against the 24 real series.**
  - **What runs:** the bot's own `entrypoint.sh`, unmodified, with both steps in the order of `bluez/bluez`'s
    workflow (cleanup, then patchwork). It talks HTTPS and SMTP to stand-ins for `api.github.com`,
    `patchwork.kernel.org` and `smtp.gmail.com` inside the container. No network at run time.
  - **The data (`cases.json`):** every "never applied" mail on the list from 2026-12-03 to 12-12, with its pull
    request, series and 94 patches, recorded by `record.py`. Addresses are replaced; of each patch only the file
    names are kept, and the pull requests' descriptions are left out (`sanitize.py`).
  - **Six variants of the bot:** unmodified; A's first commit; A; B alone; A then B; and the two-line repair of
    the sync without B's checks (`naive-two-line-fix-not-proposed.patch`), a control.
  - **Eight scenarios, 19 runs:** the data as it was; patchwork failing for a patch, for a series in one step, in
    both steps, and then recovering; a series gone; no new patch anywhere; a malformed list of new patches.
  - **The result: `RESULT-20261213.md`, all checks pass.** The round-2 result, `RESULT-20261212.md`, is kept; its
    label "partly applied" for 2926 is wrong.
  - **To repeat it:** `test/replay/run.sh [output dir]`. It builds the image from `test/replay/Dockerfile` (on the
    bot's own image; the Dockerfile's head says how to build that one), applies `patches/` and `patches-sync/` to a
    fresh clone of the bot inside the image, runs the unit tests there, then the 19 runs and the comparison. The
    build clones the bot once; the runs need no network.
  - **Limits:**
    - Patchwork gives only today's state. "State at the mail" is reconstructed from the commit date (accepted) or
      the repost date (superseded). The tree comparison shows that this is too kind to the bot.
    - The control compares mails after their `Created:` line is replaced: the replay shifts each pull request's
      creation time to keep its age.
    - The stand-ins answer only what the bot asks today; a request they do not know is recorded and fails the run.
- **The tree comparison:** `series-vs-tree.py` (subjects, from `cases.json`) and `patch-vs-commit.py` (changed
  lines; it needs the unsanitized record, which is kept outside the repository). Result:
  `tree-comparison-20261213.md`.
- **`live_patchwork.py`** (round 1: two real series read live from patchwork.kernel.org) is superseded by the replay
  and was not run again.
- **Not tested:** the bot on GitHub itself, with the real services; the kernel side (`bluez/bluetooth-next`).

## To submit (the owner)

After the review rounds, and after the decision on one pull request or two: fork `bluez/action-ci`, push
`cleanup-pr-check-patch-state` (A) and `sync-empty-new-series` (B), and open the pull request or requests with the
texts in `PULL-REQUEST.md` and `PULL-REQUEST-sync.md`. The local branches are in `cache/bluez-action-ci-upstream`
(earlier versions: `round0-20261212`, `round2-20261213`); the patches apply with `git am`. The repository's commits
carry no Signed-off-by.
