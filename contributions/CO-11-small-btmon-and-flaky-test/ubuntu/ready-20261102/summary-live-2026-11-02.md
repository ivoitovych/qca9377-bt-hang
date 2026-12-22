# CO-11a: the live-capture runs of 2026-11-02 (per-variant tables)

Written 2026-12-22 from the work area `co11a-live-20261102` (archived, see `docs/work-area-archives.md`); the summary lines of this run are in `results-2026-11-02-ready.md` ("0 aborts in 264 live runs", the replay of three archives). This file keeps the per-variant tables.

What was run: Ubuntu 24.04's btmon 5.72 rebuilt in a container with the package's flags (variants: `stock`, `fix1` = the first upstream fix only, `both` = both fixes; `archive` = Ubuntu's own binary as control in the default run), reading live from an emulated controller in a QEMU guest (one run takes about 6 s), at the terminal widths in each table ("piped" = output to a pipe). Scenarios: `real` (the process names of the real tools) and `long` (long process names, which lengthen the `comm[pid]: ` prefix); `real5` in the pid5 run. Exit 134 is the abort ("buffer overflow detected"). The notation `134x5` means exit 134 in 5 of 5 runs.
- Calibration (07:50 to 07:53 CET): `calib` 12 rows (1 run, variants stock, fix1, both, widths 80 and piped, both scenarios) and `calib2` 4 rows, to check the harness before the matrices.
- `live-default` (07:54 to 08:17): 5 runs, default btmon options, widths 60, 80, 100, 120, 200, piped, 240 rows, 50 aborts; 7-digit `comm[pid]: ` lines in the runs that exited 0: 85 to 95 per run.
- `live-time` (08:17 to 08:47): options `-T` and `-t`, 360 rows, 95 aborts.
- `live-aged` (08:47 to 08:53): the guest clock moved by 100,000 s (about 28 hours of uptime), 3 runs, widths 60, 70, 80, piped, scenarios `real` and `long`, 72 rows, 33 aborts.
- `live-pid5` (08:53 to 09:06): scenario `real5` (five-digit pids, `-T` and default), 180 rows, 25 aborts.
- Replay of archived captures (medium: one capture 07:54 to 07:55; large: four captures 07:55 to 08:05) ran beside the live default job; its summary is `summary-replay.md` of the work area (not copied; its totals are in `results-2026-11-02-ready.md`).
- Total of the four live matrices: 852 rows, 203 aborts, none with both fixes (the "264 live runs with both fixes: 0 aborts" of the ready results counts only the `both` rows of the matrices).
- The non-zero exits all have the one stderr line `*** buffer overflow detected ***: terminated`.

## live-default (out/live-default/results.tsv; job jobs/live-default.json)
$ python3 -I scripts/summarize.py live out/live-default/results.tsv

### scenario long, btmon options -
| width | archive | stock | fix1 | both |
|---|---|---|---|---|
| 60 | 134x5 | 134x5 | 134x5 | 0x5 |
| 80 | 134x5 | 134x5 | 0x5 | 0x5 |
| 100 | 0x5 | 0x5 | 0x5 | 0x5 |
| 120 | 0x5 | 0x5 | 0x5 | 0x5 |
| 200 | 0x5 | 0x5 | 0x5 | 0x5 |
| piped | 134x5 | 134x5 | 0x5 | 0x5 |

### scenario real, btmon options -
| width | archive | stock | fix1 | both |
|---|---|---|---|---|
| 60 | 134x5 | 134x5 | 134x5 | 0x5 |
| 80 | 0x5 | 0x5 | 0x5 | 0x5 |
| 100 | 0x5 | 0x5 | 0x5 | 0x5 |
| 120 | 0x5 | 0x5 | 0x5 | 0x5 |
| 200 | 0x5 | 0x5 | 0x5 | 0x5 |
| piped | 0x5 | 0x5 | 0x5 | 0x5 |

non-zero exits by first stderr line:
  exit 134 x50: *** buffer overflow detected ***: terminated
7-digit 'comm[pid]: ' lines in runs that exited 0: 85 to 95 per run
rows: 240

$ python3 -I scripts/lastlines.py out/live-default   (last record header received before each pty abort)
5x	long	-	archive	60	= New Index: 00:A.. (Primary,Virtual,hci0)  [hci0]
5x	long	-	archive	80	= New Index: <emulated address> (Primary,Virtual,hci0)           [hci0]
5x	long	-	fix1	60	bluetoothd-long[PID]: = Terminating
5x	long	-	stock	60	= Index Info: 00:.. (The Linux Foundation)  [hci0]
5x	long	-	stock	80	= Index Info: <emulated address> (The Linux Foundation)          [hci0]
5x	real	-	archive	60	= New Index: 00:A.. (Primary,Virtual,hci0)  [hci0]
5x	real	-	fix1	60	bluetoothd[PID]: = Terminating
5x	real	-	stock	60	= Index Info: 00:.. (The Linux Foundation)  [hci0]

## live-time (out/live-time/results.tsv; job jobs/live-time.json)
$ python3 -I scripts/summarize.py live out/live-time/results.tsv

### scenario long, btmon options -T
| width | stock | fix1 | both |
|---|---|---|---|
| 60 | 134x5 | 134x5 | 0x5 |
| 80 | 134x5 | 134x5 | 0x5 |
| 100 | 134x5 | 0x5 | 0x5 |
| 120 | 0x5 | 0x5 | 0x5 |
| 200 | 0x5 | 0x5 | 0x5 |
| piped | 134x5 | 134x5 | 0x5 |

### scenario long, btmon options -t
| width | stock | fix1 | both |
|---|---|---|---|
| 60 | 134x5 | 134x5 | 0x5 |
| 80 | 134x5 | 0x5 | 0x5 |
| 100 | 0x5 | 0x5 | 0x5 |
| 120 | 0x5 | 0x5 | 0x5 |
| 200 | 0x5 | 0x5 | 0x5 |
| piped | 134x5 | 0x5 | 0x5 |

### scenario real, btmon options -T
| width | stock | fix1 | both |
|---|---|---|---|
| 60 | 134x5 | 134x5 | 0x5 |
| 80 | 134x5 | 0x5 | 0x5 |
| 100 | 0x5 | 0x5 | 0x5 |
| 120 | 0x5 | 0x5 | 0x5 |
| 200 | 0x5 | 0x5 | 0x5 |
| piped | 134x5 | 0x5 | 0x5 |

### scenario real, btmon options -t
| width | stock | fix1 | both |
|---|---|---|---|
| 60 | 134x5 | 134x5 | 0x5 |
| 80 | 134x5 | 0x5 | 0x5 |
| 100 | 0x5 | 0x5 | 0x5 |
| 120 | 0x5 | 0x5 | 0x5 |
| 200 | 0x5 | 0x5 | 0x5 |
| piped | 134x5 | 0x5 | 0x5 |

non-zero exits by first stderr line:
  exit 134 x95: *** buffer overflow detected ***: terminated
7-digit 'comm[pid]: ' lines in runs that exited 0: 85 to 95 per run
rows: 360

$ python3 -I scripts/lastlines.py out/live-time   (last record header received before each pty abort)
5x	long	-T	fix1	60	= Index Info: 00:AA:0..   [hci0]
5x	long	-T	fix1	80	bluetoothd-long[PID]: = Terminating
5x	long	-T	stock	100	bluetoothd-long[PID]: = sap-server: Operation not permitt..   [hci0]
1x	long	-T	stock	60	btmon-stock[1058]: = Note: B..
1x	long	-T	stock	60	btmon-stock[1632]: = Note: B..
1x	long	-T	stock	60	btmon-stock[2206]: = Note: B..
1x	long	-T	stock	60	btmon-stock[2780]: = Note: B..
1x	long	-T	stock	60	btmon-stock[483]: = Note: Bl..
5x	long	-T	stock	80	= Index Info: 00:AA.. (The Linux Foundation)  [hci0]
5x	long	-t	fix1	60	= Index Info: <emulated address>      [hci0]
5x	long	-t	stock	60	= New Inde.. (Primary,Virtual,hci0)  [hci0]
5x	long	-t	stock	80	= New Index: <emulated address> (Primary,Virtual,hci0)    [hci0]
5x	real	-T	fix1	60	= Index Info: 00:AA:0..   [hci0]
1x	real	-T	stock	60	btmon-stock[1348]: = Note: B..
1x	real	-T	stock	60	btmon-stock[1922]: = Note: B..
1x	real	-T	stock	60	btmon-stock[200]: = Note: Bl..
1x	real	-T	stock	60	btmon-stock[2496]: = Note: B..
1x	real	-T	stock	60	btmon-stock[774]: = Note: Bl..
5x	real	-T	stock	80	= Index Info: 00:AA.. (The Linux Foundation)  [hci0]
5x	real	-t	fix1	60	bluetoothd[PID]: = Terminating
5x	real	-t	stock	60	= New Inde.. (Primary,Virtual,hci0)  [hci0]
5x	real	-t	stock	80	= New Index: <emulated address> (Primary,Virtual,hci0)    [hci0]

## live-pid5 (out/live-pid5/results.tsv; job jobs/live-pid5.json)
$ python3 -I scripts/summarize.py live out/live-pid5/results.tsv

### scenario real5, btmon options -
| width | stock | fix1 | both |
|---|---|---|---|
| 60 | 134x5 | 0x5 | 0x5 |
| 80 | 0x5 | 0x5 | 0x5 |
| 100 | 0x5 | 0x5 | 0x5 |
| 120 | 0x5 | 0x5 | 0x5 |
| 200 | 0x5 | 0x5 | 0x5 |
| piped | 0x5 | 0x5 | 0x5 |

### scenario real5, btmon options -T
| width | stock | fix1 | both |
|---|---|---|---|
| 60 | 134x5 | 134x5 | 0x5 |
| 80 | 134x5 | 0x5 | 0x5 |
| 100 | 0x5 | 0x5 | 0x5 |
| 120 | 0x5 | 0x5 | 0x5 |
| 200 | 0x5 | 0x5 | 0x5 |
| piped | 134x5 | 0x5 | 0x5 |

non-zero exits by first stderr line:
  exit 134 x25: *** buffer overflow detected ***: terminated
7-digit 'comm[pid]: ' lines in runs that exited 0: 0 to 0 per run
rows: 180

$ python3 -I scripts/lastlines.py out/live-pid5   (last record header received before each pty abort)
4x	real5	-	stock	60	= Index Info: 00:.. (The Linux Foundation)  [hci0]
1x	real5	-	stock	60	= New Index: 00:A.. (Primary,Virtual,hci0)  [hci0]
5x	real5	-T	fix1	60	= Index Info: 00:AA:0..   [hci0]
1x	real5	-T	stock	60	btmon-stock[1082]: = Note: B..
1x	real5	-T	stock	60	btmon-stock[1372]: = Note: B..
1x	real5	-T	stock	60	btmon-stock[214]: = Note: Bl..
1x	real5	-T	stock	60	btmon-stock[503]: = Note: Bl..
1x	real5	-T	stock	60	btmon-stock[793]: = Note: Bl..
5x	real5	-T	stock	80	= Index Info: 00:AA.. (The Linux Foundation)  [hci0]

## live-aged (out/live-aged/results.tsv; job jobs/live-aged.json)
$ python3 -I scripts/summarize.py live out/live-aged/results.tsv

### scenario long, btmon options -
| width | stock | fix1 | both |
|---|---|---|---|
| 60 | 134x3 | 134x3 | 0x3 |
| 80 | 134x3 | 0x3 | 0x3 |
| piped | 134x3 | 0x3 | 0x3 |
| 70 | 134x3 | 134x3 | 0x3 |

### scenario real, btmon options -
| width | stock | fix1 | both |
|---|---|---|---|
| 60 | 134x3 | 134x3 | 0x3 |
| 80 | 134x3 | 0x3 | 0x3 |
| piped | 134x3 | 0x3 | 0x3 |
| 70 | 134x3 | 0x3 | 0x3 |

non-zero exits by first stderr line:
  exit 134 x33: *** buffer overflow detected ***: terminated
7-digit 'comm[pid]: ' lines in runs that exited 0: 87 to 95 per run
rows: 72

$ python3 -I scripts/lastlines.py out/live-aged   (last record header received before each pty abort)
3x	long	-	fix1	60	bluetoothd-long[PID]: = Battery Provi..
3x	long	-	fix1	70	bluetoothd-long[PID]: = Terminating
3x	long	-	stock	60	= New Index: 00:A.. (Primary,Virtual,hci0)  [hci0]
3x	long	-	stock	70	= New Index: 00:AA:01:00:00.. (Primary,Virtual,hci0)  [hci0]
3x	long	-	stock	80	= New Index: <emulated address> (Primary,Virtual,hci0)           [hci0]
3x	real	-	fix1	60	bluetoothd[PID]: = Terminating
3x	real	-	stock	60	= New Index: 00:A.. (Primary,Virtual,hci0)  [hci0]
3x	real	-	stock	70	= New Index: 00:AA:01:00:00.. (Primary,Virtual,hci0)  [hci0]
3x	real	-	stock	80	bluetoothd[PID]: = Bluetooth daemon

