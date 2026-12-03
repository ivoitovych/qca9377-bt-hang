# Re-runs on bluetooth-next `738af1958d2e` (2026-12-03): CO-21, CO-20 patch 1, CO-26, and CO-43

The earlier evidence of these ready packages dated from 2026-11-14 (CO-21, CO-20) and 2026-11-23 (CO-26, CO-43).
bluetooth-next has moved since, so their decisive cases were re-run on today's tip. QEMU only; every guest ran with 4
CPUs, one guest at a time for CO-21, CO-20 and CO-26. Every patch applied with `git am` and kept its patch-id:
- CO-21 patch 2: `333217af…`
- CO-20 patch 1: `a73d896f…`
- CO-26: `c03eac50…` (variants A and B are the same code)

`summaries/` holds the specs and the per-run verdict lines (checked on copy for the tables below). Raw logs are kept
privately with SHA256SUMS.

## CO-21 (usbip emulation of `13d3:3503` with the real btusb; 3 runs each)

| scenario | unpatched tip | patched |
|---|---|---|
| msbc-two-links-first | FAIL ×3 | PASS ×3 |
| msbc-two-links-second | FAIL ×3 | PASS ×3 |
| cvsd-two-links-first | FAIL ×3 (alt sequence `[2, 4, 0]`) | PASS ×3 |
| msbc-single-race | FAIL ×3 | PASS ×3 |
| cvsd-single-race | FAIL ×3 | PASS 2 of 3 plus 5 of 5 extra |
| transition (reviewer 7's interleaving, 2.5 s debug delay; the debug hook is test-only) | FAIL ×3, sequence `[1, 0, 4, 0]` | PASS ×3, sequence `[1, 0, 2, 0]` |

- **The one patched `cvsd-single-race` failure:** the hang-up step logged "setting interface failed (19)" (ENODEV),
  meaning the emulated device was already gone. That points to a harness teardown flake. It was not traced.
- **The transition harness** was restored from the private export of 2026-11-26, since its work area had been
  removed.
- The same verdicts as 2026-11-14.

## CO-20 patch 1 (3 runs each, every run passes its judge)

| | unpatched | patched |
|---|---|---|
| rx-cycles: "corrupted SCO packet" | 28, 38, 36 | 0, 0, 0 |
| rx-cycles: "unknown handle dropped" | 0, 0, 0 | 26, 24, 30 |
| rx-unknown: "corrupted SCO packet" | 6, 5, 6 | 0, 0, 0 |
| rx-unknown: "unknown handle dropped" | 0, 0, 0 | 6, 5, 8 |

The behaviour is the same as on 11-14. The counts differ in size only (11-14: 21, 21, 24 and 19, 10, 15), so they
are not comparable as numbers.

## CO-26 (a test-only knob makes the first mesh add fail)

| | unpatched tip | patched |
|---|---|---|
| runs with a complete trace | 5 of 5 | 5 of 5 |
| `hci_add_adv_instance` | -12 | -12 |
| `hci_schedule_adv_instance_sync` | called, returns -2 | not called |
| `mesh_send_sync` returns | -2 | -12 |

- **The defect is still on the tip:** a failed add still schedules the never-added instance.
- **With the knob off:**
  - mesh-tester gives 8 of 10 on both sides. "Send cancel - 1/2" fail alike; they are the two known failures, so the
    CO-26 README's "10 of 10" is to be checked against the CO-38 README of 11-02.
  - mgmt-tester gives 530 of 531 on both sides. The one failure is our own unsent CO-44 case "Set Device Class -
    Timeout 1": the tester binary came from the 11-23 build tree, which carries the CO-44 and CO-38 tests (BlueZ
    master `1adfe662e` plus those two).
- **The 256 MB guest OOM-kills mesh-tester** after its results in every injection run, on both sides. That is a
  harness artefact.

## CO-43

See `../CO-43-btusb-runtime-resume-failure/series-20261203/`. Its completed cover and patch notes are in `v2/` there.

## CO-35, a single case

"L2CAP Ext-Flowctl Server - Accept 2 Close 1" passes 3 of 3 on the tip, which already carries `126a10afece0` (the
partial-accept rewrite), with no kernel report. By reading, that commit does not change what CO-35's backports fix.
