# CO-21: the per-scenario matrix of the notify model (2026-11-01 to 11-02)

The totals (16/20, 17/20, 20/20, 17/20) are in `README.md`; this file gives the matrix behind them, what the model is made of, and the id of the redesign tip. The model's sources and outputs were kept in a work area that is archived (see `docs/work-area-archives.md`, area `co21-redesign-20261101`).

## What the model is
A user-space program that links the real `btusb_notify()` and `btusb_work()` of the variant under test (original, candidate, redesign, redesign keyed on `conn->setting`; each with or without the status guard of another author's patch 6/6, "`!status &&`") to a scripted core that imitates the order in which `net/bluetooth` (bluetooth-next `42b8c2d72926`) changes a connection and calls `hdev->notify()`: `hci_conn_add()` adds to the hash (SCO count up) without a notification for SCO and eSCO; `hci_sync_conn_complete_evt()` sets connected on status 0 (the redesign's core patch also keeps the event's air mode) or closed on a failure, then sends the enable notification from the event's air mode, for a failure too unless guarded, then deletes the connection on failure; `hci_conn_del()` takes the connection out of the hash and `hci_conn_cleanup()` sends the disable notification if the connection's setting says CVSD or transparent. A pending work item is not queued twice; with "hold" on, notifications do not run the worker until a flush, which models the worker running later than the notifications. The expected alternate setting is computed from the links actually up and the air mode actually on air: any transparent link means alternate 1 (no alternate 6 here; alternate 3 needs the ALT3 flag and an MTU of at least 72), otherwise n CVSD links give alternates 2, 4, 5 for n = 1, 2, 3 or more, and no link gives alternate 0 with no isochronous transfers. Sources (`scenarios.c`, `prelude.h`, the setting-selection source and `run-model.py`) and all outputs are in the work-area archive.

## Matrix
Cell = verdict, then final alternate over expected alternate (all "0/0" here: every scenario ends with no link). W = steps with a link up on a wrong alternate or without bandwidth; I = steps streaming with no link up (benign). Run 2026-11-01 on the model's version 1.

| scenario | orig | orig+guard | candidate | candidate+guard | redesign | redesign+guard | redesign by setting |
|---|---|---|---|---|---|---|---|
| S1 one mSBC link | ok | ok | ok | ok | ok | ok | ok |
| S2 mSBC; ACL/LE deleted while setup pending | BAD W1 | BAD W1 | ok | ok | ok | ok | ok |
| S3 CVSD; ACL/LE added while setup pending | BAD W1 | BAD W1 | ok | ok | ok | ok | ok |
| S4 two CVSD, first down then second | BAD W1 | BAD W1 | ok | ok | ok | ok | ok |
| S5 two mSBC, first down then second | BAD W1 | BAD W1 | ok | ok | ok | ok | ok |
| S6 mSBC up; second mSBC setup fails | BAD W1 | ok | ok | ok | ok | ok | ok |
| S7 CVSD up; mSBC setup pending when CVSD goes down; then up | BAD W1,I1 | BAD W1,I1 | ok I1 | ok I1 | ok | ok | ok |
| S8 CVSD up; transparent second setup fails | BAD W1 | ok | BAD W1 | ok | ok | ok | ok |
| S9 CVSD + transparent up; CVSD removed first | BAD W1 | BAD W1 | ok | ok | ok | ok | ok |
| S10 CVSD + transparent up; transparent removed first | BAD W1 | BAD W1 | BAD W1 | BAD W1 | ok | ok | ok |
| S11 setup started, cancelled, started again | ok | ok | ok | ok | ok | ok | ok |
| S11b CVSD setup cancelled, transparent setup at once; the abandoned one completes on it | ok | ok | ok | ok | ok | ok | BAD W1 |
| S12 two CVSD links up before the worker runs | BAD W1 | BAD W1 | ok | ok | ok | ok | ok |
| S12b CVSD and transparent up before the worker runs | BAD W2 | BAD W2 | BAD W1 | BAD W1 | ok | ok | ok |
| S13 CVSD down then transparent up before the worker runs | BAD W2,I1 | BAD W2,I1 | ok I1 | ok I1 | ok | ok | ok |
| S14 mSBC ends while a second setup is pending; it fails | ok I1 | ok I1 | ok I1 | ok I1 | ok | ok | ok |
| S15a two CVSD; hang up the second, then the first | BAD W1 | BAD W1 | ok | ok | ok | ok | ok |
| S15b two mSBC; hang up the second, then the first | BAD W1 | BAD W1 | ok | ok | ok | ok | ok |
| S16 incoming mSBC (deferred accept, `conn->setting` left 0) | ok | ok | ok | ok | ok | ok | BAD W1 |
| S17 mSBC up; a second connect overwrites its `conn->setting`; second headset CVSD | BAD W2 | BAD W2 | BAD W2 | BAD W2 | ok | ok | BAD W2 |
| total ok of 20 | 5 | 7 | 16 | 17 | 20 | 20 | 17 |

Reading: the candidate fails S8, S10, S12b and S17 (S8 only without the guard); the redesign passes all; keying the redesign on `conn->setting` instead of the air mode kept in the link fails S11b, S16 and S17, which is the likely reason the redesign stores the air mode the link came up with (inferred, not stated in the work area). Limits: the model covers orders of events and link states, not timing relative to the real workqueue, and a failed `usb_set_interface()` is as before; no hardware run is behind these cells.

## The redesign tip
The redesign's local commits were on the branch `co21-redesign/live-links` of the kernel working copy, tip `f5cdb7fda6f0e1dbf40cc1c7a269f1d5ad351f3d`; the patches (core patch "Keep the air mode of SCO links that came up" and the btusb patch "Pick the SCO alternate setting from the links that are up") are in `patches-v0` of the work area and in this dossier. The saved local-commit patches of that working copy are in the work-area archive and the private export.
