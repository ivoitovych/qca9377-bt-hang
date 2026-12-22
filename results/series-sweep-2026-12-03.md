# The apply sweep of 2026-12-03 (queued series on the day's tips)

From the work area `D-sweep-20261203` (archived, see `docs/work-area-archives.md`; folders `out/`, `series-rebased*/`). The sweep applied each queued series with `git am` (or checked it with `git apply --check -C1`) to a clean worktree of the day's tip and ran the testers on the images built from them. Tips: bluetooth-next `738af1958d2e` (committed 2026-12-02), BlueZ master `736384fcdc45`, and the stable tips of 2026-12-03: 7.3.7 `c75c928bb4af`, 6.18.66 `2c7bb1d0212c`, 6.12.120 `fa3ff5a9ce6f`, 6.6.163 `e2bb30811e06`, 6.1.193 `1ca1436ccc68`, 5.15.227 `9bdc23a21e3d`, 5.10.276 `07cb8213d114`.

| series | tip | result |
|---|---|---|
| CO-41 (2 patches) | BlueZ master `736384fcdc45` | `am` clean |
| CO-23 (2), CO-37 (6), CO-39 (2) | BlueZ master `736384fcdc45` | `am` clean |
| CO-20 (1), CO-21 (2) | bluetooth-next `738af1958d2e` | `am` clean |
| CO-35 (14 patches in the stable series) | the 6.6, 6.12 and 6.18 tips above | `am` clean on each (14 of 14 each) |
| CO-12 | bluetooth-next `738af1958d2e` | does not apply (`am` failed, return code 128; `git apply --check -C1` failed): the cause was not looked at (inferred: an upstream change in `hci_sync.c`); the CO-12 package of that day needs a rebase (the state of CO-12 is in its dossier) |
| CO-22 (the two ASUS entries) | the seven stable tips above | the sweep checked the apply on all seven lines; the per-line verdicts are in `out/co22.txt` of the archive and match the 2026-11-01 matrix in `contributions/research-2026-11-01/` (not re-read for this note) |
| CO-43, the series of `series-20261123/` | bluetooth-next `738af1958d2e` | does not apply: `patch failed: drivers/bluetooth/btusb_main.c:2235` (the first patch, "Free the skb of a deferred URB that is discarded"); `am` return code 128 |

The CO-43 series was therefore rebased on `738af1958d2e` twice: `series-rebased` (v1: two patches, "Anchor a deferred URB under txlock" and "Drop deferred URBs under txlock on a ...") and `series-rebased-v2`, plus a cover-letter draft (`0000-cover-letter-DRAFT.txt`) for the first. Compared by `git patch-id --stable` with the dossier on 2026-12-22: all four patches have the same patch-id as `contributions/CO-43-btusb-runtime-resume-failure/series-20261203/` (v1: `8a9f4a2ea9e0`, `a848ade8834d`) and `series-20261203/v2/` (v2: `4c18d425f309`, `2842ce61e57f`). So the dossier holds the final rebased series; the cover-letter draft of v1 is the only file of that folder that is not in the dossier (its text was not compared).

Kernel-report scan over the sweep's guest logs: 120 logs; 110 clean and 10 with exactly one call trace each, all of them the CO-26 failure-injection runs (`logs/co26/*-inject-*.log`, where the trace is, by inference, the injected failure's own report; the traces were not read); no KASAN, BUG, WARNING or lockdep line in any log. The l2cap-tester runs on the tip (3 runs) are clean.
