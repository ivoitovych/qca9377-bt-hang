# CO-44 send candidate of 2026-12-05 (after review round 2)

Supersedes `../send-20261204/` for sending. Nothing was sent. Neither patch has a Signed-off-by: the operator adds his
own when he sends. The round's findings and decisions are in `reviews/2026-12-05T0815Z-co44-round2-findings-and-checks.md`.

| file | what |
|---|---|
| `kernel/0001-…patch` | **Send candidate.** The diff is unchanged (patch-id `63e2170f7cdfb1da7cdae5a0a8a8ef870fdab87a`, on bluetooth-next `add478b0177d`). The message's K3 sentence names the `mgmt_status()` path. The testing note says which version of the test ran where, and that hung-task detection was added to `tester.config`. |
| `bluez/0001-…patch` | **Send candidate.** Patch-id `2653a1e97353c8c3945b9b3ba8a50cc68ee34e9d` on BlueZ `736384fcdc45`. It differs from round 1's `bbaee421…` by two blank lines (BlueZ style rule M1) and a one-line comment. The dependency note below `---` holds `@KERNEL_PATCH_LINK@`. |
| `as-built/0001-…patch` | The test exactly as exported, without the note below `---` (same patch-id). |
| `evidence-round2/case-lines.txt` | Every result line of the six runs of the case with the revised test. |
| `evidence-round2/summary.txt` | The BlueZ bot's nine checks on the exact mailed bytes. |

## Re-measured on 2026-12-05 with test patch-id `2653a1e9…`

- **The same compiled code as round 1.** Both versions were compiled with the Makefile's flags minus the sanitizer
  options and with `-g0`. The two `mgmt-tester.o` objects are byte-identical (SHA-256 `5dcd7f774876f655…` for both).
  - With the sanitizer build, `.text` is identical (1,360,529 bytes).
  - Four other sections differ only because the sanitizer embeds source line numbers, which shift by 3.
- **The case on bluetooth-next `add478b0177d`:**
  - **Base:** 0 of 3 passed. Each run logs `Set Dev Class (0x000e): Authentication Failed (0x05)`, then `Unexpected
    status got Authentication Failed (0x05) expected Timeout (0x08)`.
  - **Patched:** 3 of 3 passed, with `Set Dev Class (0x000e): Timeout (0x08)`, in 2.05 to 2.06 s.
  - The kernels were rebuilt as in round 1, with the same config SHA-256 `421d3b7603d4…`.
- **The BlueZ bot, on the exact mailed bytes:** all nine checks pass (CheckPatch, GitLint, BuildEll, BluezMake,
  CheckSmatch, bluezmakeextell, TestFunctional, IncrementalBuild, ScanBuild). The bot skips MakeCheck for this file,
  and `make check` run separately gives 44 tests: 43 PASS, 1 SKIP, 0 FAIL.
- **The seven-tree results of 12-04** (`../send-20261204/`) still describe this test's behaviour, since its compiled
  code is the same.

The raw guest logs, the build objects with their hashes, and the scripts stay in the work area of 12-03. Its Drive
copy was brought up to date on 2026-12-05 at 08:56 (0 differences, 716 files).

## Before sending (the operator's steps)

1. Refetch bluetooth-next. Check that the kernel patch still applies with `git am`, and add Signed-off-by.
2. Run the local CI checks that need the Signed-off-by.
3. Send the kernel patch.
4. Put its lore link in place of `@KERNEL_PATCH_LINK@`, then send the BlueZ patch the same day.

`Cc: stable` is the open question of the research document
(`reviews/2026-12-05T0300Z-co44-complete-record-and-stable-research.md`).

## Additional checks recorded 2026-12-22

- `make check` for `tools/mgmt-tester.c`: the list bot's checks skip MakeCheck for this file, so it was run separately in the bot's image on a clean clone of the commit the patch makes (BlueZ master `736384fcdc45`): TOTAL 44, PASS 43, SKIP 1, FAIL 0, ERROR 0, for the round-1 test (patch-id `bbaee42142c9`) and the final test (patch-id `2653a1e97353`).
- Why the sanitizer builds of round 1 and round 2 differ although the code is the same: the stripped binaries have the same `.text` (1,360,529 bytes); only `.note.gnu.build-id`, `.rodata`, `.data` and `.rela.dyn` differ, because the sanitizer build stores source line numbers as data (for example `param:13188` against `param:13191`, +3 after the three added lines). A build without `-fsanitize` and with `-g0` gives byte-identical objects.
- A first revision of the round-1 test that removed the hook with `hciemu_del_hook` was built and never run on a kernel; it was dropped for the persistent hook.
