# Addendum to the project status review of 2026-12-15T23:05Z: clarifications

The status review (`2026-12-15T2305Z-project-status-review-operative-knowledge.md`) was written from working
knowledge without re-reading the sources. This addendum lists what needed checking and then records each check
as it is made, one by one. The review itself is left as written; where it is wrong, the correction is here.

## List of clarifications needed

| # | What | Why it needs a check |
|---|---|---|
| C1 | The "last save" named in the summary | The review's own save came after it |
| C2 | Laptop batch 1 figures (section 4.2) against `results.tsv` | Written from memory of tool output |
| C3 | Laptop batch 2 figures against `results-v2.tsv` | The same; nine suspend intervals, three holds, three drops |
| C4 | Emulator counts (3.1, 4.9) against the result files in `results/u36-emulator-2026-12-15/runs/` | The same |
| C5 | The two probe scripts in `results/`: are they the versions that ran | The second was edited between batches |
| C6 | BlueZ commit ids, authors and dates named in 4.3 and 4.4 | Several were written from memory |
| C7 | The specification and manual quotations in 3.1 and 4.4 against the findings page | Exact wording matters in a cover letter |
| C8 | The timeline's "about" times (4.1) against the commit times | Approximate |
| C9 | X9 figures and state (3.4, 4.10) against the dossier | Not touched for two days |
| C10 | The items waiting (3.5) against the register and BRIEF | Summarised from memory; dates |
| C11 | The laptop's state: kernel, boot time, the open trial, STATUS's machine section | The review says only "stale" |
| C12 | Whether BRIEF's hand-off and HISTORY carry U36 and the days of 12-15 and 12-16 | A reader starting from BRIEF must find the work in hand |
| C13 | The state of the prototype A work in the emulator | Running when the review was written |
| C14 | Upstream states: what was and was not refreshed in this period | The review gives no date for them |
| C15 | Statements in the review that could be misread | Found on re-reading |

## Clarifications

### C1. The "last save"

The summary names `2029bb76` as the last save. That was the state before the review; the review itself was saved
as `44522fd7` (2026-12-16 00:10 CET), and this addendum comes after it. **Correction:** read "the last save
before this page".

### C2. Laptop batch 1 against `results.tsv`: confirmed

`results/u36-laptop-probe-2026-12-15/results.tsv` has 16 runs: 5 `bus`/started (connected again after 2.39,
1.34, 1.62, 1.84, 2.27 s; all `active` at the action), 5 `bus`/idle (all `idle`, none back), 3 `link`/started
(the probe's own columns are empty for them, as the review says: its polling was blocked for 5 s; the times come
from the daemon's log), 3 `refuse`/started (none back). The figures in 3.1 and 4.2 match.

### C3. Laptop batch 2 against `results-v2.tsv`: confirmed, with one precision

19 runs: 8 `bus`/suspended, 4 `bus`/started, 3 `hold`, 4 `drop` (one marked "stream did not become active").
- The file's own column `suspend_to_action_s` holds the script's wait (0, 0.5, 1, 2 s). The intervals in the
  review (0.04, 0.11, 0.55, 0.63, 1.07, 1.07, 2.11, 2.14 s) are from bluetoothd's log, from `SUSPEND request
  succeeded` to the first profile going `disconnecting`; they are longer than the script's wait by the time the
  transport's state took to be read. **Precision:** the two runs with a 0.5 s wait are the 0.55 s (back) and the
  0.63 s (away) cases; so the boundary sits inside what the script called "0.5 s", which is why the log's times
  are the ones to quote.
- Outcomes by run, in order: back, (started) back, away, back, (started) back, away, back, (started) back, away,
  away, (started) back, away. Matches.
- `hold`: three runs, none connected again. `drop`: 2 returns; invalid; 1 return; 2 returns. Matches.

### C4. Emulator counts against the tracked result files: confirmed

Recounted from `results/u36-emulator-2026-12-15/runs/*.jsonl`:

| File | Runs | `Connected` true at the end | Profile came back |
|---|---|---|---|
| `pageback-results` (5.72) | 10 | 10 | 10 |
| `control-results` (5.72) | 3 | 0 | 0 |
| `master-pageback-results` | 10 | 9 | 10 |
| `master-control-results` | 3 | 0 | 0 |
| `base-linkonly-results` (5.72) | 5 | 5 (the link) | 0 |
| `master-linkonly-results` | 5 | 5 | 5 |
| `rate-master-50-results` | 50 | 50 | 50 |
| `rate-base-50-results` | 50 | 50 | 50 |
| `rate-master-delay-0.2s-results` | 10 | 9 | 10 |
| `rate-master-delay-5s-results` | 10 | 10 | 10 |

So BT-31's "2 in 80 on master, 0 in 60 on 5.72" stands (10 + 50 + 10 + 10 master runs; 10 + 50 of 5.72). Only the
later files carry the `anomaly` flag; the first anomalous run is recognisable in `master-pageback-results` by
`Connected` false with the profile back.

### C5. The probe scripts in `results/`: they are the versions that ran

`disconnect-probe-v2.py` in `results/u36-laptop-probe-2026-12-15/` is byte-identical to the working copy that ran
the second batch. `disconnect-probe.py` is identical to the working copy as it stood after the one change made
during the first batch (the management tool given a terminal for the `link` mode); experiments B, C and E ran
before or without that code path, experiment D with it.

### C6. BlueZ commits named in the review: confirmed, one date sharpened

| Commit | Date | Author | Subject |
|---|---|---|---|
| `83400b100` | 2013-01-29 | Johan Hedberg | core: Allow Device1.Connect/Disconnect to control auto connection |
| `d9ccc2223` | 2014-08-05 | Luiz Augusto von Dentz | core: Fix Device1.Disconnect not always disabling auto connect |
| `ac1e243a7` | 2015-06-24 | Luiz Augusto von Dentz | core: Fix accepting connections while disconnecting |
| `728d50c20` | 2017-11-20 | Luiz Augusto von Dentz | device: Don't disable auto-connect for trusted devices |
| `f3f03d728` | 2026-07-16 | Chengyi Zhao | policy: Connect profiles for bonded inbound ACL connections |
| `ae69dcddd` | 2026-09-29 | Frédéric Danis | client: Display SecurityLevel in device info |
| `1b52ab98e` | 2026-10-10 | Ye He | bearer: Cancel disconn_timer upon btd_bearer_disconnected |
| `b25019027` | 2026-10-23 | Kevin Dewald | bearer: Promote to stable |
| `9d498bc8f` | 2026-10-30 | Luiz Augusto von Dentz | adapter: Don't cancel requests of a new link on stale disconnection |
| `77afa9ee4` | 2026-11-06 | Kevin Dewald | bearer: Fix LE Connect and Disconnect ignoring auto-connect |
| `35f60ce28`, `82e9f0dac` | 2026-11-24 | Dylan MacKenzie | device: Add btd_device_get_disconnect_reason; input/device: Only auto-reconnect on link loss |
| `7ee714ce5` | 2026-12-09 | Luiz Augusto von Dentz | doc/test-functional: List the test cases (the tip read as "master") |

**Sharpened:** the tree first read for U36 was upstream as of `ae69dcddd`, which is dated 2026-09-29; an earlier
page calls it "early October". The dates are author dates; when each was applied was not looked up.

### C7. The quotations: confirmed against the findings page

The Hands-Free Profile sentence ("…both devices (AG and HF) shall wait for an explicit user action before an
attempt is made to re-establish the Service Level Connection"), "The removal of the L2CAP and link layers is
optional", and the manual's page 18 heading are as in `2026-12-15T0300Z-u36-research-findings-and-checks.md`,
where they were recorded from the fetched pages. The manual itself was read only in a third-party copy; the
out-of-range text is from the manufacturer's own FAQ page.

### C8. The timeline's times against the commits: three corrections

Commit times (local, CET) of this period: U36 registered 12-14 23:44; second and third attempts recorded 23:49
and 12-15 00:00; capture and source 00:12; the owner's remarks 00:23; list thread, GNOME and kernel 00:30; his
reasoning on a hold 00:42; research request 01:25; research answers checked 03:13; emulator step 1 03:38;
laptop batch 1 and emulator step 2 03:56; cross-review 04:48; BT-31 rate 05:43; second batch 23:49; route
reviews 23:56; status review 12-16 00:04.

- The review's "about 01:00" for the list thread should read 00:30; "about 06:00" for the cross-review should
  read 04:48; "about 07:00" for the BT-31 rate should read 05:43.
- **Two page names carry a later time than the clock showed.** `2026-12-15T0300Z-u36-research-findings-and-checks.md`
  was saved at 02:13 UTC, and `2026-12-15T0600Z-u36-cross-review-findings-and-checks.md` at 03:48 UTC. The
  names were chosen without reading the clock. They are left as they are, because other pages link to them; the
  index rows carry the same times. The other U36 page names (`T0015Z`, `T2300Z`, `T2305Z`) match the clock.

### C9. X9 against the dossier: confirmed, and one fresh fact

`contributions/X9-bluez-ci-bot-resend-mail/README.md` states: ready for review round 5 as a pair, A and B as a
draft, nothing posted; A 38 test methods (`main` fails 31, commit 1 fails 13), B 19 (`main` fails 11, then 4, 3,
0); fourteen variants of A and seven of B all failing; ten scenarios and 23 replay runs, result
`RESULT-20261214-round5.md`. All as in the review.
**Fresh (2026-12-16 00:20 CET):** `bluez/action-ci`'s `main` is still at `c7d077f185cd`, the base of both patch
sets, so they still apply to the tip. **Not known:** whether the round-5 link has been given to the reviewers;
no answers have come back.

### C10. The items waiting, against BRIEF's hand-off: confirmed

BRIEF's hand-off has them as the review says: CO-25's firmware mail of 12-07 unanswered, files staged, test and
reply the owner's; gvfs !369 unchanged, a ping due about 12-17; CO-44 ready after two rounds (still applying to
bluetooth-next `683a8aa7362c` when last checked), waiting for his `Cc: stable` choice, Signed-off-by and send;
CO-02 v2's review request written 12-08, to be re-read against the 12-09 tip; U34, U35 patches to write. The
re-check of CO-43 on a newer tip is in `contributions/README.md`. None of these was touched in this period, so
their upstream states are as last read on 12-12.

### C11. The laptop's state

- Running kernel `7.0.0-44-generic`; booted 2026-12-12 20:10:25 (read 12-16 00:20). No reboot in this period.
- A trial `stock-fixed` #1 is open (the save tool reports it at every save: `build=stock-fixed`, `n=1`,
  `auto=1`); because of it the test suite runs in a container at each save, not on the host.
- `docs/STATUS.md`'s machine section still carries its warning read on 12-05 and does not have the boots of
  12-08 and 12-12. Bringing it up to date means reading the trial rows of those boots; not done here.
- What this period did to the machine: journal and capture reads; the probe's connects, disconnects, three plus
  three temporary blocks of one headset, and link-level disconnects, all on the owner's word; nothing installed,
  loaded or reset. After each batch: headset connected, trusted, not blocked; no controller error in the kernel
  log.

### C12. BRIEF and HISTORY: two gaps found and closed

- **BRIEF's hand-off did not mention U36 at all** ("New issues: U34, U35, X9"). A reader starting from BRIEF
  would not have found the work in hand. Corrected with this addendum: the "New issues" lines now name BT-31 and
  say that U36 is the work in hand, with a pointer to the status review and this addendum. No line was added
  (BRIEF is at its limit of 1200 lines); three lines were rewritten.
- **HISTORY's newest chapter ended on 12-15** while commits continued on 12-16. Its heading now runs to 12-16,
  and four paragraphs tell the period: what the capture said and the wrong reading corrected; the research
  round and the experiments; the owner's "we should not be creating work for maintainers"; the second defect
  and the status page.

### C13. Prototype A in the emulator: still in progress

Read only from outside (the helper's progress file and the names of its run folders, 12-16 00:20): steps 1 to 3
are recorded as finished; for step 4 there are run folders for a first smoke run, for the tests a to h
(`batch5-a` … `batch5-h`), a second smoke run and two further batches (`batch6-a`, `batch6-b`). No final report
has come back, and none of those results has been read or checked. Nothing about prototype A's behaviour is
known yet.

### C14. Upstream states: what was refreshed and what was not

| Source | Last read |
|---|---|
| BlueZ `master` (git.kernel.org) | fetched 2026-12-15 about 02:00 CET: tip `7ee714ce5` (2026-12-09) |
| `bluez/action-ci` `main` | 2026-12-16 00:20: `c7d077f185cd`, unchanged |
| linux-bluetooth list archive (local copy) | reaches back to 2026-11-20; read for two threads on 12-15; not updated in this period |
| Patchwork, the kernel trees, Launchpad, GNOME's merge requests, the state of our own submissions | 2026-12-12, not refreshed |

So every upstream state in `docs/STATUS.md` is as of 12-12 or earlier.

### C15. Statements in the review that could be misread

- **"Started: back 9 of 9"** (3.1) counts the D-Bus runs of the two batches. With the two occurrences in GNOME
  Settings on the first night it is 11 of 11.
- **"X9 waits for the reviewers' round-5 answers"** (summary): it is not known here whether the request has been
  handed to them.
- **"Proposed, waiting for the owner's word: two changes to the start-up summary tooling"** (3.5): these concern
  the helper that prints a summary of the project's records at the start of a working session; they are not
  part of any contribution.
- **"The owner's: … his first idea of a hold was 2 to 3 s"** (3.2): he offered it as an estimate and asked whether
  the logic held; the measured 10 s replaced the estimate, not a decision of his.
- **Candidate A "because it stops the return before a link exists"** (3.2) is the reason for building it first,
  not a result: the comparison on the nine criteria has not been made.
- **"Three pages" is a count over six refusal runs on one headset** on two evenings; no other device was measured.

### C16. Added 2026-12-16, later: the "0.6 s" of sections 1, 3.1 and 4.5

The review says the headset comes back "only if the link ends within about 0.6 s of a streaming A2DP
transport". The measured interval runs from the suspend to the first profile going `disconnecting` in the
daemon's log, not to the link's end, which comes some tenths of a second later. The living records are
reworded ("when the disconnect comes within"); the review keeps its text.

## State of this addendum

All fifteen items are checked. Corrections to the review: C1 (last save), C6 (one date), C8 (three times, two
page names), C15 (six readings). Gaps closed in other files: C12 (BRIEF, HISTORY). Left open and named: STATUS's
machine section (C11), prototype A's result (C13), every upstream state older than 12-12 (C14).
