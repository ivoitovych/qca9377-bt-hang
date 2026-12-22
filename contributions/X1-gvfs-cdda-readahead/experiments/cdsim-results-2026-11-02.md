# X1 read-ahead simulator: what it was, what it ran, what it showed (2026-11-02, containers, no real drive)

The simulator ("cdsim") links the cdda backend's read-ahead functions, extracted verbatim from the test copy of `gvfsbackendcdda.c` (13 blocks, byte-identical to the input, sha256 of the input `4cb90b64...`), to a modelled libcdio-paranoia (1,200-sector blocks, 25 sectors per request), a modelled drive (spin-up, speed-dependent read rate, spin-down after idle, seek cost) and a modelled player. Time runs 20 times faster than real time. Each run reports underflows (player waited longer than its buffer), silence seconds, ring resets, re-reads behind the player, read errors and the number of drive spin-ups. It was written on 2026-11-02 evening (about 21:30 to 23:00) to explain the second disc's runs 4 to 7 in `evidence/off-topic/X1-cd-playback-underflow-every-16s.md` and to test fixes before they touched the laptop. Three variants of it were kept: the baseline (thread ring as in the test build), "hunt" (adds a model of gvfsd-fuse and the kernel page cache as the player, with an injected page-cache loss; used to reproduce and then fix the reset) and "speed" (adds the drive-speed policies below). Thread checker (TSan) runs of the verbatim code, with GLib locks mapped to pthread, were made for the baseline and the fixed ring.

## 1. Baseline matrix (336 runs, thread ring, 150-sector steps against the 1,200-sector default, ordinary 20x time scale)

Columns: n runs, underflows, seconds of silence, ring resets (`rr_total`), re-reads behind (`rr_behind`), disc spin-ups. All runs end at EOF.

| group | result |
|---|---|
| step 1,200 sectors, 1x drive, cold or warm | 18 underflows per run, 143.9 s of silence, 18-19 spin-ups |
| step 1,200, drive at 4x, 8x or 24x | 0 underflows; 18-19 spin-ups per track |
| step 150, drive at 1x | 149 underflows, 4.3 s silence; 1 spin-up per track |
| step 150, drive at 4x, 8x, 24x | 0 underflows; 1 spin-up per track (against 18-19 at step 1,200) |
| idle spin-down 2 s or 10 s, both steps | 0 underflows |
| recovery after a drive stall of 0.5, 2, 5 s (early and mid track) | 0 underflows; a 15 s stall: 1 underflow of 5.3 s |
| unrecoverable read error mid-track | 1 underflow (0.65 s), 33 read errors reported, run ends at EOF |
| seek forward / seek back | 0 underflows; seek back causes 1 reset and 1 re-read, forward 1 reset |
| second reader on the same disc | first reader 0 underflows; the second reader 92-93 underflows, 1.4-1.6 s silence (the one-thread daemon serves one handle at a time) |
| timing jitter on drive reads, amplitude 0 / 0.02 / 0.1 | 0 underflows |
| jitter amplitude 0.3 / 0.6 / 1.0 | 1-8 underflows (0.1-3.4 s) / 18 (111-131 s) / 18 (274-309 s) |
| jitter spikes (p 0.05, 3 s) | 4-11 underflows, 20-69 s silence |
| jitter at step 150, amplitude 0.1 / 0.6 | 0 / 73-115 underflows (32-54 s) |
| second reader with jitter | 65-68 and 79-93 underflows |
| seek back with jitter 0.1 | 0 underflows |

Reading: the small step removes the 3-second stall per 16 s when the drive is not jittering, and it cuts spin-ups from 18-19 to 1 per track; it does not help when read times are very uneven (amplitude 0.6 and up) or with a second reader. In 336 runs no run had a reset, re-read behind, or read error outside the seek and unrecoverable-error groups.

## 2. Reset reproduction and fix ("hunt"; 2026-11-02 22:10 to 22:37)

- The traces of run 4 show two SEEK requests to 4,096-byte-aligned offsets (the page holding the player's position), 96 and 81 sectors behind what the daemon had served; the client is gvfsd-fuse (one job at a time, `MAX_JOB_THREADS=1` for cdda). The ring, which dropped every sector before the one wanted, treated the backward request as outside itself: reset and re-read.
- With a page-cache player and an injected page loss, the unmodified ring reset in 18 of 21, 21 of 21 and 9 of 12 runs (three scenario sets); the ring from the fix (keep the last 2 s, 150 sectors, already served; capacity 900 sectors) 0 resets, 0 underflows in each set. Why the kernel asked for that page again is NOT shown by any trace (eviction, invalidation, an interrupted read are all candidates).
- Baseline matrix on the fixed ring (336 runs): 18 runs differ by one underflow or 0.3-0.5 s of silence (jitter groups), none gained a reset; attributed to timing noise of the 20x time scale, not isolated. A rerun of the second-reader, seek and unrecoverable groups after a host stall hit the first second-reader runs (the "fixed2" set). TSan on original and fixed ring: no new warning.
- The diff of the fix is `RA_HISTORY_SECTORS` (2 s) and `RA_CAPACITY_SECTORS` (read-ahead window plus history); it is the "2 s history" of patch 1 in `contributions/X1-gvfs-cdda-readahead/patch1/README.md`.
- Gstreamer source check: gst-plugins-base 1.24.2 `gst/gio/gstgioelement.c` lines 119-122 leave the `cdda` scheme out of giosrc, so Totem reads the track through gvfsd-fuse (this corrected the earlier statement about giosrc; see the evidence file).

## 3. Drive-speed policies ("speed"; drive model calibrated 2026-11-02 to 03)

Calibration of the modelled drive from measured reads of a 10 s and a 40 s span (two repeats): read slope 0.106 s per second of audio (9.3x to 9.4x), fixed overhead 1.12 to 1.16 s per read. Per requested speed: asking 4x gives about 5x inner and 3.9x outer measured; 8x gives 4x actual (the table's "actual" column); 16x gives 16x; 24x gives 24x inner and 22x outer; a speed change costs 3.0 to 3.3 s extra over a same-speed read (4x to 24x: 8.64 s against 5.40 s; 24x to 4x: 24.7 s against 21.6 s).

Policies compared (5 seeds each): P0 never sets the speed (drive default, full speed); P1 fixes the drive at 4x at open (the test build's setting); P2 as P1 with a switch to full speed when the client waits; P3a/P3b/P3c switch to full speed while the client is starved and back to 4x when the ring is full, differing in details of when the drive is told (the three sources were not compared line by line for this note); P4 as P3 with a counter of tracks that want full speed so the drive is only told at the first and last. Workloads: W1 playback of 13 tracks; W2 one track with a 60 s pause at 100 s; W3 copy of one track; W4 copy of 13 tracks; W5 playback of one track while a second reader copies track 5; W6 playback with four seeks (+60 s, -30 s, +90 s, to 10 s).

| workload | P0 | P1 (fixed 4x) | P2 | P3a-c / P4 |
|---|---|---|---|---|
| W1 playback, 13 tracks | 0 underflows | 5 underflows (0.85 s silence) | 5 | 0 (P3), P4 0.8 mean (0-4), 0.06 s |
| W2 pause and resume | 0 | 2 underflows, 2.24 s, startup 11.97 s | same as P1 | 2 underflows, 2.15-2.16 s, startup 4.92 s |
| W3 copy one track | 40.3 s | 171.5 s (4.25 times) | 171.5 s | 40.3 to 40.5 s (P3: 1.00) |
| W4 copy 13 tracks | 321.1 s | 1,483 s (4.62 times) | 1,519 s (4.73 times) | 320 to 323 s (1.00) |
| W5 playback and copy | 0 underflows, copy 77.9 s | 136.8 underflows, 104 s silence, copy 436 s (5.6 times) | same, 413 s | 0 underflows; copy 86 s (1.11 times) |
| W6 playback with seeks | 1 underflow, 0.13 s | 3.6 underflows, 1.72 s, seek latency 1.15 s | same | 1 underflow, 3.14 s (P3, P4), seek latency 4.04 s |

Conclusions the tables support: a fixed 4x drive speed (the test build, P1) makes copying 4.25 to 5.6 times slower and, with a second reader, the playback fails; full speed, or full speed while starved and 4x otherwise (P3/P4), keep copy time within 11 percent and playback clean; all policies pay for a first read or a seek that spins the drive up (startup 4.9 s, W6 seek latency up to 4 s with P3/P4 against 0.33 s with P0). The tables do not show quietness: the model has no noise term, so the quiet-speed benefit (owner's report "it got better", drive noise at 24x) rests on the real runs 5 to 9 only. This is why patch 2 (drive speed) in the dossier was left open after the small-read experiment (REVIEW-ACTIONS A1, A8). W1/P4 range 0..4 and W6 columns for P3/P4 are as printed in the tables; no run hit a mismatch (`mism`) or error (`err`) in any policy.

Limits: simulated time at 20x; drive and page-cache models fitted to one drive and one laptop; no run with a real second disc.
