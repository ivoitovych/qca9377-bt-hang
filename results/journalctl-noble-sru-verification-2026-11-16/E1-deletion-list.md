# E1: deletion list for the journal-scaling work area (prepared 2026-11-16; executed in part 2026-11-26)

The list was written on 2026-11-16 with nothing deleted; the file system had 46 GB free (89 percent used). Sizes are `du -sm` of the directory (MB; 1 GB = 1024 MB). "Scripts" are the committed ones on the research branch `research/journalctl-file-scaling` (`results/...`); the same files sat in the area's `bin` and `verify/bin`. The area is the work area `journalctl-scaling-20261115-work` (archived in the work-area archive of 2026-12-21).

**Laptop-derived content.** No directory below holds anything copied from the laptop's real journal. The only copies ever made (12 archived files, `verify/data/4A/real12`) were deleted at the end of the verification and listed in `results/journalctl-noble-sru-verification-2026-11-16/scripts/cleanup-4A-record.txt`. Every other data directory is synthetic, written by `systemd-journal-remote` from generated export streams (the "default install" model copies only the shape of a journal: file counts and sizes). Real-journal runs read the live files read-only with `--file=`; their results are small records holding counts, rates and digests only (`real-*.tsv`, `real-identity.txt`, `results-real*.tsv`, `host-real.tsv`, `realequiv-results*.txt`); they were not listed for deletion.

**What depended on what.** C3 (the PPA build) needs the built packages and source package (`pkg/out`) and the packaging branch (`pkg/packaging`); nothing in tiers 1 to 3 is needed for it. C4 (the second review round) might ask for a re-run: the sources of any re-run are the tier-2 data and the packages in `pkgx`, so tier 1 can always be rebuilt in minutes, tier 2 in hours.

## Tier 1: derived copies and run outputs, 17,903 MB (17.5 GB), rebuilt in minutes from tier 2 and the committed scripts

| path | MB | what | regenerate with (under `results/journalctl-noble-sru-verification-2026-11-16/` unless noted) |
|---|---|---|---|
| `verify/data/4F` | 13,522 | host-run copies of the six synthetic sets mixed-/sys-25/50/100 | `4F-host-headline-numbers/prep-4F.py` (copies from `data/noble-default/all`) |
| `verify/data/4A` | 1,409 | frozen copies: synth-seq, synth-int3m, noble-mixed25 (real12 already deleted) | `4A-frozen-dataset-equivalence/prep-4A.sh`; names and sha256 in `FIXTURE-SHA256.txt` |
| `verify/data/4B` | 129 | 16-file fixture and per-run copies for the removal tests | `4B-archived-files-under-open-reader/run4B.py` (`make_fixture`) |
| `verify/data/4D` | 289 | old-format (systemd 249), new and mixed journals | `4D-old-journal-format/inside-4D-old.sh`, `make4D.py` |
| `verify/data/4E` | 961 | five header/entry machine-ID fixtures and true-order files | `4E-imported-merged-journals/make4E.py` |
| `verify/data/4G` | 0.1 | saved public pages | not listed for deletion (tiny; source of the 4G citations) |
| `verify/vm` except the cloud image | about 1,593 | the guest's working disk, raw guest outputs, console logs | `4C-booted-noble-vm/prep-4C.sh`, `run-4C.sh`; raw guest outputs have sha256 in `OUTPUT-SHA256.txt` |

## Tier 2: base data sets, 25,698 MB (25.1 GB), regenerable in minutes to hours

| path | MB | what | regenerate with (under `results/`) |
|---|---|---|---|
| `data/inter-sets` (`int1`, `int3m`; 6,207 MB each) | 12,414 | interleaved synthetic sets, one and three machines | `journalctl-file-scaling-remaining-2026-11-16/scripts/inside-mkint.sh` |
| `data/synth` (`all` 6,401 MB) | 6,401 | sequential synthetic files (K up to 800) and size subsets | `journalctl-file-scaling-verify-2026-11-15/scripts/inside-synth.sh` |
| `data/noble-default` (`all` 5,601 MB; `mixed-*` and `sys-*` are hard links) | 5,601 | the default-install model: 100 system and 50 user files | `journalctl-noble-default-impact-2026-11-16/scripts/inside-gen-noble.sh` with `make-noble-default.py` |
| `data/inter` (`arch`, `off`) | 961 | interleaved archived and offline sets | `journalctl-file-scaling-verify-2026-11-15/scripts/inside-mkinter.sh` |
| `data/mixed` | 321 | 40 synthetic files with three header-state bytes changed | same script, `data/mixed` branch |

## Tier 3: build trees, 5,614 MB (5.5 GB), rebuilt from sources, outputs kept

| path | MB | what |
|---|---|---|
| `src/v-a` to `src/v-pgb` (15 trees of the variants a to g, e2, g2, gp, p2, pg2a, pg2b, pga, pgb) | about 3,366 | build trees of the measured variants (stock, the two commits, PR 44579, the prototypes); built binaries are in `bins/` (kept); scripts `build-all.sh`, `inside-build.sh` and the `...-remaining-` and `...-combined-2026-11-16/scripts/inside-build-*.sh` |
| `pkg/build` | about 1,400 | binary build tree of the test packages (`journalctl-sru-packaging-2026-11-16/scripts/inside-pkg-build.sh`) |
| `pkg/base819` | 848 | the unpatched 8.19 build tree |

All three tiers: 49,215 MB (48.1 GB).

## Kept (not on the list)

`pkg/out` (92 MB, the built packages and the orig tarball of 255.4-1ubuntu8.20, for C3 and for the gdb symbols of 4D); `pkg/packaging` (375 MB, packaging branch `lp-NNNNNNN-journalctl-many-files-noble`, commit `caf7477...`); `pkg/srcpkg`, `pkg/srcpkg2`; `pkg/x819`, `pkg/t-x819` (the line numbers cited in the review checks refer to them); the small `pkg/x818`, `pkg/src81x` trees and saved SRU policy pages; `pkgx` (55 MB, unpacked stock 8.19 and the 8.20 test packages; every re-run uses it); `bins` (87 MB, journalctl and libsystemd-shared of variants a to g); `src/main` and `src/ubuntu` (593 and 116 MB, the upstream clone at `101b8633c2`, `ae940730c6`, PR 44579 checks, and the Ubuntu source); the official noble cloud image (593 MB, re-download takes about 3 minutes, `fetch-cloud-image.sh`); the raw records, scripts, harness and saved tool sources (about 55 MB); top-level `*.tsv`, `*.txt`, `*.log`, `*.diff`, `callgrind-*`.

## Executed 2026-11-26 (the owner's yes of that day; log `tmp/housekeeping-20261126/delete-phase1.log`)

Removed, about 38 GB: all of tier 1 except the console logs and the cloud image; from tier 2 `data/inter-sets` and `data/noble-default` (the two sets named in decision E1); from tier 3 `pkg/build` and `pkg/base819`. Remaining then: `data/synth`, `data/inter`, `data/mixed`, `src/` (its diffs were being exported to the private backup before removal), and everything under "Kept".
