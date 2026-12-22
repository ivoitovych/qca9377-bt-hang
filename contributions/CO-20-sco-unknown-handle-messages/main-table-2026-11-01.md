# CO-20: the main run table of 2026-11-01 (variant A against base)

From the work area `co20-diag-20261101` (archived, see `docs/work-area-archives.md`; `results/main-table.txt` and `main-kernel-scan.txt`). Variant A (`var-a`) is the logging variant that writes the SCO data of a just-closed or last link at debug level instead of error level; the BlueZ side residue patch (`bluez-residue`) holds the research cases of the tester (inferred from the names; the patches are in the archive). Four research cases, 10 runs per case and kernel, 4-CPU guest, base against variant A; every run passed (10 of 10 in all eight rows).

Per run, counts of lines in the guest's kernel log:

| case | kernel | unknown-handle message at error level | at debug level | Bluetooth error-level lines |
|---|---|---|---|---|
| RES-Handle (the stale handle of a closed link, with a reuse) | base | 3 | 0 | 3 |
| | variant A | 0 | 3 | 0 |
| RES-Last (data after the last link closed) | base | 3 | 0 | 3 |
| | variant A | 0 | 3 | 0 |
| RES-Other (data for a handle that never existed) | base | 3 | 0 | 3 |
| | variant A | 3 | 0 | 3 |
| RES-Unknown (data for another unknown handle) | base | 3 | 0 | 3 |
| | variant A | 3 | 0 | 3 |

The totals over 10 runs are 30 for each non-zero cell (min 3, max 3 in every run); SCO receive lines at debug level are 60 (RES-Handle) and 30 (the other cases) on both kernels; suppressed lines are 0 everywhere. In RES-Handle every run reused the link (`reuses: 10`) and the received packets were 3 and 3 on each side of the reuse. The handles seen (first and second, hex): 0100/0100 in 20 runs, 0100/0000 in 40 and 0100/0101 in 20.

Reading: variant A moves exactly the lines of a just-closed link (RES-Handle, RES-Last) from error to debug level and leaves the lines for handles that were never live (RES-Other, RES-Unknown) at error level: the positive control that real corruption stays visible. The mapping of the case names to those situations is inferred from the names. The console error-line counts of the table (18 to 29 per case) are noted by the harness as indicative only, because `btmon` output interleaves. The kernel-report scan (`main-kernel-scan.txt`) was not read for this note.
