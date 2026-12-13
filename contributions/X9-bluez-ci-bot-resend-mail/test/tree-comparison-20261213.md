# X9: were the patches that patchwork had as new already in the tree? (2026-12-13)

The 24 mails of the survey window (2026-12-03 to 12-12) cover 94 patches. By the replay's reconstruction, 91 of
them counted as new when their mail was sent. This page compares those 91 with the trees.

**Trees, as last fetched here:** BlueZ master `a083e526e` (committed 2026-12-11 16:23 UTC), bluetooth-next
`683a8aa7362c` (2026-12-09 17:11 UTC). **Dates are commit dates.** When a commit was pushed is not recorded
anywhere we can read; a commit dated days before a mail was certainly public before it, one dated hours before it
probably was.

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

For the 12, the patch as patchwork has it against the commit: the changed lines each has that the other lacks.
The record with the patches' text is kept outside the repository (other people's patches), so this table cannot be
regenerated from the repository alone. `git patch-id` differs for all 12, which the context lines explain where the
changed lines are equal: these are other versions of the same patches.

| pull request | patch | commit | committed (UTC) | changed lines |
|---|---|---|---|---|
| 2851 | tools/test-runner: Fix TESTHOME parsing for short paths | `3229b9f12` | 12-03 20:11 | identical (2 of 2) |
| 2856 | tools/test-runner: Fix termination of the emulator | `f594af13a` | 12-03 20:11 | identical (2 of 2) |
| 2872 | tools/test-runner: Add /usr/bin paths for btmon and btvirt | `78f4282c2` | 11-23 17:52 | identical (2 of 2) |
| 2925 | a2dp: Don't suspend a sink stream on our own | `eecfd959c` | 12-01 16:19 | 1 of 19 differs on each side |
| 2926 | bap: Don't leak the io of a PA sync that failed | `2d690b7b4` | 11-25 17:03 | 2 of 6 only in the patch, 1 of 5 only in the commit (a comment's layout) |
| 2926 | bap: Close a pending PA or BIG sync when a sink session ends | `79162c108` | 11-25 17:03 | 2 of 16 only in the patch, 1 of 15 only in the commit (a comment's layout) |
| 2930 | tools/test-runner: Fix TESTHOME parsing for short paths | `3229b9f12` | 12-03 20:11 | identical (2 of 2) |
| 2930 | tools/test-runner: Fix termination of the emulator | `f594af13a` | 12-03 20:11 | identical (2 of 2) |
| 2930 | doc/test-runner: s/CONFIG_BT_HCIBTINTEL_PCIE/CONFIG_BT_INTEL… | `b22e543ae` | 12-03 20:11 | identical (5 of 5) |
| 2930 | tools/test-runner: Add arm64 support with QEMU | `8615375f6` | 12-03 20:11 | identical (64 of 64) |
| 2930 | tools/test-runner: Fix snprintf(..., "%s", NULL) with -a | `4e7502652` | 12-03 20:11 | identical (8 of 8) |
| 2930 | tools/test-runner: Fix spurious 9p root mount error | `71f224fd6` | 12-03 20:11 | identical (4 of 4) |

## 3. What this shows

- **Seven of the 24 mails said "never applied" about changes that were in the tree by commit date:** 2935 (accepted in
  patchwork the day before), 2926 (all four changes, from the previous version), 2851, 2856 and 2872 (the whole
  series, identical changed lines), 2930 (six of its seven patches) and 2925 (its one patch, one line different).
  The commits are dated between 27 hours (2851) and 15 days (2926) before the mails.
- **In six of the seven, patchwork still had the patches as new**, because the commits were made from another
  version of the series. Checking patchwork's state (pull request A's first commit) silences only the seventh,
  2935. The other six are what its second commit is for: the mail cannot say "never applied".
- **Three more series (four patches) have commits dated after their mail** (2847, 2888, 2893): nothing shows their mails were wrong when sent.
- **For 75 patches no commit of the same subject is in either tree.** That does not show they are not applied.

## 4. Not checked

- When each commit was pushed.
- Whether a commit under another subject carries any of the 75.
- The weeks before 2026-12-03.
