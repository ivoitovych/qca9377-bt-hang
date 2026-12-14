# X9: were the patches that patchwork had as new already in the tree? (2026-12-13)

The 24 mails of the survey window (2026-12-03 to 12-12) cover 94 patches. By the replay's reconstruction, 91 of
them counted as new when their mail was sent. This page compares those 91 with the trees.

**Trees, as last fetched here:** BlueZ master `a083e526e` (committed 2026-12-11 16:23 UTC), bluetooth-next
`683a8aa7362c` (2026-12-09 17:11 UTC).

*Revised the same day after review round 3: the comparison of section 2 now keeps each line's sign, file and
count; section 3 is new and replaces "by commit date"; the explanation "another version was applied" is withdrawn
for the patches whose changes are identical.*

*Revised 2026-12-14 after review round 4: section 3 took the base that GitHub reports for a pull request as the
commit it was built on. Two reviewers found that the two can differ, and they do for two of the four pull requests
used. The table now uses the parent of the pull request's first commit. Every conclusion stands.*

## 1. Subjects (`test/series-vs-tree.py test/replay/cases.json`)

A subject found is a sign that the change, or a version of it, is in the tree. A subject not found does not show
that the change is absent: a maintainer may reword it.

| pull request | mail (UTC) | patches counted as new | same subject in a tree before the mail | after the mail |
|---|---|---|---|---|
| 2845 | 12-04 07:25 | 2 | — | — |
| 2847 | 12-04 16:15 | 1 | — | `a4416271c` (BlueZ master) |
| 2851 | 12-04 23:19 | 1 | `3229b9f12` (BlueZ master) | — |
| 2855 | 12-05 21:32 | 10 | — | — |
| 2856 | 12-05 21:32 | 1 | `f594af13a` (BlueZ master) | — |
| 2858 | 12-06 02:41 | 1 | — | — |
| 2863 | 12-06 10:55 | 2 | — | — |
| 2872 | 12-07 23:22 | 1 | `78f4282c2` (BlueZ master) | — |
| 2885 | 12-09 05:03 | 1 | — | — |
| 2886 | 12-09 05:03 | 1 | — | — |
| 2887 | 12-09 05:03 | 8 | — | — |
| 2888 | 12-09 05:03 | 2 | — | `4427c15e7` (BlueZ master), `a083e526e` (BlueZ master) |
| 2890 | 12-09 05:03 | 6 | — | — |
| 2893 | 12-09 18:51 | 1 | — | `1dc8af947` (BlueZ master) |
| 2895 | 12-09 18:51 | 10 | — | — |
| 2899 | 12-10 07:58 | 10 | — | — |
| 2903 | 12-10 07:58 | 1 | — | — |
| 2905 | 12-10 07:58 | 1 | — | — |
| 2910 | 12-10 07:58 | 18 | — | — |
| 2925 | 12-11 01:16 | 1 | `eecfd959c` (BlueZ master) | — |
| 2926 | 12-11 01:16 | 2 | `2d690b7b4` (BlueZ master), `79162c108` (BlueZ master) | — |
| 2930 | 12-11 16:30 | 7 | `3229b9f12`, `f594af13a`, `b22e543ae`, `8615375f6`, `4e7502652`, `71f224fd6` (BlueZ master) | — |
| 2932 | 12-11 16:30 | 3 | — | — |

91 patches counted as new; 12 have a commit of the same subject dated before their mail, 4 one dated after it,
75 none.

## 2. The same change? (`test/patch-vs-commit.py <the unsanitized record>`)

For the 12: the patch as patchwork has it against the commit. Added and removed lines are compared as multisets,
each with its sign and its file. The record with the patches' text is kept outside the repository (other people's
patches), so this table cannot be regenerated from the repository alone.

| pull request | patch | commit | context lines | added and removed lines |
|---|---|---|---|---|
| 2851 | tools/test-runner: Fix TESTHOME parsing for short paths | `3229b9f12` | 16 in the patch, 6 in the commit | identical (2 lines) |
| 2856 | tools/test-runner: Fix termination of the emulator | `f594af13a` | 16 in the patch, 6 in the commit | identical (2 lines) |
| 2872 | tools/test-runner: Add /usr/bin paths for btmon and btvirt | `78f4282c2` | 32 in the patch, 12 in the commit | identical (2 lines) |
| 2925 | a2dp: Don't suspend a sink stream on our own | `eecfd959c` | 24 in the patch, 24 in the commit | one line differs: `strcmp(…)` in the patch, `strcasecmp(…)` in the commit |
| 2926 | bap: Don't leak the io of a PA sync that failed | `2d690b7b4` | 6 and 6 | a comment's first line is laid out differently |
| 2926 | bap: Close a pending PA or BIG sync when a sink session ends | `79162c108` | 12 and 12 | a comment's first line is laid out differently |
| 2930 | tools/test-runner: Fix TESTHOME parsing for short paths | `3229b9f12` | 16 in the patch, 6 in the commit | identical (2 lines) |
| 2930 | tools/test-runner: Fix termination of the emulator | `f594af13a` | 16 in the patch, 6 in the commit | identical (2 lines) |
| 2930 | doc/test-runner: s/CONFIG_BT_HCIBTINTEL_PCIE/CONFIG_BT_INTEL… | `b22e543ae` | 32 in the patch, 12 in the commit | identical (5 lines) |
| 2930 | tools/test-runner: Add arm64 support with QEMU | `8615375f6` | 183 in the patch, 84 in the commit | identical (64 lines) |
| 2930 | tools/test-runner: Fix snprintf(..., "%s", NULL) with -a | `4e7502652` | 52 in the patch, 22 in the commit | identical (8 lines) |
| 2930 | tools/test-runner: Fix spurious 9p root mount error | `71f224fd6` | 32 in the patch, 12 in the commit | identical (4 lines) |

Nine with identical added and removed lines, three differing.

## 3. Public before the mail (`test/public-no-later-than.py <commit>=<pull request>…`)

A commit's date is not the time it was pushed. But the CI builds each pull request by applying a series to the
master it has just checked out. The parent of the pull request's first commit is therefore a master commit that
was public when the pull request was created, and so is every ancestor of it. (An outside reviewer's method,
repeated here and corrected in round 4.)

| series | commit | committed (UTC) | public no later than | its mail (UTC) |
|---|---|---|---|---|
| 2872 | `78f4282c2` | 11-23 17:52 | 11-25 22:47 (#2925, built on `1608f8361886`) | 12-07 23:22 |
| 2926 | `2d690b7b4`, `79162c108` | 11-25 17:03 | 11-26 04:31 (#2930, built on `79162c108911`) | 12-11 01:16 |
| 2925 | `eecfd959c` | 12-01 16:19 | 12-02 17:07 (#2958, built on `eecfd959cf5a`) | 12-11 01:16 |
| 2851, 2856, 2930 | `3229b9f12` … `71f224fd6` | 12-03 20:11 | 12-04 16:16 (#2979, built on `71f224fd6231`) | 12-04 23:19 (2851, the earliest) |

- The control: `766f9ec42a39` (committed 12-10) is correctly reported as not an ancestor of what #2979 was built on.
- GitHub's `base.sha` differs from the real parent for #2925 (`79162c108911`) and #2979 (`47eb864f06ca`); it is not
  used.
- Not ruled out: a pull request's branch rewritten after its creation. The CI does not do that, and one reviewer
  found the checkout of `71f224fd6231` in the Sync run's own log at 12-04 16:14 UTC; that log was not re-read here.

**The project's queue, for scale** (read 2026-12-14 04:41 UTC from patchwork's public API, the query the bot
makes): 422 patches are new and not archived in the Bluetooth project; the oldest is dated 2026-11-14. The Sync
run that sent our false mail (12-12 08:22 UTC) processed 168 series; its log shows our series read by the cleanup
and not among those the sync then processed.

## 4. What this shows

- **At least seven of the 24 mails said "never applied" about changes that were public in the tree before the
  mail:** 2935 (reported as applied by patchwork the day before), 2926, 2851, 2856, 2872, six of the seven patches
  of 2930, and 2925 with one line different (`strcmp` became `strcasecmp`). The shortest margin is 7 hours (2851).
- **Only 2935 had no patch listed as new.** For the other six, patchwork still listed patches as new. Reading
  patchwork's state (pull request A's first commit) silences only 2935; the other six are what its second commit
  is for: the mail cannot say "never applied".
- **Why patchwork did not match them is established only for 2926:** its notifications say so (version 3 matched,
  "no matching commit" for version 4's patches 3 and 4, where a comment is laid out differently).
- **For the nine patches with identical changes, an observation and no more:** each was mailed with 8 lines of
  context around its changes, where the commits show git's default of 3. The diff text of the mail is therefore not
  the diff text of the commit although the change is the same. kernel.org's description of the patchwork bot says
  it can miss a commit whose patch differs in such details; whether that is what happened here was not tested.
- **Three more series (four patches) have commits dated after their mail** (2847, 2888, 2893): nothing shows their
  mails were wrong when sent.
- **For 75 patches no commit of the same subject is in either tree.** That does not show they are not applied.
  "At least seven" is a floor.

## 5. Not checked

- Whether a commit under another subject carries any of the 75.
- The weeks before 2026-12-03.
- How the patchwork bot compares a mail with a commit.
