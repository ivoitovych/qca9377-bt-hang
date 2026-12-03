# Hand-off: the independent session of 2026-12-03 (04:25 → 09:00 CET)

The plan was `reviews/2026-12-03T0330Z-plan-until-0900.md`. This page says what was done, what each package now needs
and which decisions wait for the operator. Nothing was sent, signed, filed or deleted. The laptop's Bluetooth was not
touched.

## Decisions waiting for the operator

### D-4: the log copy (deadline about 2026-12-20). The facts changed; read this before deciding

- **The system journal now holds only the boot since 2026-11-30 03:44** (`journalctl --list-boots`, read 2026-12-03
  04:5x). Everything older is gone from it, including the first four days of the current boot (from 2026-11-26 05:41).
- **So the two incomplete exports in the private journal archive are now the only journal copies of their boots, and
  must be KEPT:**
  - `boot-af3f9840.export.zst.partial` (1.02 GB, 2026-11-15);
  - `boot-8f9880d9.export.zst.partial` (843 MB, 2026-11-26), the boot of trial E3 #14.

  D-4's second half ("remove or rename the 1 GB `.partial` to archive boot `af3f9840` properly") no longer applies:
  there is nothing left to re-export it from.
- **The text logs are the remaining source.** Rotation is weekly and keeps four (file dates 11-08, 11-15, 11-22 and
  11-29 agree):

  | file | covers | size | gone at about |
  |---|---|---|---|
  | `/var/log/syslog.2.gz` and `/var/log/kern.log.2.gz` | 11-15 → 11-22, which holds D-4's 11-16 18:45 → 11-20 15:03 | 140 MB and 133 MB | **12-20** |
  | `/var/log/syslog.1` and `/var/log/kern.log.1` | 11-22 → 11-29: trial E3 #14's last days, and the current boot's first days | 3.4 GB each (compressed at the next rotation) | 12-27 |

- **Proposed copy (nothing deleted):** the two `.2.gz` files now, and the two `.1` files after the next rotation, once
  they are compressed. Destination: the private journal archive's `files/` directory (about 0.5 GB in all). Say the
  word and it is done; it needs no deletion.

### The next reboot will very likely lose the open trial's row again

- E3 #14's row was lost at the 2026-11-26 shutdown, though a commit says it closed "as usual"
  (`evidence/trials/results-corrections.md`).
- The open trial `stock-fixed` #1 (since 11-26 05:41) faces the same risk.
- Before the next reboot, run `scripts/trial-snapshot.sh`. It is not run in this session, because it asks bluetoothd
  over D-Bus and can restart the capture's btmon, which counts as a Bluetooth action.
- The installed closer's fix (D-7) is still the operator's.

## Done

«filled at the end»
