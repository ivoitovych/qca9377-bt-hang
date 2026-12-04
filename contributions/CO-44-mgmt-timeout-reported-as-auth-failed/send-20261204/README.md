# CO-44 send candidate of 2026-12-04 (after review round 1)

Supersedes `../send-20261123/` for sending. Nothing was sent. Neither patch has a Signed-off-by: the operator adds his
own when he sends. The round's findings, checks and decisions are in
`reviews/2026-12-04T1600Z-co44-round1-findings-and-checks.md`.

## Files

| file | what |
|---|---|
| `kernel/0001-…patch` | **Send candidate.** On bluetooth-next `add478b0177d` (12-04 tip). Diff unchanged, patch-id `63e2170f7cdfb1da7cdae5a0a8a8ef870fdab87a` (as on 11-23 and 12-03). Revised message; testing note below `---`. |
| `bluez/0001-…patch` | **Send candidate.** On BlueZ master `736384fcdc45`. Patch-id `bbaee42142c92930e8155475d0de75007ee24700`. The dependency note below `---` holds `@KERNEL_PATCH_LINK@`, to be replaced with the kernel mail's lore link on the send day. |
| `as-built/` | The two patches exactly as measured. The send candidates differ only below `---` (same patch-ids, recomputed). |
| `evidence-round1/` | `case-lines.txt` (every case run's result lines), `compare.txt` (per-tester verdicts, base vs patched), `scan-diff.txt` (KASAN/lockdep/WARN/hung-task report comparison), `img-versions/` (what each test kernel image was built from; the images are not kept), `SHA256SUMS*` of the raw files. |

The 88 raw guest logs, the build logs, the bot logs and the scripts stay in the work area of 12-03. Its off-disk copy
(`qca9377-bt-hang:work-areas-20261203/`) was brought up to date on 2026-12-04 at 18:10 and checked: 0 differences,
644 files. Their hashes are in `evidence-round1/SHA256SUMS*`.

## What changed since `send-20261123/` (round 1 and its cross-review)

- **The kernel message (findings 3 to 8):**
  - "can fail with Authentication Failed";
  - the btmon quote rewrapped;
  - "MGMT commands that report -ETIMEDOUT through mgmt_errno_status() …";
  - "The direct mapping of HCI status codes in mgmt_status_table[] is unchanged", replacing the pairing sentence.
    HCI 0x08 and 0x10 *do* change once `bt_to_errno()` has made them an errno.
  - "The wrong status reproduces in QEMU …".
- **The testing note:** "doc/tester.config, which enables KASAN and lockdep" (the file sets both, lines 63-71);
  hung-task named; "to be submitted to BlueZ separately"; the BlueZ revision named.
- **The BlueZ test (findings 1, 2, 15):**
  - `hook_drop_cmd()` drops every Write Class of Device but completes its condition once, through the existing
    `expect_hci_command_done` (this case leaves `.expect_hci_command` unset, so nothing else uses the flag). Two
    dropped commands can no longer satisfy both conditions without the MGMT reply.
  - `hciemu_add_hook() < 0` fails the case at once, in the same form as the in-tree caller at `mgmt-tester.c:12990`.
  - The commit message says what the hook does. The dependency note asks the maintainer to apply it once the kernel
    fix is in bluetooth-next.

## Measured on 2026-12-04, with test patch-id `bbaee421…`

| tree | commit | the new case, base | patched |
|---|---|---|---|
| bluetooth-next | `add478b0177d` | 0/3, Authentication Failed (0x05) | 3/3, Timeout (0x08) |
| v7.4-rc5 | `fe6ff8d5d675` | 0/3, 0x05 | 3/3, 0x08 |
| 7.3.7 | `c75c928bb4af` | 0/3, 0x05 | 3/3, 0x08 |
| 6.18.66 | `2c7bb1d0212c` | 0/3, 0x05 | 3/3, 0x08 |
| 6.12.120 | `fa3ff5a9ce6f` | 0/3, 0x05 | 3/3, 0x08 |
| 6.6.163 | `e2bb30811e06` | 0/3, 0x05 | 3/3, 0x08 |
| 6.1.193 | `1ca1436ccc68` | 0/3, 0x05 | 3/3, 0x08 |

- **Every base run** logs `Set Dev Class (0x000e): Authentication Failed (0x05)`, then `Unexpected status got
  Authentication Failed (0x05) expected Timeout (0x08)`.
- **Every patched run** logs `Set Dev Class (0x000e): Timeout (0x08)` and passes. The 3-byte reply is checked by
  `command_generic_callback()`, which fails the case on a length or content mismatch; no patched log has such a
  message.
- **bluetooth-next `add478b0177d`, all eleven testers in full on both sides:** only mgmt-tester differs, in the new
  case only (529/530 → 530/530). There was no hang.
- **The other six trees:** mgmt-tester and mesh-tester were run in full. mgmt-tester differs in the new case only, and
  mesh-tester is identical (10/10, or 8/10 on 6.6 and 6.1 on both sides).
- **The 12-03 run** (`../send-20261123/evidence/tips-20261203/`) used the same kernel diff and the same six stable and
  mainline commits. All eleven testers ran there and found no other change. Only the test's own case depends on the
  test revision, and that case was rerun here.
- **Report scan:** identical on both sides. The one non-clean line, a WARNING with lockdep in 6.1.193's mgmt-tester run,
  is on both sides and was there on 12-03.
- **The list's CI on the exact BlueZ bytes as measured:** CheckPatch, GitLint, BuildEll, BluezMake, CheckSmatch,
  bluezmakeextell, TestFunctional, IncrementalBuild and ScanBuild all PASS. The bot skips MakeCheck for this file, so
  `make check` was run separately in the bot's image: 44 tests, 43 PASS, 1 SKIP, 0 FAIL.
- **The dependency note** was added below `---` after these checks. It is not part of the commit, so GitLint and
  CheckPatch do not see it.

## Before sending (the operator's steps)

1. Refetch bluetooth-next. Check that the kernel patch still applies with `git am`, and add Signed-off-by.
2. Run the local CI checks that need the Signed-off-by.
3. Send the kernel patch.
4. Put its lore link in place of `@KERNEL_PATCH_LINK@`, then send the BlueZ patch the same day.

`Cc: stable` is not in the patch. Reviewer 1 would add it and the other four would leave it to the maintainer; it is
the operator's call.
