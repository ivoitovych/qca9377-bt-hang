# CO-44 on the tips of 2026-12-03: base against patched, every CI tester, every affected line

The same method as `tips-20261127/README.md`: one base and one patched image per tree, the new case 3 times, all eleven
testers of the Bluetooth kernel CI in full on both sides, the cases after each hang run separately, and the list's CI run
locally on the exact files. QEMU only (and the CI bot's own container). Nothing was sent. The work area is written
`<work area>`; its scripts are in `<work area>/tmp/`.

Every claim below is marked **measured** (a command in this area gave it), **quoted** (copied from a file) or
**inferred**.

## Trees (measured: `tips.txt`)

| tree | commit |
|---|---|
| bluetooth-next | `738af1958d2e7205008ca818352199ae8e454509` (kernel string 7.3.0-18291-g738af1958d2e) |
| mainline, latest tag v7.4-rc5 | `fe6ff8d5d675c01793b9f051d16055dd4aa75244` |
| 7.3.7 | `c75c928bb4af01748aa107d9fb254e7ac79c49a9` |
| 6.18.66 | `2c7bb1d0212c23234a9f85123eb7a36eecc76776` |
| 6.12.120 | `fa3ff5a9ce6f5ada4510bda0d8b891018a0be4b7` |
| 6.6.163 | `e2bb30811e063ce0db964484357973b855b06572` (same as 2026-11-27) |
| 6.1.193 | `1ca1436ccc68275d0b43b6a730b3940fcc46b7c2` (same as 2026-11-27) |
| BlueZ master | `736384fcdc45dc343c8109317510f4e2a31bd7fb` plus the package's test |

- Mainline `master` was `d06ce6f1eb5e…` when `git ls-remote` was run; it was not tested. As on 11-27 the latest tag is used.
- Images (`img/*.versions`): BlueZ's `doc/tester.config` plus the hung-task fragment (KASAN, lockdep), gcc 13.3.0, built
  one at a time under `nice -n 10 ionice -c 2 -n 7` with `-j6`.
  The `.versions` files name BlueZ `d47c67b52d7a`, which is the local commit that carries the test on top of `736384fcdc45`.

## Step 2: regeneration (measured: `logs/check-apply.txt`, `regen/`)

- **Kernel patch, patch-id (`git patch-id --stable`):** package `63e2170f7cdfb1da7cdae5a0a8a8ef870fdab87a`; regenerated
  on bluetooth-next `738af1958d2e` with `git am` then `git format-patch -1 --base=738af1958d2e`:
  `63e2170f7cdfb1da7cdae5a0a8a8ef870fdab87a`. Equal. No conflict.
- **Differences between the package file and the regenerated file:** the `From <sha>` line, the `index` line (blob ids of
  the new base), `base-commit:`, and the testing note, which is below `---` and so is not part of the commit that
  `git am` keeps (the note is mail text and stays in the package file). The diff itself is the same.
- **BlueZ test:** package `21bec9e9d68efd33e6c7483add13ce4a24f63936`; regenerated on BlueZ master `736384fcdc45`:
  `21bec9e9d68efd33e6c7483add13ce4a24f63936`. Equal. Applies with no offset (`patch(1)` dry run). `git am` drops
  `[PATCH BlueZ]` from the subject; a send needs `--subject-prefix="PATCH BlueZ"` again, as on 11-23.
- **Kernel patch against all seven trees:** `git apply --check` passes on every tree. `patch(1)` reports no offset on
  next, mainline and 7.3.7, and offsets of 2 lines on 6.18.66, 1 line on 6.12.120, and 2 lines on 6.6.163 and 6.1.193.

## Results (measured: `compare.txt`, `progress.log`, `runs/`)

- **The new case, "Set Device Class - Timeout 1":** base 0 of 3, patched 3 of 3, on all seven trees.
- **Every other case:** the same verdict on both sides, on every tree and tester. Of 151 base/patched log pairs
  (77 full-tester pairs, 74 after-hang pairs), 144 have 0 differing cases; the other 7 are the mgmt-tester full runs,
  where the only differing case is the new one. In full mgmt-tester the patched side passes exactly one case more
  on each tree:

  | tree | base | patched |
  |---|---|---|
  | next | 529 | 530 |
  | main (v7.4-rc5) | 524 | 525 |
  | 7.3.7 | 521 | 522 |
  | 6.18.66 | 512 | 513 |
  | 6.12.120 | 479 | 480 |
  | 6.6.163 | 476 | 477 |
  | 6.1.193 | 469 | 470 |

  Totals are 530 cases (6.1: 527 listed, 3 not run), 13 in rfcomm-tester and 152 in l2cap-tester on next, main and 7.3.
  (BlueZ master gained two rfcomm cases and eight l2cap cases since 11-27.)
- **Hangs, on both sides alike** (the same cases as on 2026-11-27):
  - l2cap-tester in "L2CAP Ext-Flowctl Server - Accept 2 Close 1" on 6.18, 6.12 and 6.6;
  - iso-tester in "ISO Broadcaster Receiver Defer Get BASE - Success" on 6.12.
- **The cases after the hangs**, one per guest on both sides (`lists/`): 74 case pairs (22 l2cap on each of 6.18, 6.12 and
  6.6, 8 iso on 6.12), 0 differences. The failures there are the same on both sides.
- **Reports** (`report-scan*.txt`, `scan-diff.txt`; only presence and counts were compared, not contents): identical on
  both sides file by file, with one exception. `next-base-rfcomm-full.log` has one lockdep report ("possible circular
  locking dependency", `rfcomm_mutex` / `hci_cb_list_lock` / `hdev->lock`; WARNING=1 lockdep=1 call-trace=1). Its patched
  twin is clean. It is on the base side, so it is not caused by the patch. **Reruns** (`runs-extra/`, `progress.log`):
  rfcomm-tester on next, 4 more times on each side, 13 of 13 passed every time and no lockdep report. So it is an
  intermittent report in bluetooth-next's RFCOMM/HCI code on the base image (**inferred**: a race, since it did not
  recur in 4 runs; not investigated further, no mgmt code is in its chain). It is a candidate to register separately.
  Everything else non-clean is the same on both sides: hung-task reports in the four hung runs, and on 6.1.193 a
  KASAN/BUG report in iso-tester and sco-tester, plus a WARNING/lockdep in mgmt-tester; on 6.12.120 iso-tester has a
  WARNING and lockdep reports.

## The list's CI, run locally (`bot/`)

The project's `scripts/bot-ci-local.sh` (the bot's own code in its own image `bluez-action-ci:60348956fc7b`) on the
exact package files, kernel patch on bluetooth-next `738af1958d2e` and BlueZ `736384fcdc45`, with history since 2021-10-01
for VerifyFixes. The script at the project checkout used starts its container without CPU limits; the container was
limited afterwards with `docker update --cpu-shares 256 --cpus 3` (`progress.log`, `tmp/limit-containers.sh`).

- **Kernel patch, patched side (measured, `bot/bot-co44-k/patched/`):**
  - **PASS:** SubjectPrefix, BuildKernel, CheckAllWarning, CheckSparse, BuildKernel32, CheckKernelLLVM, TestRunnerSetup,
    TestRunner_mgmt-tester (529/529), TestRunner_mesh-tester (10/10), IncrementalBuild.
  - **FAIL only on the missing Signed-off-by:** CheckPatch (quoted: "ERROR: Missing Signed-off-by: line(s)", "1 errors,
    0 warnings, 0 checks"), VerifySignedoff ("author Signed-off-by missing", "committer Signed-off-by missing"), GitLint
    ("Body does not contain a 'Signed-off-by' line").
  - **VerifyFixes FAIL:** the target `161510ccf91c` resolves; the one problem is "empty lines surround the Fixes tag".
    As on 11-27 it matches because the unsigned message ends with the Fixes line (**inferred** from the script, not run
    on a signed file; with the operator's Signed-off-by directly under it, it cannot match).
- **Kernel patch, base side (measured, `bot/bot-co44-k-base/base/`):** BuildKernel, CheckAllWarning, CheckSparse,
  BuildKernel32, CheckKernelLLVM, TestRunnerSetup, TestRunner_mgmt-tester and TestRunner_mesh-tester all PASS. The bot's
  own mgmt-tester run is 529/529 on both sides (it uses BlueZ master without our test, so the new case is not in it),
  mesh-tester 10/10 on both, `bot/compare-*.txt`: 0 differing cases; both sides' tester logs are clean in
  `bot/kernel-report-scan.txt`.
- **BlueZ test (measured, `bot/bot-co44-bluez-par/patched/`), patched side:** CheckPatch, GitLint, BuildEll, BluezMake,
  CheckSmatch, bluezmakeextell, TestFunctional (on the next base image), IncrementalBuild and ScanBuild all PASS (nine
  of nine). The BlueZ base side was started and stopped at 07:45 (cut-off passed, the BlueZ test has no base-side
  comparison that matters: ScanBuild compares the patched tree with itself, per `docs/tooling-index.md`).
- A duplicate BlueZ run started by the first wrapper (`bot-co44-bluez`) after 07:30 was stopped at once and is not used.

## Not done

- No hardware. Kernels 5.15 and 5.10 (the `Fixes:` commit `161510ccf91c` is not in them, from 11-27's check, not repeated).
- `checkpatch.pl --strict --no-tree --no-signoff` on the package file was not run separately; the bot's CheckPatch above
  is the same script.
- Mainline master (`d06ce6f1eb5e…`) beyond v7.4-rc5 was not tested.

## Proposed testing note for below `---`

```
Tested in QEMU with BlueZ's doc/tester.config plus KASAN and lockdep, and a
new mgmt-tester case, "Set Device Class - Timeout 1", sent to BlueZ
separately: its emulated controller drops Write Class of Device. Without
this patch the case gets Authentication Failed in 3 of 3 runs, and with
this patch alone it passes 3 of 3, on bluetooth-next 738af1958d2e,
v7.4-rc5, 7.3.7, 6.18.66, 6.12.120, 6.6.163 and 6.1.193. In the eleven
testers of the Bluetooth kernel CI, run in full on both sides, no other
case changed on any of these kernels, and the patch added no KASAN,
lockdep or WARN report.
```

(The last clause is stated for the patched side: the one lockdep report seen on the next base image, in rfcomm-tester,
did not recur in 4 reruns and is absent from the patched twin; it is not in the patch's code path.)

## Files

`tips.txt`, `logs/check-apply.txt`, `regen/`, `img/*.versions` (images themselves are not kept),
`runs/` (all guest logs), `runs-extra/` (the rfcomm reruns), `lists/`, `compare.txt`, `report-scan*.txt`,
`scan-diff.txt`, `bot/`, `progress.log`, `tmp/` (scripts), `SHA256SUMS`, `SHA256SUMS-runs`,
`SHA256SUMS-runs-extra`, `SHA256SUMS-images`.
