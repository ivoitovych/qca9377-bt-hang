# Two trials share "stock-fixed #1" (recorded 2026-12-05)

Both were opened automatically at boot by `bt-trial`, with the build label `stock-fixed`, on the stock `7.0.0-44`
kernel. Neither result is stated here.

| | first trial | second trial |
|---|---|---|
| boot | `6448db78999a441e95fe0398af545d5a` | `6d1abe2fa2ee40efa25055819fba3725` |
| boot's "Linux version" line as logged by rsyslog | 2026-11-26 05:41:27 +01:00 (`kern.log.1`) | 2026-12-05 13:05:55 +01:00 (`kern.log`; the journal's first entry is 13:05:52) |
| trial opened | 2026-11-26 05:41 (this directory's creation time; read live as open on 2026-12-03) | 2026-12-05 13:05:55 (`bt-trial status`: start 1796472355, `auto=1`, `mrev_start=e96679af`) |
| ended | 2026-12-05, abrupt stop; last journal entry 13:04:49, no shutdown sequence | open when this note was written |
| row in `results.tsv` | none | not yet |

**Why the number repeated.** An abrupt stop runs no ExecStop, so the closer never wrote the first trial's row. The
open-trial record lived in `/run/bt-trial` (tmpfs) and was gone at the next boot. `bt-trial` numbers from
`results.tsv`, which has no `stock-fixed` row, so the boot gave 1 again and used this directory. The defect is
registered in `docs/STATUS.md`, "Repository health" (2026-12-05).

**The state of the first trial's evidence.**
- **Lost:**
  - the closer's own output (the after-state and its row);
  - the open-trial record (its start time, treatment fingerprint and measurement revision);
  - any journal writes not yet on disk at the stop. How many is unknown; the last kernel line was at 12:17:36.
- **Overwritten, no loss:** `state-before.txt` and `steps.log` were rewritten at 13:06 by the second trial. The new
  `state-before.txt` is byte-identical to the first trial's, as committed on 2026-12-03 (`b0ed19cb`). `steps.log` was
  empty both times.
- **Still available, from which its links could be counted later** (not done):
  - the system journal of the boot (`journalctl -b -1`, from 2026-11-30 04:00:09 only);
  - the text logs: `kern.log.1` and `syslog.1` (to 2026-11-29 01:10, also copied under D-4) and the current
    `kern.log` and `syslog` (from 11-29 01:10; to be copied after the next rotation);
  - the partial journal export `boot-6448db78.export.zst.partial` (STATUS, "Evidence storage").
  - Whether the archived raw HCI captures and the 3-hourly journal-file copies cover this boot was not checked.
- **The stop's cause is unknown.** The journal shows Bluetooth audio working at 13:04:47 and no Bluetooth error, as at
  the abrupt stops of 10-13 and 10-19.
