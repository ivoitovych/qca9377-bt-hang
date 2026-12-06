# The first "stock-fixed #1" (boot 6448db78), recovered from the kernel text logs (2026-12-05)

This trial ran from 2026-11-26 05:41 until the abrupt stop of 2026-12-05 13:04:49, and its closer never ran (see
`NOTE-two-trials-one-number.md`). This file is its result, recomputed from the logs as E3 #3's was. It is not a
closer row, and `results.tsv` is not changed.

**Configuration:** stock `7.0.0-44` btusb; CO-38's `bluetooth.ko` from `updates/`. The label is `stock-fixed`, and
the treatment line of today's trial reads `autosusp=Y,power=auto,wd=off,probes=off`.

## Method

**Source.** The text logs, because the journal no longer holds this boot's first days: `/var/log/kern.log.1` and
`/var/log/kern.log`, lines from 2026-11-26T05:41:00 to 2026-12-05T13:05:00. That is 64,121,285 kernel lines; the
first is 05:41:27 and the last 12:17:36, which is also the journal's last kernel line of the boot.

**The counters.** These are `bt-trial`'s own patterns (installed `/usr/local/bin/bt-trial` lines 413-424):

| counter | pattern | count |
|---|---|---|
| `sco_sent` | `opcode 0x0428` | 20 |
| `timeouts` | `command( 0x[0-9a-f]+)? tx timeout` | 0 |
| USB disconnects | `USB disconnect, device number` | 1 |

- The one USB disconnect is `usb 1-1` at 2026-12-02 14:01:54. The controller is on `usb 3-3` (`state-before.txt`),
  so it is not the controller.
- The helper is `tmp/trial-recovery-20261205/count-trial-signals.py` (git-ignored).

**The per-link table** comes from the unchanged `scripts/sco-ledger.sh`, fed the same kernel lines its own journal
query selects (`tmp/trial-recovery-20261205/extract-ledger-lines.py`, then `ledger-from-text.sh`).
- 586,271 lines matched.
- The run reads neither `/var/lib/bluetooth` nor bluetoothd, so headsets show as unknown.

## Result

```
setup                       headset             air     len27/9   streamed  outcome
2026-11-29T21:00:59.326744  (unknown device)    msbc     200595     601.80  hangup-ok 10 ms
2026-11-29T21:11:07.264746  (unknown device)    msbc      71382     214.17  hangup-ok 46 ms
2026-11-29T21:42:19.114748  (unknown device)    msbc       2452       7.38  hangup-ok 43 ms
2026-11-30T02:04:18.829761  (unknown device)    msbc       5482      16.47  hangup-ok 87 ms
2026-11-30T02:06:51.377747  (unknown device)    msbc      17415      52.27  hangup-ok 28 ms
2026-11-30T02:09:45.405767  (unknown device)    msbc     201947     605.86  hangup-ok 82 ms
2026-11-30T02:23:14.253758  (unknown device)    msbc      69492     208.50  hangup-ok 75 ms
2026-11-30T02:31:47.483754  (unknown device)    msbc       6232      18.71  hangup-ok 92 ms
2026-12-01T00:22:34.480156  (unknown device)    msbc       7627      22.92  hangup-ok 37 ms
2026-12-01T00:23:02.738162  (unknown device)    msbc       3340      10.05  hangup-ok 66 ms
2026-12-02T04:03:42.029142  (unknown device)    msbc          4      16.30  hangup-ok 78 ms
2026-12-03T11:17:11.178148  (unknown device)    msbc          4       6.61  hangup-ok 8 ms
2026-12-03T13:24:59.976150  (unknown device)    msbc          4       5.50  hangup-ok 20 ms
2026-12-03T13:27:10.060158  (unknown device)    msbc          4     246.41  hangup-ok 46 ms
2026-12-03T13:32:16.452155  (unknown device)    msbc          4      52.64  hangup-ok 12 ms
2026-12-03T13:36:01.462161  (unknown device)    msbc          4      11.73  hangup-ok 54 ms
2026-12-05T01:20:37.759143  (unknown device)    msbc          2       7.80  hangup-ok 54 ms
2026-12-05T01:22:18.475153  (unknown device)    msbc          2     359.43  hangup-ok 34 ms
2026-12-05T01:43:33.347151  (unknown device)    msbc          2     173.12  hangup-ok 25 ms
2026-12-05T01:46:56.541171  (unknown device)    msbc          4      66.61  hangup-ok 46 ms

links 20   hang-ups answered 20   timeouts 0
```

**20 SCO links, all mSBC** (the transparent-mode notify, `evt 5`), **every hang-up answered, 0 command timeouts.**
These are the first mSBC links measured on a stock kernel with the entry: BRIEF §0 said such links were "not
measured systematically". They were made with the operator's headsets in daily use, not by a test.

## Limits

- **The `len27/9` column is not reliable in this table.** The text logs drop most kernel lines during a call (see
  the cross-check below), and those lines are the per-buffer ones this column counts.
  - Corrected 2026-12-06: this item first said the column fell to 2 to 4 after 12-01 because the flooding debug
    prints were switched off that day (D-6). That was wrong: the journal still holds those lines.
  - The air mode, the hang-up outcome and the timeouts come from lines the text logs kept. The journal confirms
    them for every link it still holds.
- **The text logs can miss lines.** Measured below.
- **What this does not say:** the per-link headset names, and the closer's other fields (the probe after the trial,
  the after-state). Those are lost (see the note).

## Cross-check against the journal

`count-trial-signals.py journal` read the kernel lines of boot 6448db78 from the journal: 52,904,505 lines, from
2026-11-30T04:02:40 (the journal's oldest retained entry) to 12:17:36 on 12-05. The run took about five hours.

**The counters agree where both sources exist.**
- The journal has `sco_sent=12 timeouts=0 usb_gone=1`. The text logs have 12 SCO setups in the same span (20 minus
  the 8 before 11-30 04:02), at the same seconds, with the same single `usb 1-1` disconnect and no timeout.
- The 8 links of 11-29 21:00 to 11-30 02:31 rest on the text logs alone.

**Line counts, hour by hour,** over the 98 hours from 2026-11-30 05:00:
- The text logs hold 48,693,164 kernel lines and the journal 49,027,811. The text logs miss 0.7 %, and are never
  ahead.
- Most of the loss is in the hours with calls:

  | hour | text logs | journal |
  |---|---|---|
  | 12-05 01:00 | 215 | 203,658 |
  | 12-03 13:00 | 253 | 105,631 |
  | 12-02 04:00 | 113 | 5,529 |

  Elsewhere they miss 0 to a few lines an hour.
- **Reading:** rsyslog drops kernel lines in a burst. That is the per-buffer debug output of a voice link; the
  setup, air-mode and hang-up lines are few and survived.

The per-hour files are `tmp/trial-recovery-20261205/out/{text,journal}-per-hour.tsv` (git-ignored).
