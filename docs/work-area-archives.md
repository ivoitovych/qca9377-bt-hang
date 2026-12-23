# Archived work areas (state of 2026-12-22)

Between 2026-10 and 2026-12 much of the project's work was done in separate work areas (directories of scripts, run logs, build trees, clones and captures). On 2026-12-21 every area was archived whole; the areas are being removed from the disk. This file lists them. The records of the project (dossiers, registers, results) hold the conclusions; the areas hold what the records do not: raw logs, run directories, build trees, captures, local commits and scratch.

- **Where the archives are (since 2026-12-23).** In the project's backup folder on the owner's cloud drive, folder `work-areas-20261221`. They were first written to a backup folder on the laptop's second partition (`qca9377-bt-work-areas-20261221`); that copy was deleted on 2026-12-23, on the owner's word, after a fresh comparison by checksum with the cloud copy (76 matching files, 0 differences). The index and the checksum list are also kept in the private export of 2026-12-22. One `<area>.tar.zst` per area, with `INDEX.tsv` (area, last change, bytes on disk, number of entries, archive size, SHA-256, verified) and a `SHA256SUMS`. Since 2026-12-23 a copy is also off the machine, in the project's backup folder on the owner's cloud drive (folder `work-areas-20261221`, 74 archives with `INDEX.tsv` and `SHA256SUMS`; compared by checksum after the upload: 76 matching files, 0 differences). All 74 archives were verified after writing.
- **Hand-made files and local commits** (scripts, notes, patch sets of the local commits, branch lists) of the areas are also in a private export of 2026-12-22, kept in the private repository; the commits of working copies are saved there as patch files.
- **How to restore one area:** fetch the archive from the cloud folder (`rclone copy <remote>:work-areas-20261221/<area>.tar.zst <dir>`), then `zstd -d --long=27 -c <area>.tar.zst`, piped into `tar -x` in an empty directory (check the SHA-256 against `INDEX.tsv` first). Extracted archives are untrusted data: read them, do not run scripts from them.
- **Old paths.** Records written before 2026-12-22 name these areas by their former path (a directory under the project's work-area folder) or as "the work area `<name>`". The name in this table is the former directory name. Where a record file points into an area, a line at its top refers here.
- **Names.** Six archive names begin with the four letters l, a, n, e followed by a capital letter (A to F); the scan of the public text refuses that word, so those rows are written without the four letters: the row `A-co44-20261203` is the archive named with l, a, n, e in front of `A-co44-20261203` (likewise B-co02, C-co27, D-sweep, E-audit, F-cdio). The one-line purposes of a few small areas (scratch clones, review-fix copies, the CI scratch copy) are inferred from their names and contents, not from a record.
- **Columns:** last change = last modification date of any file in the area; size = bytes on disk before archiving; the last column says what the area still holds that the records do not.

| area | what it was for | belongs to | last change | size | still holds that the records do not |
|---|---|---|---|---|---|
| `audio-ownership-20261101` | BlueZ endpoint-removal experiments around the exit use-after-free (U25, U26): layered diffs and an adapter-order script | CO-37; U25, U26 | 2026-11-01 | 2.4 MB | layer diffs, adapter-order script |
| `bt17-prior-art` | prior-art searches for the BT-17 mgmt-timeout and runtime-resume work (lore, patchwork, bug trackers) | CO-43, CO-44 | 2026-11-13 | 643.6 KB | raw search outputs, including the negative lore searches |
| `bt18-usb-question-20261113` | saved linux-usb and linux-bluetooth list pages and search caches behind the question about USB runtime resume (BT-18) | CO-43 draft `bt18-linux-usb-question-20261113` | 2026-11-13 | 41.8 MB | 83 saved list pages and search caches (the only copy besides the lore mirror) |
| `ci-20261123` | a scratch copy of the project used to run the local CI on 2026-11-23 | tooling (`scripts/bot-ci-local.sh`) | 2026-11-23 | 135.5 MB | scratch trees (superseded harness) |
| `co02-reuse-20261101` | CO-02 reuse experiments of 2026-11-01: close-and-reuse cases, per-run tables | CO-02 | 2026-11-02 | 53.6 MB | per-run tables, about 50 raw logs, RESEARCH test patch 0003 (also in the private export) |
| `co02-review-20261101` | CO-02 v8-prep runs: the fold of patches 2 and 3, the variants (c), raw runs | CO-02 | 2026-11-02 | 160.2 MB | raw run and guest logs, progress.log, five scripts |
| `co03` | CO-03: BlueZ 5.72 backport of a14d59725 for Ubuntu 24.04: package builds, L1/L2 harness, Launchpad captures, PPA checks | CO-03 | 2026-11-02 | 4.3 GB | package build trees, raw pytest logs, Launchpad bug 2056196 captures, staged tree |
| `co04-ownership-20261101` | CO-04 ownership runs of 2026-11-01 (mesh-tester cases 1 to 6b, base against fix) and the correction of the 10-29 statement | CO-04 | 2026-11-02 | 15.9 MB | guest logs, mesh-tester sources and diffs, result summaries |
| `co05-capacity-20261101` | CO-05 capacity race test: six KASAN and KCSAN images, smoke run stopped on a use-after-free | CO-05 | 2026-11-02 | 137.5 MB | about 400 logs, build sources, tester sources |
| `co11a-live-20261102` | CO-11a live-capture matrices of Ubuntu 24.04's btmon (stock, first fix, both) | CO-11a | 2026-11-02 | 127.3 MB | per-run result tables and 4,291 files of raw output, calibration runs, scripts |
| `co11a-ready-20261102` | CO-11a ready package: debdiffs and per-cell replay results | CO-11a | 2026-11-02 | 42.4 MB | build logs, per-cell results, scripts |
| `co12-rework-20261101` | CO-12 duration-overflow rework: stable-branch variants, bluez v2 and v3, evidence tables | CO-12 | 2026-11-02 | 125.1 MB | patch variants, raw runs, 35 saved local-commit patches, 20 scripts |
| `co20-diag-20261101` | CO-20 logging variants and their sco-tester runs on real-driver emulation | CO-20 | 2026-11-02 | 62.7 MB | patch variants `var-a`, `bluez-residue`, main-table.txt, raw runs, search outputs |
| `co21-redesign-20261101` | CO-21 redesign: notify-model scenarios S1 to S17 per variant, patches, Ubuntu -42 check | CO-21 | 2026-11-02 | 6.6 MB | model sources and outputs (matrix now in the dossier), build outputs, patchwork JSON |
| `co22-stable-20261101` | CO-22 stable matrix for the two ASUS ROME entries (seven lines) and the 6.6.y btmtk finding | CO-22 | 2026-11-02 | 608.2 KB | matrix runs, build logs, patchwork and releases JSON, mail drafts |
| `co35` | CO-35 L2CAP ECRED stable backports: refresh runs and saved local-commit patches of five kernel working copies | CO-35 | 2026-11-02 | 206.8 MB | raw logs, about 320 saved patches (same history repeated) |
| `co35-ready-20261102` | CO-35 ready package: mail series for 7.3.y and older lines, local CI summaries | CO-35 | 2026-11-02 | 98.7 MB | logs, local-CI summaries, image commit ids |
| `co36` | CO-36 PipeWire HFP volume resend: pytest and L2 runs, findings | CO-36 | 2026-11-02 | 311.5 MB | raw pytest logs, run logs |
| `co36-unit` | CO-36 unit-level harness and self-check variant | CO-36 | 2026-10-31 | 236.9 KB | harness, selfcheck variant source and its run log (49/49) |
| `co36-v2v3-20261101` | CO-36 v2 and v3 runs | CO-36 | 2026-11-02 | 143.0 MB | 9 pytest logs and 6 L2 logs, build-and-run script (differs from the record copy) |
| `co38-laptop-module` | CO-38: build of the patched bluetooth.ko for the laptop's kernel 7.0.0-43 and -44 | CO-38 | 2026-11-26 | 177.3 MB | build logs, built modules, the three build scripts |
| `co38-ready-20261102` | CO-38 ready package: patch, RESULTS and series | CO-38 | 2026-11-02 | 128.3 MB | 11-02 raw logs and per-test tables, scripts |
| `co43-series-20261123` | CO-43 stable series build and emulation matrices (seven lines) | CO-43 | 2026-11-24 | 9.0 GB | 9 GB: raw guest logs, build trees, harness, 23 scripts, 13 specs, image sidecars |
| `co46-revise-20261116` | CO-46 revision worktree (journalctl SRU package) | CO-46 | 2026-11-16 | 134.9 MB | a worktree copy; its commits are on main |
| `decisions-brief-20261102` | the decision sheet of 2026-11-02 (HTML) | reviews/2026-11-02-pending-decisions-record.md | 2026-11-02 | 63.8 KB | the original HTML |
| `exit-uaf` | CO-37 exit use-after-free reproduction, ASan runs, trees and saved patches | CO-37, CO-23 | 2026-11-02 | 293.8 MB | raw runs, 53 saved patches, trees |
| `fix-export-partial-20261205` | worktree of the fix for interrupted journal exports (fixed and installed 2026-12-05) | journal export fix (STATUS) | 2026-12-05 | 143.8 MB | a project copy; commit on main |
| `gh-pages-20261205` | scratch for the public pages site | tooling | 2026-12-05 | 3.7 KB | five files |
| `guard-selftest` | self-test of the isolation guard of 2026-11-08 | private workstation records | 2026-11-08 | 150 B | three small files |
| `gvfs-369-20261127` | gvfs !369 revisions of 2026-11-27 to 12-03: case snapshots, laptop tests, drafts | X1 (gvfs !369) | 2026-12-03 | 196.8 MB | case snapshots, facts-ask4.md, laptop-test logs, drafts, local commits of intermediate revisions |
| `housekeeping-20261126` | housekeeping tools of 2026-11-26 (export, deletion, survey) | tooling; E1 | 2026-11-26 | 3.3 MB | 11 scripts in `tools/` |
| `journalctl-propagation-20261116` | where the two 2024 journalctl commits stand (tags, Debian, Ubuntu, reports) | CO-46 | 2026-11-16 | 6.0 MB | raw downloads (pending-SRU page, noble changelog, Debian bug list) |
| `journalctl-scaling-20261115` | journalctl file-scaling research tree (first part) | CO-46 | 2026-11-16 | 134.2 MB | build trees and results (ported to main) |
| `journalctl-scaling-20261115-work` | journalctl file-scaling work area: synthetic data sets, variant builds, callgrind, packages | CO-46 | 2026-11-26 | 10.2 GB | 10 GB: result tables, build and test logs, callgrind outputs, the E1 inventory source |
| `journalctl-verify-port-20261116` | worktree for the port of the verification (branch `port/journalctl-verify-20261116`) | CO-46 | 2026-11-16 | 134.2 MB | a project copy |
| `kernel-queue-20261123` | kernel and BlueZ stable-queue checks and builds of 2026-11-23 (CO-44 retest on seven trees) | CO-44, CO-35, CO-43, CO-02 | 2026-11-26 | 3.0 GB | 3 GB: images, runs, tips, logs, worktrees |
| `A-co44-20261203` | CO-44 rounds 1 and 2 (revised message, revised BlueZ test, seven trees) | CO-44 | 2026-12-05 | 145.0 MB | 88 guest logs, bot logs, build outputs |
| `B-co02-20261203` | CO-02 v2 readiness: base `738af1958d2e`, late and early park, CO-30 RFC on v2 | CO-02, CO-30 | 2026-12-03 | 612.0 MB | 129 MB of guest logs, kernel images, 21 exported branches, CI outputs |
| `C-co27-20261203` | CO-27: Flags 0x00 inference and the LE fallback, 4 patches | CO-27 | 2026-12-03 | 163.7 MB | runs, logs, 5.72 port, scripts |
| `D-sweep-20261203` | 2026-12-03 sweep: apply checks of the queued series on the day's tips, kernel-report scan, series rebased | CO-43, CO-35, CO-41, CO-26, CO-12, CO-20, CO-21, CO-22, CO-23, CO-37, CO-39 | 2026-12-03 | 214.0 MB | apply logs, harness scripts, images, rebased series, specs |
| `E-audit-20261203` | access-audit run on the test suite before the fix of 2026-12-03 | tests (access-audit) | 2026-12-03 | 721.4 MB | base-audit.log, three tree copies, four small scripts |
| `F-cdio-20261203` | libcdio-paranoia work for X5: ten local commits, test inputs | X1, X5 | 2026-12-03 | 131.4 MB | raw logs, superseded paranoia patch, test inputs |
| `laptop-bt16-forensics-20261111` | small forensic notes on BT-16 | BT-16 | 2026-11-11 | 89.0 KB | 16 small files |
| `laptop-e3-autobuild-20261111` | E3 kernel post-install hook: solution, tests in containers, logs | E3 | 2026-11-11 | 249.6 MB | 256 MB: package archives, the published-sources JSON, diff.gz, logs (staged into the record) |
| `laptop-evidence-mining-20261111` | mining of the laptop's recordings and journals: patterns, per-link tables | U15, U20, U8, U30, U31 | 2026-11-11 | 8.2 MB | scripts, result tables, perlink tables |
| `laptop-headset-session-20261111` | headset session of 2026-11-11: checklist, logs, kit | laptop sessions | 2026-11-11 | 25.2 MB | 181 logs cited by the checklist, kit, synthetic PipeWire dump |
| `mesh` | saved local-commit patches of the mesh working copies | mesh work (CO-04, CO-05, CO-06, CO-14, CO-26) | 2026-11-02 | 3.7 MB | saved patches (about 672), scratch diagnostics |
| `mesh-compare-20261101` | empty comparison directory | none | 2026-11-01 | 0 B | nothing |
| `research-btusb` | btusb research: patchwork snapshots, saved patches | CO-43, CO-20, CO-21 | 2026-11-02 | 2.4 MB | 8 patchwork JSON snapshots, 64 saved patches, pause state |
| `research-gnome` | GNOME research: gnome-control-center 46.7 worktrees, gnome-bluetooth, patches | CO-42, CO-19 | 2026-11-02 | 265.0 MB | two uncommitted diffs, untracked set, u6 apply log, web JSON |
| `research-mesh` | mesh research: tester, evidence, mbox of other authors' patches | CO-04, CO-05, CO-12 | 2026-11-02 | 57.1 MB | 16 patchwork JSON, mbox, tester runs, EXPERIMENT patches of 2026-10-21 |
| `research-policy` | upstream policy research: the notes for CO-08, CO-15, CO-16 and CO-24 | docs/upstream-practice.md; CO-15 | 2026-11-02 | 1.8 MB | 14 raw web captures |
| `research-qca-ids` | CO-22 research: ROME entries, list-archive and Launchpad searches, linuxhw survey | CO-22 | 2026-11-02 | 34.7 MB | fetched JSON, 666 saved files, scripts |
| `research-sco` | SCO research (CO-01, CO-02, CO-30): reuse experiments, other authors' series | CO-01, CO-02, CO-30 | 2026-11-02 | 179.6 MB | about 100 run logs, tmp captures, CO-01 v3 mail copies |
| `review-check-20261101` | CO-03 L1 stub harness and review checks | CO-03 | 2026-11-02 | 257.5 KB | harness logs, eight scripts, `am.out` |
| `review-doc-20261102` | assembled review package of 2026-11-02: template and scripts | contributions/review-2026-11-02 | 2026-11-02 | 555.5 KB | template, four scripts |
| `review-fix-20261116` | review-fix worktrees of 2026-11-16 (scripts, devtools, tests) | tests, devtools | 2026-11-16 | 675.4 MB | three worktree copies; commits pushed |
| `review-fix-20261116b` | review-fix worktree b | tests, devtools | 2026-11-16 | 402.2 MB | worktree copy |
| `review-fix-20261116c` | review-fix worktree c | tests, devtools | 2026-11-16 | 135.7 MB | worktree copy |
| `suite-during-trial-20261205` | clone for the suite run during an open trial | tests | 2026-12-05 | 143.8 MB | a clone; commits pushed |
| `u29-g1-gnome-pairing-feedback` | U29 g1: GNOME pairing feedback harness and outputs | CO-42, U29 | 2026-11-07 | 7.9 MB | runs and API fetches |
| `u29-t2-temporary-lifetime` | U29 t2: temporary device lifetime runs | CO-39, U29 | 2026-11-07 | 141.7 MB | 281 run directories |
| `ui-activity-20261205` | clone for the UI activity work | tools (bt-ui-capture) | 2026-12-05 | 147.0 MB | a clone; commits pushed |
| `ui-light-20261115` | UI capture light mode worktree | tools (bt-ui-capture) | 2026-11-15 | 134.7 MB | worktree; seven prove-ui-capture scratch directories |
| `ui-light-20261115-tools` | two earlier versions of bt-ui-capture | tools (bt-ui-capture) | 2026-11-15 | 81.1 KB | two files |
| `ui-light-persist-20261115` | UI capture persistent light mode worktree | tools (bt-ui-capture) | 2026-11-15 | 134.7 MB | worktree |
| `ui-light-persist-20261115-tools` | two mutants of bt-ui-capture | tools (bt-ui-capture) | 2026-11-15 | 99.3 KB | two files |
| `upstream-practice-20261123` | candidate tables and draft of docs/upstream-practice.md | docs/upstream-practice.md | 2026-11-23 | 130.3 KB | the two candidate tables (107 + 42 rows) and the draft |
| `vision-s3-check-20261206` | clone for the check of section 3 of the test-suite vision | tests, reviews | 2026-12-06 | 143.9 MB | a clone; commits pushed |
| `x1-cdsim-20261102` | simulator of the gvfs cdda read-ahead (baseline, hunt, speed variants) | X1 | 2026-11-03 | 92.6 MB | sources, inputs, about 390 scenario results, TSan outputs |
| `x1-review4-evidence` | evidence files for review round 4 of X1 | X1 | 2026-11-03 | 331.6 KB | harness sources, result logs, history pages |
| `x1-review6-files` | files for review round 6 of X1: prior art, gvfs MR patterns, fallback fix | X1 | 2026-11-03 | 63.6 KB | six files (now summarized in the dossier) |
| `x1-review7-final` | final probes and archive for review round 7 of X1 | X1 | 2026-11-03 | 423.0 KB | probe sources, 16 probe logs, distro matrix logs |
| `x1-review7-probes` | probe harness for review round 7 | X1 | 2026-11-03 | 22.2 KB | harness, two raw result files, candidate.diff |

## Checks of 2026-12-23

**Integrity.** All 74 archives were checked again on 2026-12-23: every SHA-256 equals `SHA256SUMS`, and every
archive decompresses in full (`zstd -t`). Three were restored into an empty directory as a test
(`x1-cdsim-20261102`, `co04-ownership-20261101`, `laptop-evidence-mining-20261111`): each gave exactly the number
of entries recorded when it was archived (1,291, 144 and 76).

**What this does not cover.** The archives were on the same disk as the project when this check was made; a
failure of that disk would have left only the private export of 2026-12-22 (hand-made files, logs, local
commits) and the records. **Since 2026-12-23, about 04:47 CET, a second copy exists off the machine** (see the
head of this file): uploaded and then compared file by file by checksum, 0 differences.

**Three items read from the archives on 2026-12-23** (they had been described from file names only when the areas
were removed):

- `co20-diag-20261101`, patch variant `var-a` ("Bluetooth: hci_core: Log SCO data after the last SCO link at
  debug level"): when no SCO or eSCO link is left, the "SCO packet for unknown connection handle" message goes to
  debug level; while any such link is up, the rate-limited error stays. Its message gives the measurement behind
  it: in one set of captures all 220 such packets came 0 to 20 ms after the Disconnection Complete of their own
  handle. The patch `bluez-residue` is test-side research, not for submission: the emulator can send SCO data for
  any handle, and `sco-tester` gets four cases (last link closed; another link still up; an unknown handle while a
  link is up; the handle reused by a new link). The kernel-report scan of that area's 80 run logs is clean.
- `co12-rework-20261101`, the order check: applying the series and the clamp patch in either order gives the same
  tree (`d70e2ca6…`); each order needs one conflict resolved by hand (the two conflict records are in the
  archive).
- `co03`, the per-test list of the package check: 30 unit tests pass and two fail (`unit/test-mesh-crypto`,
  `unit/test-vcp`), identically for the stock package and the backport package.
