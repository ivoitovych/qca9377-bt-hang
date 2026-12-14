# X9: the BlueZ CI bot asks submitters to resend a series that has been applied (off-topic)

**State (2026-12-14): ready for review round 5 as a pair: A, and B as a draft. Nothing is posted.**
- **Pull request A, the mail fix** (`patches/`, 3 commits, text in `PULL-REQUEST.md`): one correction after round 4 (the whole mail is composed before the close).
- **Pull request B, the sync fix** (`patches-sync/`, 4 commits, text in `PULL-REQUEST-sync.md`): prepared as
  a **draft pull request beside A.** The owner's preference of 2026-12-14, with his reason: a draft shows
  finished work without asking for a merge, spares the maintainer the round trip of asking for it, and leaves
  him free to comment, ask for changes or merge. Round 5 covers both on his instruction. Each text names the
  other by its title. Opening either one, and the order, are not decided.
- **Round 4's six answers** advised two pull requests, A first, and B only offered in A's text. What was kept
  from that advice is in B's text: the state was not seen in production, a closure is final, and confirming
  each closure or cutting B to its first commit is left to the maintainer. Round 5 covers both: `reviews/2026-12-14T0530Z-x9-round5-review-request.md`.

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
- **Second way, the commoner one:** a patch that patchwork has as new is in the tree. For 2926 patchwork's own
  notifications show why (another version was applied). For nine patches with identical changes the mails carry 8
  lines of context where the commits show 3; whether that is why patchwork missed them is not tested.

**How often** (`test/tree-comparison-20261213.md`): 24 such mails on the list from 2026-12-03, where our archive copy
started, to 12-12. **At least seven were about changes that were public in the tree before the mail:** ours (2935),
2926 (all four changes, from its version 3), 2851, 2856, 2872, six of the seven patches of 2930, and 2925 with one
line different. Only 2935 had no patch listed as new. Three more series have commits dated after their mails. For 75 of the 91
patches that counted as new, no commit of the same subject is in the trees, which does not show they are not applied.

## Pull request A: the mail fix (`patches/`)

| commit | what |
|---|---|
| 1/3 `cleanup_pr: check the patch state before closing a series PR` | Reads each patch's state, with the sync's own rule (new and not archived). None pending: no mail, and the pull request is left to `sync_patchwork.py`. The series or a patch cannot be read, or the answer is malformed or about another series or patch: the cleanup leaves it alone in that run |
| 2/3 `cleanup_pr: report the patches that patchwork has as new` | One mail text. It no longer says "never applied to the tree", which the CI cannot know. It lists the patches patchwork had as new when the CI looked. The whole mail is composed before the close and sent after it: a series without what it needs, or with text the email library refuses, waits. A null series name takes the first patch's |
| 3/3 `tests: add tests for cleanup_pr` | `tests/test_cleanup_pr.py` (38 test methods) and a README section |

- **One existing case changes:** a series that could not be read had its pull request closed without a mail. It now
  waits. The sync still closes the pull request of a series that is gone.
- **Its limit:** when no patch at all is new in the project, the sync fails before its cleanup, so the pull request
  of an applied series stays open until some patch is new. That is pull request B's subject.

## Pull request B: the sync fix (`patches-sync/`)

| commit | what |
|---|---|
| 1/4 `patchwork: don't take a malformed answer for fewer series` | A page that is not a list raises; so does a patch without an id or the list of its series, and a series without a numeric id or answered with another one. The run fails and closes nothing |
| 2/4 `patchwork: return an empty list when no patch is new` | `return series_list` where the undefined `series` was returned |
| 3/4 `sync_patchwork: clean up the pull requests when no series is new` | The early return goes: the cleanup runs with the empty list |
| 4/4 `tests: add tests for sync_patchwork with no new series` | `tests/test_sync_patchwork.py` (19 test methods) |

- **Why commit 1 comes first:** with only the two lines fixed, an answer `200 {}` to the list of new patches reads as
  "no new series", and the cleanup closes every series pull request and deletes its branch. The replay shows it:
  all 24 closed, 22 of them series with every patch new.
- **What it cannot do:** tell a well-formed list that is wrong from a true one. With `200 []` while every patch is
  new it closes all 24 (run in the replay). Confirming each closure by reading that series' patches first is
  possible and is not written.
- **Not changed on purpose:** the sync closes pull requests in a dry run; upstream made it so (`f102fd6`, 2022).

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
- **Round 3** (`reviews/2026-12-13T0245Z-x9-round3-review-request.md`, both patch sets): five distinct answers.
  Findings and what was done: `reviews/2026-12-13T0400Z-x9-round3-findings-and-checks.md`.
- **Round 4** (`reviews/2026-12-13T0500Z-x9-round4-review-request.md`): six answers with their own research. Findings and what was done:
  `reviews/2026-12-14T0500Z-x9-round4-findings-and-checks.md`.
- **Round 5, to ask, both as a pair** (second issue; the first covered A alone): `reviews/2026-12-14T0530Z-x9-round5-review-request.md`.

## Tests (`test/`)

Upstream's code runs only in a container, in the bot's own image (`bluez-action-ci:c7d077f185cd`).

- **Unit tests,** the files of the two test commits, with fakes and no network
  (`TESTS="…" test/run-in-container.sh <clone> <rev>…`):

  | | `main` | after its first commit | second | third |
  |---|---|---|---|---|
  | A, `test_cleanup_pr.py`, 38 test methods | 31 fail | 13 fail | all pass | — |
  | B, `test_sync_patchwork.py`, 19 test methods | 11 fail | 4 fail | 3 fail | all pass |

- **Each check removed or decision changed in turn** (scratch branches `mutant5/*` and `mutant4/b-*` in the local
  clone, never proposed): fourteen variants of A and seven of B. Every one fails the tests.
- **The replay (`test/replay/`): the whole bot against the 24 real series.**
  - **What runs:** the bot's own `entrypoint.sh`, unmodified, with both steps in the order of `bluez/bluez`'s
    workflow (cleanup, then patchwork). It talks HTTPS and SMTP to stand-ins for `api.github.com`,
    `patchwork.kernel.org` and `smtp.gmail.com` inside the container. No network at run time.
  - **The data (`cases.json`):** every "never applied" mail on the list from 2026-12-03 to 12-12, with its pull
    request, series and 94 patches, recorded by `record.py`. Addresses are replaced; of each patch only the file
    names are kept, and the pull requests' descriptions are left out (`sanitize.py`).
  - **Six variants of the bot:** unmodified; A's first commit; A; B alone; A then B; and the two-line repair of
    the sync without B's checks (`naive-two-line-fix-not-proposed.patch`), a control.
  - **Ten scenarios, 23 runs:** the data as it was; patchwork failing for a patch, for a series in one step, in
    both steps, and then recovering; a series gone; no new patch anywhere, with the pull request old and young; a
    malformed list of new patches; a well-formed empty list that is wrong.
  - **The result: `RESULT-20261214-round5.md`, all checks pass.** Earlier results are kept:
    `RESULT-20261213-round4.md`, `RESULT-20261213.md` (round 3) and `RESULT-20261212.md` (round 2, whose label
    "partly applied" for 2926 is wrong).
  - **To repeat it:** `test/replay/run.sh [output dir]`. It builds the image from `test/replay/Dockerfile` (on the
    bot's own image; the Dockerfile's head says how to build that one), applies `patches/` and `patches-sync/` to a
    fresh clone of the bot inside the image, runs the unit tests there, then the 23 runs and the comparison. The
    build clones the bot once; the runs need no network.
  - **Limits:**
    - Patchwork gives only today's state. "State at the mail" is reconstructed from the commit date (accepted) or
      the repost date (superseded). The tree comparison shows that this is too kind to the bot.
    - The control compares mails after their `Created:` line is replaced: the replay shifts each pull request's
      creation time to keep its age.
    - The stand-ins answer only what the bot asks today; a request they do not know is recorded and fails the run.
- **The tree comparison:** `series-vs-tree.py` (subjects, from `cases.json`), `patch-vs-commit.py` (added and
  removed lines with sign, file and count; it needs the unsanitized record, which is kept outside the repository)
  and `public-no-later-than.py` (a later pull request of the CI that was built on a master with the commit). Result:
  `tree-comparison-20261213.md`.
- **`live_patchwork.py`** (round 1: two real series read live from patchwork.kernel.org) is superseded by the replay
  and was not run again.
- **Not tested:** the bot on GitHub itself, with the real services; the kernel side (`bluez/bluetooth-next`).

## To submit (the owner)

After the review rounds: fork `bluez/action-ci`, push `cleanup-pr-check-patch-state` (A), and open its pull request
with the text in `PULL-REQUEST.md`. B (`sync-empty-new-series`, `PULL-REQUEST-sync.md`) follows the owner's
decision; if it is sent, A's sentence that offers it has to change. The local branches are in `cache/bluez-action-ci-upstream`
(earlier versions: `round0-20261212`, `round2-20261213`, `round3-20261213`, `round4-20261213`,
`sync-round3-20261213`, `sync-round4-20261213`); the patches apply with `git am`. The repository's commits
carry no Signed-off-by.
