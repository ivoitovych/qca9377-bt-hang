# Corrections to `results.tsv`, by row

`results.tsv` is kept as the trial closer wrote it. Where a field is known to be wrong or misleading, the correction
is in a note beside the trial. This page is the index of those notes, so a reader of the table finds them.

Written 2026-12-03 from the notes listed. Nothing was re-measured for this page.

**General reading rules:**
- **`trial_result failed`** is the closer's label for a probe that got no answer. On these boots the probe ran after
  the services had stopped at shutdown. It is not a hang and not a BT-1 observation. The trial reports
  (`tools/lib/trial-summary.awk`) exclude such a row and name it.
- **`bt1_status`** is set by the closer's journal patterns. A `confirmed` with `sco_sent 0` cannot be BT-1, which
  needs an SCO link. Check the register.
- **`build E3` after 2026-11-12 22:55** means the stock `7.0.0-43` btusb (see the E3 note below).

| series, row | field(s) | correction | note |
|---|---|---|---|
| E3 #3 | `build`, verdict | The CO-02 module was loaded, so not plain E3. The 10-30 verdict is an artefact. 63 links, 0 timeouts, recovered from the journal. | `E3/trial-03/NOTE-not-plain-E3.txt`, `E3/trial-03/NOTE-verdict-of-2026-10-30-is-an-artefact.txt`, `E3/trial-03/RESULT-boot-257d1599-from-journal.md` |
| E3 #4 | `trial_result failed` | An unanswered probe after shutdown, not a hang. | `E3/trial-04/NOTE-verdict-checked-2026-11-07.txt` |
| E3 #5 | number | The trial number was used twice. | `E3/trial-05/NOTE-two-uses-of-this-number.md` |
| E3 #6, #7, #8, #10 | `trial_result failed` | An unanswered probe after shutdown, not a hang. | `E3/trial-NN/NOTE-failed-verdict-read-2026-11-16.txt` |
| E3 #9 | `bt1_status confirmed` | `sco_sent 0`, so not BT-1. The event is BT-17: an idle controller lost at resume, whose `Write Class of Device` got no event and whose USB resets then failed. That is the row's PERTURBED prefix. | `results/incident-2026-11-12-1803/`; `docs/STATUS.md`, BT-17 |
| E3 #11 | `build`, `trial_result`, number | Stock `7.0.0-43`; a BT-16 boot (no Bluetooth at start-up); the number was used twice. | `E3/trial-11/NOTE-failed-verdict-read-2026-11-16.txt`, `E3/trial-11/NOTE-two-trials-one-number.md` |
| E3 #12 | `build`, journal fields | Stock `7.0.0-43`. Closed while `journalctl` was a test stub. Recomputed: `bt1_status not_observed`, `sco_sent 2`, 0 timeouts, `enum_at_boot yes`, `perturbed none`. | `E3/trial-12/NOTE-row-recomputed-2026-11-22.md` |
| E3 #13 | `build`, journal fields | Stock `7.0.0-43`; the 72-second boot; its journal is lost. | `E3/trial-13/NOTE-journal-lost.md` |
| E3 #14 | (no row) | Stock `7.0.0-43`, opened 2026-11-18 13:48; its journal is missing until 11-20 15:03:07. **The row was lost at the shutdown of 2026-11-26.** The snapshot of 03:10 computed it: `not_observed`, `ended_unprobed`, 652,323 s, 0 timeouts, `sco_sent ?` (its SCO decode was stopped after an hour in `journalctl`). At the shutdown (05:24) the closer left `state-after.txt` empty and wrote no row. Commit `9f69961`'s "the shutdown closed the trial as usual" is not borne out by the files (checked 2026-12-03). Use the snapshot row. | `E3/trial-14/NOTE-before-close.md`, `E3/trial-14/snapshot-20261126T020008Z/row.tsv` |
| all rows labelled E3 after 2026-11-12 22:55 | `build` | Stock btusb; the label came from an unchanged unit drop-in. From the boot of 2026-11-26 the label is `stock-fixed`. | `E3/NOTE-label-E3-after-2026-11-12.md` |
| stock-fixed #1 | (open) | The trial of the boot that started 2026-11-26 05:41:25. Its directory is untracked while the trial is open; the row and the directory are recorded at its close. | `stock-fixed/trial-01/` |
