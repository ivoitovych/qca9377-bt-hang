# Where the two 2024 journalctl commits stand (checked 2026-11-16)

Nothing was posted, filed or subscribed to. Git facts come from a read-only clone of systemd at the time; stable, Launchpad and GitHub facts from the GitHub and Launchpad APIs. The raw downloads (pending-SRU page, noble changelog, Debian bug list) are in the work-area archive of 2026-12-21 (work area `journalctl-propagation-20261116`, `raw/`).

## 1. The commits

| | full hash | subject | author, date | PR |
|---|---|---|---|---|
| A | 99e6f682d3627c2c06d99bb3c3756e448e8d9bd1 | sd-journal: cache last entry offset and journal file state | Yu Watanabe, 2024-01-03 | #30209, merged 2024-02-12 |
| B | 51b2bcf8356b847e7ab778adfad930691713c7ef | sd-journal: make journal_file_read_tail_timestamp() notify to the caller that some new journal entries added | Yu Watanabe, 2024-01-03 | #30209 |
| C | 8f8ab4bf98f930fcbbdd7efcbba8577981d31df9 | sd-journal: rate-limit tail timestamp refresh during iteration | dongshengyuan, 2026-06-24 | #42720, merged 2026-06-30; fixes issue #42521 |
| D | 79e32e7c731f1b40cedef188dde0316656d08cfd | ratelimit,sd-journal: don't read the clock once per journal file per entry | Armaan Sandhu, 2026-09-04 | #43663, merged 2026-09-23, milestone v263 |

- A replaces the per-file `fstat()` with cached `newest_entry_offset` and `newest_state`; an archived file that was already read is skipped.
- B: `journal_file_read_tail_timestamp()` returns 1 for new entries and 0 for none, and `journal_file_find_newest_for_boot_id()` returns early on 0.
- C limits the tail-timestamp refresh to once per second per file (`journalctl -n 1000000`: 5:24 to 2:39 on the author's system).
- D adds `ratelimit_below_at()` so the clock is read once per sweep, not once per file per entry.
- Follow-ups a backport must carry: none found. `git log --grep=99e6f68` returns nothing, no `Fixes:` line references A or B, and the later commits touching the code (C, D, `ae940730c6` "prefer machine ID from the tail entry") do not fix A or B.
- PR #30209 also held four commits that are not in the backport: `bd1af1d5fb` (adds the `SD_JOURNAL_ASSUME_IMMUTABLE` flag), `f7f062bf9f` (sets it across the tree), `cb2b0326ee` (replaces the Hashmap with an array and bsearch; 255.4 still uses the Hashmap), `63d2c7554e` (logs-show reads timestamp and boot ID only when needed).

## 2. Mainline: first tag containing each

A and B: v256-rc1 (every later release). C: v262-rc1 (v262, v262.1, v262.2; not v261.x). D: none (only on main and one work branch).

## 3. Upstream stable

- v255: the latest tag in systemd-stable is v255.22; the `v255-stable` head is a hwdb update of 2025-06-25. Neither A nor B is in it (the history of `sd-journal.c` there ends 2024-09-21 without the 2024-01-03 commits; a GitHub commit search for "cache last entry offset" in systemd-stable gave 0 results). PR #30209 quotes the author calling it "not a v255 material". v254-stable also lacks them.
- v256-stable to v262-stable: A and B are in every v256.x; C only in v262-stable; D in none.
- Not confirmed: whether any backport PR against systemd-stable exists (not searched).

## 4. Debian

| suite | version | A and B | C | D |
|---|---|---|---|---|
| bookworm | 252.39-1~deb12u2 | no | no | no |
| bookworm-backports | 254.26-1~bpo12+1 | no | no | no |
| trixie | 257.13-1~deb13u1 | yes | no | no |
| forky (testing) | 262-1 | yes | yes | no |
| sid | 262.2-1 | yes | yes | no |

Bookworm and bookworm-backports patch lists (sources.debian.org) contain nothing about the journal. Trixie, forky and sid are judged by the upstream tag; the Debian source packages were not diffed. Debian bugs: subjects of all systemd bugs were grepped; none concerns many journal files or the 2024 fix; old closed matches are #803524 "journalctl too slow" (2015, closed 2018, no information), #801860 "journalctl --list-boots is too slow and memory hungry" (closed 2018, unreproducible), and #742747 and #773538 (old, not opened). Not confirmed against message bodies.

## 5. Ubuntu

noble (24.04), from the Launchpad `getPublishedSources` API: release 255.4-1ubuntu8 (2024-04-21); updates 255.4-1ubuntu8.18 (2026-10-21); security 8.18 (2026-10-14); proposed 8.19 (2026-11-05). Earlier updates by publication date: 8.1 2024-06-04, 8.2 2024-07-15, 8.4 2024-08-21, 8.5 2025-01-29, 8.6 2025-03-17, 8.8 2025-06-09, 8.10 2025-07-15, 8.11 2025-10-08, 8.12 2025-12-16, 8.14 2026-03-24, 8.15 2026-04-08, 8.16 2026-06-08, 8.17 2026-08-10.

In flight: 8.19 is the only SRU; its changelog covers LP #2145709 (resolved TCP reset busy loop), #2167098 (route MTU), #2085314 (networkd segfault), #2088163 (journal corruption on btrfs rotate); no entry mentions A, B, journalctl or sd-journal performance (searched for fstat, performance, slow, sd-journal). The pending-SRU report of 2026-11-15 lists 8.19 with s390x autopkgtest regressions in docker.io-app, oomd, pglistener and vlc. The noble unapproved and new queues for systemd were empty.

Later releases (release pocket; latest): 24.10 oracular (EOL) 256.5-2ubuntu3, last 256.5-2ubuntu3.3; 25.04 plucky 257.4-1ubuntu3, updates 257.4-1ubuntu3.2; 25.10 questing 257.9-0ubuntu2, updates 257.9-0ubuntu2.5; 26.04 259.5-0ubuntu3, updates 259.9-0ubuntu0.1; the development series 261.3-0ubuntu3. All have A and B; none has C or D. The mapping of 26.04 and the development series to Launchpad series names was by date, not confirmed against a series list.

## 6. Existing reports

- Launchpad (Ubuntu systemd), searched: journalctl; journalctl slow; journalctl takes long; journalctl performance; journal slow; journal cpu; journal files; sd_journal_next; fstat. No bug about journalctl being slow with many files. Nearest: #1785503 "systemd journal too large" (Won't Fix), #1790205 "systemd journals take up a lot of space" (Invalid), #2088163 "Journald file corruption" (Fix Released, in 8.19). Launchpad search is fuzzy and two result pages were truncated: not confirmed complete.
- systemd GitHub: #31486 "having larger numbers of journal files significantly reduces the throughput of reading logs" (open since 2024-02-25, reported on 255.3, labels optimization and scalability; a contributor calls it "a known scaling problem for the consumer side of journald"; no fix linked); #44579 "sd-journal: don't compare all files for every entry" (open, 2026-11-01, a cached winner and runner-up scan, not a heap; full scan at least once per second and after seeks; claims 1M entries in 1000 files 6.3 s to 0.30 s, interleaved files unchanged; not O(log files); a maintainer asked for rework; no approval); #2460 (open, status slow with a disk journal); #33085 (closed); #42521 (closed by #42720); #43663 (merged); #31276 ObjectCache (open draft); #44100 segmented journal format (open). No issue or PR mentions `compare_boot_ids`, a prioq or a heap in sd-journal. A 2018 systemd-devel post (snippet only) has the project lead calling the O(n) behaviour fixable but unfunded; a May 2025 thread on a 254 enterprise build (snippet only) reports fstat dominating. Not confirmed that no heap PR exists (truncated results).

## 7. Process (what the SRU pages say; wiki and mirror pages were not readable)

Template: Impact, Test Plan, Where problems could occur ("None" not acceptable), optional Other Information. Updates are "generally limited" to high-impact bugs; performance-only fixes are not named, so acceptance of a pure speed-up depends on the Impact argument. The development release comes first (bug task Fix Released there). One bug per issue on an existing public bug (precedent LP #2088163: a systemd (Ubuntu) task Fix Released and a Noble task Fix Committed, later verified). At least 7 days in -proposed plus `verification-done-noble`. Foundations prepares systemd SRUs (in #2088163 an uploader prepared 8.19 and another team member accepted it into noble-proposed on 2026-11-05). Contributor input: a merge proposal against `~ubuntu-core-dev/ubuntu/+source/systemd:ubuntu-noble` with `canonical-foundations` as reviewer (precedents used packaging-repo patches, not debdiffs); a debdiff against 8.18 or 8.19 is the fallback.

## 8. Conclusion

One request is needed: a single Launchpad bug on systemd (Ubuntu) with a noble task, plus one merge proposal (or debdiff) carrying patches 0001 and 0002 and a changelog entry with `LP: #...`. Nothing has to come first: the development release and 25.04 to 26.04 already contain A and B; upstream v255-stable is not needed (frozen, commits left out on purpose); Debian is not needed (noble does not take its systemd from bookworm); no existing request, so a new bug is needed. 8.19 will not carry it; the earliest vehicle is the upload after 8.19. Leave C and D out of the noble request: C is only in v262 and D only on main, so the development-first rule would block them, and the measurements show no gain from them on 255.4. Risk: a performance-only change; the Impact section states numbers and that the O(files) walk remains; where problems could occur: staleness of the tail-timestamp cache for files still being written, and entry ordering across files; the test plan can reuse the byte-identical output comparisons. PR #44579 is the existing upstream effort on the per-entry step and affects only a future upstream proposal.
