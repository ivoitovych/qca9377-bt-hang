# reviews

Assessments of **this repository** — its testing, its tooling, its own claims.

**One report reaches past the tree's edge, and it is stated here rather than
smuggled in.** `2026-08-17T0022Z-source-investigation-2026-08-16-2353.md` reads Linux
source, because this repository's central claims *are* claims about Linux source and
checking them cannot stop at our own files — it corrects `EX-006` from `EX-006`'s own
output. It belongs here rather than in `docs/` because it is a dated snapshot of what was
known on one evening, not living documentation; `docs/` is where the living account is
kept. Everything else here diagnoses only us.

Since then (noted 2026-10-03) the BlueZ and kernel workflow surveys
(`2026-09-21T0900Z-bluez-ci-workflow-as-practised.md`,
`2026-09-22T1700Z-kernel-bluetooth-workflow-as-practised.md`) also read upstream practice.

## The convention

**One file per assessment, named `<UTC timestamp>-<topic>.md`, never edited after it is
written.**

```
2026-08-13T1214Z-unit-testing-assessment.md
```

A timestamp in a filename is a promise that the contents are the state of the world at
that moment. Editing the file breaks that promise silently — the name still says
`T1214Z` while the text has moved on, and a reader who compares two quotations from it
months apart has no way to know they came from different documents. So the reports are
append-only in practice: **corrections go in a new report, and current status goes in the
register below.**

The date is UTC and the time is included because two assessments of the same thing on the
same day is a normal outcome, not an unusual one.

## Two document classes

**Reports** are snapshots: `<UTC timestamp>-<topic>.md`, never edited after writing.

**Work logs** are append-only journals of an effort, keyed to the timestamp of the report
that opened it, so every artifact of one effort sorts together. Nothing already written
in a log is revised or deleted — corrections appear as later entries. A log records the
wrong turns, which a clean summary loses.

| Log | Effort |
|---|---|
| [Coverage effort work log](2026-08-13T1214Z-coverage-effort-worklog.md) | the test-coverage effort opened by the 12:14Z assessment |
| [Kernel contributions review work log](2026-11-22T1240Z-kernel-contributions-review-worklog.md) | the kernel contributions review of 2026-11-22: each consistency or upstream finding (F-01 to F-43) as it was found |

## Reports

| Written | Report | Covers | Verdict |
|---|---|---|---|
| 2026-08-13T12:14Z | [Unit testing](2026-08-13T1214Z-unit-testing-assessment.md) | the tree at `6c0491c` | The suite is good; its *reach* is 13.1% of the shipped shell |
| 2026-08-13T12:44Z | [Coverage strategy](2026-08-13T1244Z-coverage-strategy.md) | the tree at `10404b2` | Re-prioritises the above: 31% of the code needs **no** seam. Supersedes its §5 ordering |
| 2026-08-13T15:17Z | [Test classes & mocks](2026-08-13T1517Z-test-classes-and-mocks.md) | the tree at 28.5% | Assesses the owner's two proposals; settles CS-08's design; adds the system round trip |
| 2026-08-14T04:43Z | [Why 100% is hard here](2026-08-14T0443Z-why-100-percent-is-hard-here.md) | the tree at `331e7a2` | A third of the "untested" was **unmeasurable by construction**. Adds a second coverage tool for awk, an uncovered-line report, and an exclusion list a 100% floor can stand on |
| 2026-08-14T13:28Z | [Sandbox escape postmortem](2026-08-14T1328Z-sandbox-escape-postmortem.md) | `251a6cb` | The suite **closed a live trial** on the investigation machine. A bare-name `bt-trial` in the watchdog, invisible on any checkout with nothing installed. Guard + decoy; four of the maintainer's findings dispositioned |
| 2026-08-14T16:03Z | [Verified on the investigation machine](2026-08-14T1603Z-verified-on-the-investigation-machine.md) | the tree at `795705e`, now `main` | 402/402 green where the tools are installed; `bt-mark` injections **549 → 0**. Two more environment-coupled checks found *by that host*. Supersedes §7 of the postmortem; **SE-05 stays open** |
| 2026-08-15T00:18Z | [Suite runtime](2026-08-15T0018Z-suite-runtime.md) | the tree at `ce854c0` | 81% of a 52-second run was waiting on clocks, not working. 52 s -> 28 s. Every slow test was slow because it waited for time instead of a condition — and was a weaker assertion for the same reason. Exposed two `bt-usbmon` defects |
| 2026-08-15T01:42Z | [Test comprehensiveness](2026-08-15T0142Z-test-comprehensiveness.md) | the tree at `eaa9a14` | 90.1% line coverage, **76% mean comprehensiveness**. `bt-window` shipped and never executed; `bt-capdiff` at 93% of lines and **1 of 5 modes**; `bin/bt-capture` is Python and no instrument sees it. Adds `devtools/test-comprehension` |
| 2026-08-15T15:04Z | [Verification on the investigation machine](2026-08-15T1504Z-verification-on-the-investigation-machine.md) | `9a11ab7` merged on `ed82166` | 566/567 where the tools are installed, **system binaries byte-identical** before and after — `farm_dir()` verified on the configuration that destroyed three of them 90 minutes earlier. Names the fourth instance of *a test whose subject is a tool's behaviour cannot be validated where the tool is missing* |
| 2026-08-15T17:52Z | [Comprehensive code review](2026-08-15T1752Z-comprehensive-code-review.md) | the tree at `ed82166` | Every file, in priority order. **`main` fails its own coverage gate** on three stale exclusion ranges; five invariants nested inside another check's success branch in `tests/run-tests`; prose-behind-code named as the dominant defect class, concentrated where no invariant reaches |
| 2026-08-16T00:22Z | [Fixes & elaboration for the code review](2026-08-16T0022Z-fixes-and-elaboration-for-2026-08-15T1752Z-review.md) | `main` at `944b1eb`, branch `review/2026-08-15T1752Z-fixes` (the branch name of 08-16; not checked since) | All 84 findings dispositioned — fixed / fixed-on-main / kept (REVIEWED-KEEP markers) / recorded; suite 602 green, coverage 89.6%, awk 88.0%. Adds CR-84 (mawk skips) and `tools/lib/trial-reclass.awk` |
| 2026-08-17T00:22Z | [Source investigation 2026-08-16-2353](2026-08-17T0022Z-source-investigation-2026-08-16-2353.md) | Linux source, against `main` @ `1c336e7` | The one report here that reads the kernel rather than us. Locates `BT-1` as a chain across four components, and names the structural finding: the HCI core has **two watchdogs and one escalation path**, and `BT-1` is the case the escalation cannot reach. Corrects `EX-006` from its own output — `0x0428` *was* answered — which `EX-033` then observed directly six days later |
| 2026-08-23T23:40Z | [EX-032 crash sites resolved](2026-08-23T2340Z-ex032-crash-sites-resolved.md) | `bluez 5.72-0ubuntu5.5`, stripped | Both `bluetoothd` crash sites named to file and line from the shipped binary, without symbols; falsifier stated and later confirmed against a core |
| 2026-09-13 | [Foundation-file consistency](2026-09-13-foundation-file-consistency.md) | `5fbd6c2` | README, BRIEF, HISTORY: the central finding is in none of them. (Filename lacks the UTC time the convention requires — recorded, not renamed) |
| 2026-09-16T04:20Z | [Comprehensive code review](2026-09-16T0420Z-comprehensive-code-review.md) | the tree at `3cf4dd6` | Every file again. **`main` fails its own suite** (2 of 774, since `d70cb2e`) and CI has been red since 08-25 with nothing reading it; **`install.sh --tools-only` silently reverted the experiment baseline on 08-19** — trials 6–12 ran under `autosusp=N,power=on` with the mode stamp still saying experiment; docs outrun by the alt-1 evidence in README, BRIEF, evidence/README, the bug report and three tools' verdicts. 122 findings: 10 HIGH, 39 MED |
| 2026-09-17T22:51Z | [Front-door review](2026-09-17T2251Z-front-door-review.md) | `0f25bea` — README, BRIEF, `patches/bluez/`, `docs/bug-report.md`, `docs/issues.md`, read as a maintainer arriving from a patch and as a stranger with a different controller | Everything both readers need exists and is not where they look: README disowns 660 of its 746 lines and presents the retired model; the mails carry no way back to the record; the bug report asks for the fix its own body argues against; `issues.md` stops at EX-021. Delivers a README skeleton, the patch mail-body note, and the order of work |
| 2026-09-22T17:00Z | [The kernel Bluetooth tree's patch workflow as practised](2026-09-22T1700Z-kernel-bluetooth-workflow-as-practised.md) ([survey output](2026-09-22T1700Z-kernel-bluetooth-workflow-survey-output.txt)) | `MAINTAINERS`, 312 kernel series on patchwork (133 accepted), last 300 Bluetooth commits, 87 human comments; tips of `bluetooth-next`, `bluetooth`, mainline and three stable branches fetched | **Acceptance is silent and lint is advisory here too**: 53 % of accepted kernel series had a bot fail/warning, 33 % a tester fail, 4.5 % a maintainer comment; 39 % were v2+. `VerifyFixes` is the one check nobody fails. `Fixes:` on 173 / 300 commits, `Cc: stable` on 61. **Sashiko**, the Linux Foundation's automated reviewer, reads every list submission and the maintainer quotes it to submitters — an adversarial machine review is part of the workflow whether asked for or not |
| 2026-09-21T09:00Z | [BlueZ's CI workflow as the maintainers built and practise it](2026-09-21T0900Z-bluez-ci-workflow-as-practised.md) ([survey output](2026-09-21T0900Z-bluez-ci-workflow-survey-output.txt)) | `bluez/action-ci` source, `doc/maintainer-guidelines.rst`, `bluez/bluez` pull requests, 1000 patchwork entries (137 BlueZ series, 63 accepted with bot checks), last 300 commits | The operator challenged "wait for the maintainer"; measured instead. **GitHub PRs are the bot's CI vehicle: 0 merged of 1073, "only for CI and testing purposes"; a v2 is a new series id and therefore a new PR by the maintainers' own design — no commit can be added to an existing one.** 25 of 63 accepted series (40 %) carried a CheckPatch/GitLint fail or warning when applied, the maintainer's own among them; Rule 2 exempts verbatim logs from the line limit. Lint is advisory; a v2 by mail is the contributor's outlet and is within practice either way |
| 2026-09-20T03:00Z | [The BlueZ CI bot on both patches](2026-09-20T0300Z-bluez-ci-bot-results.md) | the list's bot replies to `0001` (`14831546`) and `0002` (`14831547`), 2026-09-19 22:05/22:10 as recorded (zone not settled: no file in the repository holds the mailbox headers); patchwork check states for the 60 most recent bluetooth patches | **Builds, smatch, scan-build, valgrind, distcheck all PASS; no code finding.** CheckPatch: the one known quoted-line warning each. GitLint: B3 hard tabs in the quoted C of both messages — the only actionable item, a v2 with spaces is the operator's call. TestFunctional: the same two `test_bap_unicast_set_transport_*` tests fail on **twelve patches from ten unrelated series since 09-17**, one touching only `monitor/` — the bot's baseline, not ours; no reply owed |
| 2026-09-20T01:00Z | [Deep review of the repository](2026-09-20T0100Z-deep-review.md) ([verbatim](2026-09-20T0100Z-deep-review-verbatim.md)) | whole project, read around `b618a1e`; evidence, narrative, kernel history, tooling, tests, CI, docs, experiment design | **"High-quality investigation, strong fault localization, incomplete causal proof."** One harness defect, **confirmed from the CI log and fixed**: three label/retraction assertions passed green with `rg: command not found` because `\|\| true` made a failed search look like an empty one — they had never run in CI. `fix-proposal.md` banner-superseded (R2-29 closed). The experiment ladder — a kernel with `dc16388d45ec`, QCA setup separated from automatic reset — recorded as BRIEF §9.6, the operator's decision |
| 2026-09-20T00:00Z | [Follow-up to the comprehensive review, at e19fd61](2026-09-20T0000Z-comprehensive-review-followup-at-e19fd61.md) ([verbatim](2026-09-20T0000Z-comprehensive-review-followup-at-e19fd61-verbatim.md)) | the response to the review, re-checked by execution at `c99dd7d`/`e19fd61` | **"Substantial, verified progress; not fully closed."** All 14 standalone checks passed in the reviewer's environment; five edge cases exposed incomplete fixes — passive close said `survived`, `BT_TRIAL_PROBE=0` probed, a colliding pre-existing file was overwritten then deleted, no-sanitiser was exit 0, abort still deleted untracked evidence — **all five fixed with tests**; every named residual sentence corrected; the earlier "fixed" labels on DR-06/07/08 were narrower than the findings and say so now |
| 2026-09-19T22:00Z | [Comprehensive review at 682d15c](2026-09-19T2200Z-comprehensive-review-at-682d15c.md) ([verbatim](2026-09-19T2200Z-comprehensive-review-at-682d15c-verbatim.md)) | whole tree at `682d15c`, executed locally; BlueZ `ebbb4ee3`, Linux master `40288c92` + `v7.0` | **BlueZ patches credible and narrow; the controller narrative overstated in two consequential ways, both confirmed here:** the quirks entry for `13d3:3503` **landed upstream on 2026-08-07** (`dc16388d45ec`, master only), and `len 27 mtu 9` is a 3×9-byte split, not an overflow. Causal wording softened. Five tooling defects fixed with behavioural tests (capture rotation, sanitiser manifest, passive autostop + tracked abort, uninstall `.disabled`, usbstate by VID:PID); one R2 closure (R2-88) was wrong and is reopened-then-fixed; DR-10/11 open |
| 2026-09-19T19:00Z | [Third independent review of the BlueZ patches](2026-09-19T1900Z-third-independent-bluez-patch-review.md) | `patches/bluez/0001`, `0002` at `f068921`, against BlueZ `c73fa2f9a` and master `ebbb4ee3`; own review list, formed before reading the first review | **Submit both, no code changes, no should-fix.** Nits only (75-char `Fixes:` trailer, identical diagnostic string). Adds two facts our record lacked: `confirm_cb()` already checks `setup->stream` before the accept starts (now one sentence in `0002`'s message), and two failed completions ran the no-clients branch in the ten seconds before the fatal one. Found the task document's mail-notes path 404s — fixed. Same disagreement with the first review's fallback lead, from the same log |
| 2026-09-19T17:00Z | [Second independent review of the BlueZ patches](2026-09-19T1700Z-second-third-party-bluez-patch-review.md) | `patches/bluez/0001`, `0002` at `f068921`, against BlueZ master `ebbb4ee3` (2026-09-18); formed before reading the first review | **No blocker. One SHOULD FIX, message only** (`0001` attributed the kernel's `segfault` line to the daemon log; it is in the kernel log beside it) — fixed. Disagrees with the first review's index-fallback lead for the same reason our verification did. Both defects still present at `ebbb4ee3`. "After the wording correction, no remaining issue that should delay submission" |
| 2026-09-19T15:00Z | [Disposition of the R2 review](2026-09-19T1500Z-r2-disposition.md) | all 122 R2 findings against `e4482a5`, each from a check run today (`scripts/r2-checks*.sh`) | **n/a 37 · done 41 · partial 6 · kept 2 · open 36** (HIGH 2: BL-03/BL-08 at the code; MED 15; LOW 19). The register had rows for 14; this is the baseline the rest are measured against, ordered as the review recommended |
| 2026-09-18T07:00Z | [Third-party review of the BlueZ patches](2026-09-18T0700Z-third-party-bluez-patch-review.md) | `patches/bluez/0001`, `0002` at `cccf0fe`, cross-checked by the reviewer against BlueZ master `2401054` (2026-09-17) | **Accept both; submit independently.** Both defects confirmed at current master. The reviewer read our exhibit's label `START_SERVICE_DISCOVERY` on opcode `0x0023` at face value and built an index-fallback hypothesis on it; **the label was ours and wrong**. Re-reading the archived 08-14 daemon log refuted the hypothesis and **reconstructed the crash line by line** (Command Status `0x00`, same opcode as the request sent 2.05 s earlier, client list empty). Six follow-ups as `TP-nn` |
| 2026-10-20T23:09Z | [Contribution opportunities](2026-10-20T2309Z-contribution-opportunities.md) | every STATUS issue and submission row, the mesh notes, the userspace items, against patchwork, BlueZ and GitLab trackers, Launchpad and bluetooth-next (lore refused) | **A pending kernel series, "Fix SCO setup failures after an abandoned setup", fits our call-audio area (U7, U8) and leaves btusb's notification untested; mesh `I12` has no fix anywhere; every userspace item is still open in Ubuntu 24.04.** 25 items as `CO-nn`: what we can contribute, what needs work first, what is unexplored (the unknown-handle SCO messages at 6 of 9 hang-ups) |
| 2026-10-20T23:32Z | [Source investigation task](2026-10-20T2332Z-source-investigation-task.md) | a brief for outside reviewers, not a review: the code behind the open items of the report above, following `SOURCE-REVIEW-TASK.md` of 2026-09-26 | Nine items in priority order (U7 and the abandoned-setup series, the unknown-handle SCO messages, btusb's notify path, mesh `I12` and the pending mesh patches, `M-2`, U12's backport, U11/U3, U10, and four lower ones), each with the questions to answer and what to send back |
| 2026-10-21T00:09Z | [Source investigation: the first reviewer's answer, checked](2026-10-21T0009Z-source-investigation-reviewer-1.md) ([verbatim](2026-10-21T0009Z-source-investigation-reviewer-1-verbatim.md)) | the answer to the task above, against bluetooth-next `27731ba09195`, Ubuntu's `7.0.0-38` source, the series' diffs and BlueZ 5.72 | **U7's kernel path holds, sharper than stated:** `hci_connect_sco()` hands a new connect the old eSCO connection while its Disconnect is pending, and since that connection is still `BT_CONNECTED` (not `BT_DISCONN`), `sco_connect()` marks the socket connected at once with no setup; the abandoned-setup series does not touch it. `a14d59725` does not apply to 5.72 (hunk 2). "corrupted SCO packet" also fires for data of a deleted connection. M-2 holds. The rest restates the brief, with two small errors |
| 2026-10-21T00:33Z | [Source investigation: reviewers 2, 3 and 4, checked](2026-10-21T0033Z-source-investigation-reviewers-2-4.md) ([2](2026-10-21T0033Z-source-investigation-reviewer-2-verbatim.md), [3](2026-10-21T0033Z-source-investigation-reviewer-3-verbatim.md), [4](2026-10-21T0033Z-source-investigation-reviewer-4-verbatim.md), tooling marks removed) | the three answers, against bluetooth-next `27731ba09195`, Ubuntu `7.0.0-38`, PipeWire 1.0.5, BlueZ 5.72, GNOME 46.7 | **All four reviewers agree on U7's kernel path; all four mislabel the state** (`BT_CONNECTED`, not `BT_DISCONN`, so the new socket is connected at once and PipeWire 1.0.5 takes it, then loses it with `ECONNABORTED` and no retry). Confirmed new: btusb's 2→1 SCO defect (alt 0 with a link left), `mesh_send_sync()` losing a failed add, the U12 backport recipe, the U4 caching guard. Our own `docs/issues.md` U7 sentence corrected |
| 2026-10-28T03:00Z | [Documentation alignment](2026-10-28T0300Z-documentation-alignment.md) | the foundation documents and the significant subdirectory READMEs, against facts re-verified that day from git, patchwork, kernel.org, Launchpad and the laptop; six low-cost reviewers on the long files, every finding verified | **32 inconsistencies, each with its cause.** Five causes repeat: per-event updates scoped to two files left README ten days behind; BRIEF's hand-off was appended to, not replaced, so its state block contradicted its newest item; a dossier's log was written and its front page not; the issue register and the devtools/reviews tables sit outside the update loop; a restart of the desktop capture on the laptop was never recorded. 31 fixed (the older-wording sweep and the review passages on the operator's decision); the reviews register's backfill open |
| 2026-11-07T12:18Z | [U29 source investigation task](2026-11-07T1218Z-u29-source-investigation-task.md) | the brief for outside reviewers: the exact versions that ran, the incident from the capture, four items | — (a task, not an assessment) |
| 2026-11-07T13:41Z | [U29: the second reviewer's answer, checked](2026-11-07T1341Z-u29-source-investigation-reviewer-2-verbatim.md) | the answer, against the running BlueZ 5.72 tree, Ubuntu `7.0.0-42`, gnome-bluetooth 46.0 and the bluetoothd journal of 09:38–09:41 | **"br-connection-unknown" is fixed upstream by `a6ac17f0e393`** (5.78): AVDTP got `ECONNREFUSED` at every connect (the log), which 5.72's A2DP turns into `-EAGAIN`; the kernel picks `ECONNREFUSED` through the 100 ms disconnect timer after failed security. Item 1 and the GNOME label rule hold; all 14 commits exist; the gnome-bluetooth Ubuntu delta still unread |
| 2026-11-07T14:01Z | [U29: the second reviewer's follow-up](2026-11-07T1401Z-u29-reviewer-2-follow-up-verbatim.md) | the checked answer above | No new claim; agrees with the checks (the `ECONNREFUSED` chain, the named-row qualification, the timeout as intended) and orders the next steps: the `a6ac17f0e393` backport with a regression test, the gnome-bluetooth Ubuntu delta then a pairing-error test, the row lifetime under emulation |
| 2026-11-07T14:15Z | [U29: the sixth reviewer's answer, checked](2026-11-07T1415Z-u29-source-investigation-reviewer-6-verbatim.md) | the answer, against the running 5.72 tree, Ubuntu `7.0.0-42`, BlueZ master `a80671987`, the 09:38 capture and the bluetoothd journal | **The capture confirms §3.1(a):** the laptop paged the headset and SDP brought the ACL up without authentication, so both profiles failed authentication on a connected link and got `ECONNREFUSED` from the 100 ms timer; no errno fix can say "key". Holds: the item 1 controls (30.48 s, 30.65 s), the ten temporary 0/1 pairs, the emulator ignoring the IO-capability refusal reason. Wrong: master *does* use the lost-bond reason (`53db78000`, `17a227b77`), §6.1's withdrawal (the callback creates the file; no error in the journal), one commit subject (`9b8646a44`) |
| 2026-11-07T15:00Z | [U29: the second reviewer's third message](2026-11-07T1500Z-u29-reviewer-2-third-message-verbatim.md) | the sixth reviewer's checked answer and the first emulator test; written before the second test's result | No new claim. Taken into U29: evaluate master's `Device1.Disconnected` reason before any new API; a regression matrix for a lifetime change, of which the reproduction already covers 0x18, 0x1A and advertising stopping, and not yet no-Flags, paired/trusted, or a connection or pairing in progress |
| 2026-11-07T15:15Z | [U29: the second reviewer's fourth message](2026-11-07T1515Z-u29-reviewer-2-fourth-message-verbatim.md) | recommendation and a draft GNOME report | Recommends both tracks locally, with no submission without the author's yes; carries a draft gnome-bluetooth report for the author to work from. Both tracks started 11-07 (a BlueZ lifetime patch with its regression matrix; a runtime check on gnome-bluetooth master `adf070af`) |
| 2026-11-07T20:00Z | [U29: the second reviewer's fifth message](2026-11-07T2000Z-u29-reviewer-2-fifth-message-verbatim.md) | the GNOME runs on master and with MR !137 | Agrees the GNOME step is !137, not a new issue; asks for tests of a device removed during pairing and of deliberate versus peer cancellation (started), and a local extension for `AuthenticationRejected` (not started: who writes a GNOME patch is the author's decision). Its second part, about another contributor, is not kept here |
| 2026-11-16T13:00Z | [CO-46 noble stable-update request: reviewer 7's points, checked](2026-11-16T1300Z-co46-noble-sru-review-checks.md) ([reviewer 7's answer](2026-11-16T1300Z-co46-noble-sru-review-reviewer-7-verbatim.md)) | one reviewer's points on the stable-update request for the journalctl file-count slowdown, each checked against systemd 255.4 source and new measurements on frozen copies of journals | **None rejected; two partly accepted.** The test plan now compares one frozen copy and checks exit status; "archived files cannot change" is removed (vacuum can unlink, hole-punch or truncate them, and both builds fail alike); completed host timings replace extrapolated ones; one debdiff route; a neutral title. The reproducer's "exponent" lines and the length of the bug body stay as they were |
| 2026-11-22T12:40Z | [Kernel contributions: readiness and state](2026-11-22T1240Z-kernel-contributions-readiness.md) ([work log](2026-11-22T1240Z-kernel-contributions-review-worklog.md)) | every kernel contribution, sent or possible: its dossier, STATUS, the index, BRIEF; upstream read live (patchwork, the stable queue, bluetooth-next) | **Readiness 0–100 from nine gates per item, 25 items.** Top: CO-43 E and CO-44 (89), CO-38 (83). None ran on the laptop in its current form, and only CO-43 E and CO-44 have checked dry runs. Since 11-16 upstream: the maintainer's accepted `1d7a52778858` covers the mesh ground of CO-04, CO-05, CO-14 and CO-06, capped until re-tested. CO-35's 7.3.y requests are queued by the stable team itself, so they are not to send. Cen Zhang's v2 overlaps CO-05 and CO-12. 43 consistency findings in the log |
| 2026-11-22T15:13Z | [Five kernel submissions for outside review](2026-11-22T1513Z-five-kernel-submissions-for-outside-review.md) | the five highest in the readiness report (CO-43 E, CO-44, CO-38, CO-22, CO-43 BT-24/25), every patch and mail verbatim with its SHA-256; built by `scripts/kernel-review-pack/build_top5.py` | — (a request for review, self-contained: no repository path or link). Re-checked that day: all four kernel patches apply to bluetooth-next `cf357cfc025e`, both BlueZ tests to master `1adfe662efef`, and CO-22's pair, in its order, to all seven stable tips |
| 2026-11-23T22:00Z | [Evidence for three open decisions: five answers, checked](2026-11-23T2200Z-three-decisions-evidence-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 on precedents for CO-44's trailer, CO-43 1/3's stable tag and CO-26's `Fixes:` (findings only) | Checked in the tree: post-split btusb fixes reached 6.18/6.12/6.6/6.1 `btusb.c` (one by manual adaptation, 7.3 by taking the split as a dependency); an MGMT/SMP correction was reverted from stable for breaking bluetoothd; two ASUS ID backports were reverted for needing new firmware. **CO-44 `Fixes:` only (4 of 5); CO-43 1/3 `Cc: stable` (5 of 5); CO-26 variant A (5 of 5).** CO-22's mail gains one sentence: its firmware files ship since 2015 |
| 2026-11-24T03:00Z | [Submission spacing, test disclosure and the remaining order: four answers, checked](2026-11-24T0300Z-spacing-disclosure-order-findings-and-checks.md) | reviewers 2, 3, 6 and 7 on bursts of independent sends, netdev's disclosure rule, and CO-02/CO-22's slots (findings only) | No rule spaces independent first postings; same-day bursts by Cen Zhang and Kevin Dewald all landed (checked in git): register R-6, BRIEF's spacing rule replaced. Accepted Bluetooth commits state test-only delays and injection in the body (`9838a80096ba` and 7 more, checked): register M-6. **CO-38, CO-44, CO-43 1/3–3/3 and CO-26 A/B now say in the body how each bug was found and reproduced**; patch-ids unchanged |
| 2026-11-23T21:30Z | [Four questions to the outside reviewers: answers checked](2026-11-23T2130Z-four-questions-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 on CO-44's stable trailer, stable-line testing, CO-43 1/3's rename and testing notes (findings only) | **Keep the running batch.** Checked: the upstream CI lists 11 testers (6lowpan added) and picks by file (`mgmt.c` → mgmt and mesh; `drivers/` → none); a real cherry-pick of 1/3 is clean on all seven tips; CO-44's precedent is in no stable line. CO-44: as packaged (2), `Cc: stable` (2), `noautosel` (1); 1/3: `Cc: stable` (5 of 5), path note 3 to 2; short notes, no tables |
| 2026-11-23T21:00Z | [The `Fixes:` and `Cc: stable` question: outside answers, checked](2026-11-23T2100Z-fixes-and-stable-trailers-question.md) | reviewers 1, 2, 3, 6 and 7 on one focused question (findings only) | `Fixes:` records a bug's origin and still makes a commit an AUTOSEL candidate; the documented opt-out is `stable+noautosel` (checked); November Bluetooth practice: 14 of about 100 `Fixes:` commits carry `Cc: stable` (checked). All four back the current trailers on CO-38, CO-44 and CO-43 2/3, 3/3; three of five favour `Cc: stable` on CO-43 1/3, which waits for the affected-line tests; CO-26: variant A (2, 3, 6, 7) against B (1), and its message no longer calls it a cleanup; BUSY return kept out (4 of 5). Reviewer 6 measured that `Fixes:`-only Bluetooth commits almost never reach 7.3.5; rechecked: right for 7.3.5, but 7.3.6 (released 11-23) took 36 of 87 and 6.18.65 has 24 of 87, so the stable team does pick them, weeks later |
| 2026-11-23T20:10Z | [Intermediate recheck of the send packages, checked](2026-11-23T2010Z-intermediate-recheck-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 from their own earlier reviews, on `main` at `5d16a4353fd1` (findings only; full texts kept privately) | **All earlier points applied; no code defect; no reason for another round before CO-38.** Acted on: one image per patch in the current-tips testing (CO-38 goes days before CO-44); both BlueZ tests re-exported alone on master `1608f8361`. CO-26's `MGMT_STATUS_BUSY` return recorded as its own candidate. Upstream moved after the recheck, so all testing is redone on the new tips |
| 2026-11-23T18:30Z | [Five outside rechecks of the send packages, checked](2026-11-23T1830Z-repository-recheck-review-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 on `main` at `18dcc5c8` (findings only; full texts kept privately) | **All five: the four packages are technically ready; earlier holds withdrawn; no code defect.** Fixed: the "unchanged" testing notes of CO-38/CO-44; both regenerated on `cf357cfc025e` (patch-ids unchanged); `[PATCH BlueZ]` on CO-38's test; CO-43 2/3's reset clause in the body, qualified to vendor-reset controllers; 1/3's note attributes the multi-URB case; stale STATUS/issues pointers; two README leftovers. Stable tags stay the operator's |
| 2026-11-23T17:57Z | [Considerations on the project as a whole](2026-11-23T1757Z-project-considerations.md) | an outside reviewer's opinion after the whole-project review of 11-15, its five rechecks, the upstream check of 11-22 and the foundation-documents review of 11-23; almost no new reading, nothing run | **Opinion with reasons, not findings.** Strengths: real defects found and proved, corrections made in the open, the receiving side's work done for them. Losses: one fact written in many places and corrected in one; preparation outrunning sending (nothing sent from 10-28 to 11-23 while about fifteen packages were prepared); the size of the record. First steps proposed: send CO-38, then CO-44; file the Ubuntu bluez bugs; send CO-22 after the queue check. Checked on 11-27 in the page of 00:00Z |
| 2026-11-23T17:38Z | [The foundation-documents review rechecked](2026-11-23T1738Z-foundation-documents-recheck.md) | the same reviewer, one lookup per finding on `main` at `418331c7` | FD-15 to FD-17 and FD-19 are gone with the new hand-off. The state block's FD-11, FD-12, FD-18 and FD-21 and the README items were still open then. New: directory names shortened with `…` in the hand-off. All answered in the 08:00Z file |
| 2026-11-23T08:00Z | [The foundation-documents review: each finding checked and answered](2026-11-23T0800Z-foundation-documents-review-findings-and-checks.md) | FD-01 to FD-21 and the recheck's new finding, each re-checked on the tip | **Fixed:** README (the count, the overtaken mesh patch, the E1 exhibits, the heading's date, the CO-35 queue wording, `btusb_main.c`, "sent, no reply", a note above the pre-cause BT-1 block) and BRIEF's state block (CO-02 v2, the mesh line, E3 retired, CO-04 and the Jiale Yao reply closed, wording). Full paths in the hand-off. FD-20 settled (`8b71499` and `a56141e` are on `main`). FD-07 left on purpose |
| 2026-11-23T03:53Z | [Review of the foundation documents](2026-11-23T0353Z-foundation-documents-review.md) | an outside reviewer: `README.md` in full and `BRIEF.md` to the end of its hand-off on `main` at `7bb47fc6` (copied from the research branch; the companion upstream-check detail page differs in one quoted trailer, reworded, corrected 2026-12-05) | 21 findings, none in code. The one that matters before a send (FD-15: the hand-off's "Patch ready" list named overtaken items) was already fixed by that morning's new hand-off |
| 2026-11-23T05:40Z | [When a BlueZ test for a kernel fix is posted: the practice](2026-11-23T0540Z-bluez-test-with-kernel-fix-practice.md) | 11 kernel-fix/tester pairs since 2025-11 (BlueZ and bluetooth-next history, patchwork dates, the list archive) | **The same day, as its own BlueZ thread** (7 of 11), often applied before the kernel fix; no maintainer objection to a test failing on unfixed kernels; the maintainer himself asked for one. CO-44 and CO-38 follow it |
| 2026-11-23T04:04Z | [Five kernel submissions: five outside reviews, checked](2026-11-23T0404Z-five-kernel-submissions-review-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 on the 15:13Z document (findings only; full texts kept privately), each claim re-read in bluetooth-next `cf357cfc025e` and BlueZ `1adfe662efef` | **No correctness defect found in any of the five kernel diffs.** Changes: rewrite CO-38's BlueZ test (388 lines → a focused case; a lone instance 2 already shows the bug); trim CO-44's message; one three-patch btusb series with the leak fix first, on a public base, with one `Fixes:` (`19cfe912c37b` is an incomplete repair, checked) and a multi-URB test; shorten CO-22's mail. `Cc: stable` and the laptop soak are the operator's |
| 2026-11-22T15:19Z | [Every possible contribution checked against upstream](2026-11-22T1519Z-contributions-upstream-check.md) ([detail](2026-11-22T1519Z-contributions-upstream-check-detail.md)) | every row of the contribution register, kernel, BlueZ, Ubuntu and desktop, against upstream trees, patchwork, the stable queue, Launchpad and the trackers (ported from branch `research/contributions-upstream-check-20261122`; one quoted trailer paraphrased) | **Five kernel items overtaken by others' applied fixes** (CO-04, CO-05 1/2, CO-06, CO-14 by the maintainer's `1d7a52778858`; CO-12 by Cen Zhang's `d7e77168da`, which corrects the readiness report of 12:40Z). Backport candidates: CO-22, CO-35 for 6.18/6.12/6.6 (rebase onto the queued sibling patches), the Ubuntu bluez upload. No sign that anything was taken from this repository |
| 2026-11-22T15:26Z | [Which kernel patch to send first: five outside rankings, checked](2026-11-22T1526Z-first-submission-ranking-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 on the 11-14 document: weighted "easy first submission" models (findings only; full texts kept privately) | **CO-38's kernel patch alone first (4 of 5), CO-44 second (all 5)**; mesh, CO-02 v2, CO-21 and the CO-35 backports later. Checked on 11-22: CO-44's notes still long (235 words); CO-26 is now a standalone candidate (the maintainer's fix took CO-05 1/2's lock, not CO-26's error path); BT-25 alone needs regenerating; the SCI and 7.3.y ECRED requests are moot (queued) |
| 2026-11-24T04:00Z | [CO-25 reply v6: four reviews, checked, and v7](2026-11-24T0400Z-co25-reply-v6-review-findings-and-checks.md) | reviewers 2, 3, 6 and 7 on the reply to Zijun Hu (findings only) | All four: revise before sending. Fixed in v7: no claim that the rampatch is the fix; files claimed only for the one device measured; the two groups of three IDs told apart (0b05:1825 is QCA6174); 74 links split 58/16; recovery as in the report; his point conceded first. Exact-file dry run: 7 recipients |
| 2026-11-24T04:48Z | [CO-38 for outside review](2026-11-24T0448Z-co38-for-outside-review.md) | self-contained request for an independent review of the CO-38 kernel fix and its BlueZ test, before sending (no repository links) | Both patches verbatim (the blocks apply to bluetooth-next `ffb95458a0f7` and BlueZ `1608f8361886`; patch-ids a15c80fa, 70a48730), the defect with code, test results on seven trees, changes since the 11-23 round, seven questions |
| 2026-11-24T05:30Z | [CO-38 outside review: five answers, checked](2026-11-24T0530Z-co38-outside-review-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 on the CO-38 kernel fix and BlueZ test (findings only) | No change to either diff. Kernel message: the Advertising Removed clause dropped, "alone" and "sent" fixed, "observed" added. BlueZ: a lore-link and merge-order note below `---`. Recipients: linux-kernel omitted; Brian Gix is the operator's call (last active 2023, gmail). Mesh-boundary test later |
| 2026-11-25T09:30Z | [CO-38: clean, extended review request](2026-11-25T0930Z-co38-clean-extended-review.md) | self-contained, with no earlier verdicts: the current kernel patch (with the hardware result below `---`) and BlueZ test, verbatim; nine checks asked to be done independently | Blocks apply to bluetooth-next `f57f78086ab5` and BlueZ `1608f8361886` (patch-ids a15c80fa, 70a48730). Only errors block the send: false claims, incorrect code, or what a maintainer would reject |
| 2026-11-25T10:30Z | [CO-38 clean review: answers, checked](2026-11-25T1030Z-co38-clean-review-findings-and-checks.md) | the clean, extended round on CO-38 (findings only; updated as answers arrive) | Reviewer 1: send both, **no errors**, all nine checks done against the trees; three preferences recorded, not applied |
| 2026-11-26T01:00Z | [CO-38: recheck of the final files](2026-11-26T0100Z-co38-recheck-final.md) | self-contained recheck request: the signed kernel patch and the BlueZ test, verbatim as they would be sent; every change since 11-25 with its reason; the facts on copying linux-kernel | Blocks apply to bluetooth-next `f57f78086ab5` and BlueZ `79162c108911` (patch-ids a15c80fa, 70a48730) |
| 2026-11-26T08:00Z | [CO-38: recheck after the hardware run](2026-11-26T0800Z-co38-recheck-after-hardware.md) | self-contained request: the final signed kernel patch and its BlueZ test as they would be sent; only the kernel patch's notes below `---` changed, after the run on the real controller and the closing of the test gaps | — (a request; answered in the page of 16:00Z) |
| 2026-11-26T16:00Z | [CO-38 recheck after the hardware run: findings and checks](2026-11-26T1600Z-co38-recheck-findings-and-checks.md) | reviewers 1, 2, 3 and 6 on the request of 08:00Z (reviewer 7 may follow), then the reads of 16:15Z and 17:15Z (findings only; full texts kept privately) | **No defect in either diff; kernel patch: send (all four, one after note changes).** BlueZ test split: hold, send after coordination, send. Done: the tester sentence rewritten without the false form one reviewer proposed; a note that no test has a mesh instance present during the read; "le_num_of_adv_sets + 1" in the message (patch-id unchanged); linux-kernel not copied (all agree). The later reads: all say send, three text edits applied, no change after the last |
| 2026-11-26T16:15Z | [CO-38: final recheck after the last round](2026-11-26T1615Z-co38-final-recheck.md) | self-contained request: the signed kernel patch and the BlueZ test as they would be sent, with the two text changes made since the 08:00Z round | — (a request; answered in the page of 16:00Z: all four said send, nothing false) |
| 2026-11-26T17:15Z | [CO-38: the polished final version](2026-11-26T1715Z-co38-final-polish-recheck.md) | self-contained request: the same patches with three small text edits, each proposed by the reviewers; diffs and patch-ids unchanged | — (a request; answered in the page of 16:00Z: all five said send, no change followed) |
| 2026-11-26T19:00Z | [CO-38 BlueZ test: send now, or after the fix is applied?](2026-11-26T1900Z-co38-bluez-test-timing-recheck.md) | self-contained request, after the kernel fix was sent at 16:19 UTC that day: the plan to wait for bluetooth-next against sending the test now, with the evidence for the change | — (a request; answered in the page of 22:15Z) |
| 2026-11-26T22:15Z | [CO-38 BlueZ test, timing recheck: findings and checks](2026-11-26T2215Z-co38-bluez-test-timing-findings-and-checks.md) | reviewers 1, 2, 3 and 6 on the request of 19:00Z (reviewer 7 may follow; findings only) | **All four: send now.** None found anything false in the BlueZ patch. The plan to wait is replaced; when to apply stays the maintainer's call. The two sentences below `---` reworded; diff and patch-id `70a48730` unchanged |
| 2026-11-26T22:30Z | [CO-38 BlueZ test: final text before sending](2026-11-26T2230Z-co38-bluez-test-final-recheck.md) | self-contained request: the test's notes below `---`, rewritten from the reviewers' positions; diff, message and patch-id unchanged | — (a request; the four answers are summarised at the head of the next request, all "send") |
| 2026-11-26T22:35Z | [CO-38 BlueZ test: the text as it will be sent](2026-11-26T2235Z-co38-bluez-test-send-ready.md) | self-contained request: the final read of the BlueZ test after two small wording points were applied to its notes | — (a request; no findings page for it in this directory) |
| 2026-11-27T00:00Z | [The project considerations of 11-23: where each point stands](2026-11-27T0000Z-project-considerations-checks.md) | each point of the outside reviewer's page of 11-23, weighed against what happened in the following three days | **Nothing here is a decision.** Done or overtaken: CO-38 sent 11-26 with its BlueZ test; one item in flight; upstream checked by tree; CO-22 held since 11-26 after Qualcomm's answer. Still open: the Ubuntu bundle unfiled; test reports on the maintainer's mesh fix; a rule for review rounds. Larger points (records, code, tests, evidence, direction) are the operator's to decide |
| 2026-11-27T03:30Z | [Considerations on the project as a whole, from inside the work](2026-11-27T0330Z-project-considerations.md) | a companion to the outside reviewer's page of 11-23, written by those who prepared and sent the recent work; opinion with reasons, little re-read | — (opinion, not findings). States what the project now is: the hang's cause is answered (a missing device-table entry left the controller on ROM firmware); the work became a steady source of small, well-evidenced fixes; Qualcomm's 11-26 answer shifted the meaning of the fix, not the measurement |
| 2026-11-27T03:45Z | [Plan of further actions](2026-11-27T0345Z-plan-of-further-actions.md) | a proposed order of work from the state of 11-27, under the operator's rules (one item at a time, focused rounds, the operator sends and signs) | — (a proposal; nothing decided). Stage 0 reconciles upstream state first, since three same-day replies were missed on 11-26; stage 1 answers what upstream already gave, starting with the four review points on gvfs !369 |
| 2026-11-27T04:50Z | [CO-25: the acknowledgement to Qualcomm, for one focused review round](2026-11-27T0450Z-co25-acknowledgement-review.md) | self-contained request: our short reply to Zijun Hu on the thread about the QCA9377 ROM-firmware hang, with the thread so far and the draft | — (a request; answered in the page of 19:10Z) |
| 2026-11-27T04:56Z | [The reaction to the reviews of 11-22 and 11-23, checked](2026-11-27T0456Z-reaction-to-the-reviews-of-11-22-and-11-23.md) | an outside reviewer, `main` at `5135be27` against the eight research-branch pages (copied to `main` unchanged on 2026-12-05) | Every page taken in and answered accurately where checked. Four small points (an index line, CO-38's check source, BRIEF's CO-02 bullet, plan step 9), answered on 2026-12-05 |
| 2026-11-27T05:00Z | [Addendum to the plan of further actions](2026-11-27T0500Z-plan-of-further-actions-addendum.md) | corrections and additions to the plan of 03:45Z from a re-read of the registers the same morning; the plan itself left as written | — (corrections and open questions, nothing decided). CO-02 v2's shape is settled in the register: patch 1 plus a folded non-sleeping 2/2, the air-mode mismatch patch later and alone; this supersedes the 11-02 recommendation to send them together. The Ubuntu bundle's open points are questions, not conflicts |
| 2026-11-27T19:10Z | [CO-25 acknowledgement: round 1 findings, the change made, and round 2](2026-11-27T1910Z-co25-acknowledgement-round1-findings-and-round2.md) | five answers on the reply to Zijun Hu; the one change; the request for round 2 (nothing sent) | **One finding, from all five:** v1 read his "WAR" sentence as a fact it does not state (that the Rome 3.2 files are the workaround). v2 states only what his "no" establishes and does not interpret the rest; the offer to test and the rest stay |
| 2026-11-27T19:20Z | [CO-25 acknowledgement: round 2 findings, one line changed, and round 3](2026-11-27T1920Z-co25-acknowledgement-round2-findings-and-round3.md) | five answers on v2, our checks, and round 3 covering only the changed line | Three said send as is, one send with an optional nit, one not yet. **Accepted:** "that answers the main question" dropped, since his reply settled only the first of the question's two parts. v3 |
| 2026-11-27T19:30Z | [CO-25 acknowledgement: round 3 clean, ready to send](2026-11-27T1930Z-co25-acknowledgement-send-ready.md) | the five answers on v3 and the file to send, with its SHA-256 | **All five: send v3, no change, no finding.** Mail-lint clean, reply-header check passes, dry run "Result: OK" with 7 recipients. The operator sends it; the record follows (lore copy, STATUS row, sent-mails line) |
| 2026-11-30T23:44Z | [gvfs !369: the revision after the maintainer's review, for an outside review](2026-11-30T2344Z-gvfs-369-revision-review.md) | self-contained request on the merge request "cdda: Refuse to open invalid and non-audio tracks": the bug, the posted patch and the maintainer's review, the revised patch and its tests, the proposed replies, open questions | — (a request; answered in the page of 12-01T23:23Z) |
| 2026-12-01T23:23Z | [gvfs !369 revision: round 1 findings and checks](2026-12-01T2323Z-gvfs-369-revision-round1-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 on the request of 11-30 (findings only; full texts kept privately) | **No defect that affects a conforming disc.** Reviewers 1, 3 and 7: push (3 and 7 after a reply correction); 2: a minor revision; 6: not yet. Our request cited the wrong standard (ECMA-130); the audio-CD rule is IEC 60908 clause 17.5.1, checked. Adopted: an explicit empty range in `do_enumerate()` and the other text fixes; the package was being rebuilt |
| 2026-12-01T23:48Z | [gvfs !369: can a stricter track check take away audio people play today? (research request)](2026-12-01T2348Z-gvfs-369-real-world-discs-research-request.md) | self-contained request for research, not code review: real discs that break the rules the fix enforces | — (a request; answered in the page of 12-02T00:02Z) |
| 2026-12-02T00:02Z | [gvfs !369: real-world discs, findings and checks](2026-12-02T0002Z-gvfs-369-real-world-discs-findings-and-checks.md) | six answers (reviewers 1, 2, 3, 6, 7 and one extra) on the research request, with what we checked marked (findings only) | **Nothing the listing shows today is lost;** every loss is on the direct open of a typed name, and FUSE stats before opening. A first track above 1 is a gain. Track 0 (a hidden pregap) was to stay refused at this point, with its cost stated to the maintainer; the Track 0 exception came later (page of 12-02T03:45Z) |
| 2026-12-02T00:29Z | [gvfs !369: do audio CDs number their tracks out of sequence? (research request)](2026-12-02T0029Z-gvfs-369-track-numbering-followup-research-request.md) | self-contained follow-up request: gaps, repeats, descending or non-consecutive numbers on real discs, and what libcdio does with them | — (a request; answered in the page of 02:30Z) |
| 2026-12-02T00:40Z | [gvfs !369: round 2 of the outside review (linked version)](2026-12-02T0040Z-gvfs-369-revision-round2-review-request.md) | the changes since round 1 and the replies, with links to repository files rather than the full text | — (a request; the same round in self-contained form is the page of 03:30Z) |
| 2026-12-02T02:30Z | [gvfs !369: out-of-sequence track numbers, findings](2026-12-02T0230Z-gvfs-369-track-numbering-findings.md) | reviewers 1, 2, 3 and 6 on the follow-up request (reviewer 7 unavailable; findings only) | **No real disc found with gaps, repeats, descending or non-BCD numbers; the standards forbid them and authoring tools write consecutive numbers.** `1 <= first <= N <= last <= 99` is the model libcdio already uses, so the check removes no track libcdio can present. Kernel source not checked here |
| 2026-12-02T03:30Z | [gvfs !369: round 2 of the outside review (self-contained)](2026-12-02T0330Z-gvfs-369-revision-round2-review-selfcontained.md) | the round-1 changes, the research, the full revised commit, tests including a run on a real drive, and the proposed replies | — (a request; answered in the page of 03:45Z) |
| 2026-12-02T03:45Z | [gvfs !369: round 2 and the cross-review, findings and decisions](2026-12-02T0345Z-gvfs-369-round2-findings-decisions-and-final-texts.md) | ten answers: five round-2 answers and each reviewer's reading of the other four (findings only) | **All ten: change a little, then push; no functional defect.** Adopted: `has_pregap()` passes the range check first; "the first track", not "track 1"; the audio-flag reasoning corrected; two `GError` leaks fixed. Kept: Track 0 in the same commit, `Fixes:`. The offer to drop Track 0 is the operator's decision |
| 2026-12-02T15:00Z | [gvfs !369: final check before the push, round 3](2026-12-02T1500Z-gvfs-369-final-check-round3-selfcontained.md) | self-contained request: the final commit, tests and the texts to post | — (a request; answered in the page of 20:00Z) |
| 2026-12-02T20:00Z | [gvfs !369: round 3 findings, decisions and the texts to post](2026-12-02T2000Z-gvfs-369-round3-findings-and-final-texts.md) | reviewers 1, 2, 3, 6 and 7 on the final commit (findings only) | **All five: push; no code defect.** One push as is; four after text corrections. Adopted, in comments and texts only: the real-drive claim made true by a rerun on the exact final build with all 13 tracks compared, "Track 0 opens too" reworded, parser bounds, "as before" removed. An audio check in `has_pregap()` not adopted |
| 2026-12-02T21:30Z | [gvfs !369: recheck of the final version, round 4](2026-12-02T2130Z-gvfs-369-final-recheck-round4-selfcontained.md) | self-contained request: the final commit, all tests including the real-drive run of this exact commit, the texts to post | — (a request; answered in the page of 21:40Z) |
| 2026-12-02T21:40Z | [gvfs !369: round 4 findings, and the push-ready texts](2026-12-02T2140Z-gvfs-369-round4-findings-and-PUSH-READY-texts.md) | reviewers 1, 2, 3, 6 and 7 on round 4, and the answers to round 5 (findings only) | **Round 4: all five say push `f11b5795` unchanged;** two text edits and a rebase onto the current tip (the newer commits touch only translations); corrections to our own review packets. **Round 5: all five say push, zero changes,** and post the texts as written |
| 2026-12-02T22:00Z | [gvfs !369: last recheck before the push, round 5](2026-12-02T2200Z-gvfs-369-last-recheck-round5-selfcontained.md) | self-contained request: the same commit, with the two text changes and the record's corrections since round 4 | — (a request; answered at the end of the page of 21:40Z: all five say push, no change) |
| 2026-12-03T00:00Z | [gvfs !369: the texts to paste](2026-12-03T0000Z-gvfs-369-texts-to-paste.md) | the replies and the force-push comment approved in rounds 4 and 5, laid out for copying, each maintainer comment quoted | — (texts, not an assessment). Status on 12-03: comments 1 to 5 already posted; only the description update pending |
| 2026-12-03T01:00Z | [gvfs !369: the merge-request description update, round 6](2026-12-03T0100Z-gvfs-369-description-update-round6-selfcontained.md) | self-contained request after the push of 12-03 (`5b722652`): replace the posted description, or keep it and append an update section | — (a request; answered in the page of 01:30Z) |
| 2026-12-03T01:30Z | [gvfs !369 round 6: findings and the final append](2026-12-03T0130Z-gvfs-369-round6-findings-and-final-append.md) | reviewers 1, 2, 3, 6 and 7 on the description update, with checks made on 12-03 (findings only) | **All five: append, do not replace;** nothing in the posted description is wrong. The edits adopted are tabulated in the page. Checked: CI for the pushed commit succeeded; the attached test program builds and its seven table rows match on master and on the pushed commit |
| 2026-12-03T03:30Z | [Independent work plan, 2026-12-03 04:25 to 09:00 CET](2026-12-03T0330Z-plan-until-0900.md) | the plan for the operator's absence: five tracks (CO-44; CO-02 v2; CO-27; the staleness and overtake sweep; repository health), with the limits that still held | — (a plan, not an assessment). No sends, posts or sign-offs; no laptop actions; tests only in containers or QEMU; review rounds stay on CO-44 |
| 2026-12-03T05:00Z | [CO-44 focused review request](2026-12-03T0500Z-co44-focused-review-request.md) | self-contained: the kernel patch and BlueZ test, the 12-03 measurements on seven tips, the earlier round's changes | — (a request) |
| 2026-12-03T08:00Z | [Hand-off of 2026-12-03, 04:25 → 09:00 CET](2026-12-03T0800Z-hand-off-of-2026-12-03-morning.md) | what was done that morning, decisions for the operator, housekeeping (renamed and reworded 2026-12-05) | CO-02 v1 can deadlock without `f99caa0d2467`; CO-43 1/3 overtaken; access-audit green; the D-4 log-copy facts |
| 2026-12-04T16:00Z | [CO-44 round 1: findings, checks and changes](2026-12-04T1600Z-co44-round1-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7, then their cross-review (full texts kept privately) | Diff approved by all five, unchanged. Message narrowed ("direct mapping"); the test's drop counted once through `expect_hci_command_done`; hook return checked; apply-after note. BT-30 registered |
| 2026-12-04T17:15Z | [CO-44 round 2 request](2026-12-04T1715Z-co44-round2-review-request.md) | the changed parts only | Superseded on 2026-12-05 by the complete record below, before it was sent |
| 2026-12-05T00:46Z | [`main` since 11-27: what changed, and considerations](2026-12-05T0046Z-main-since-11-27-considerations.md) | an outside reviewer, `main` from `5135be27` to `d33eb6e2` (copied to `main` with three quoting lines reworded) | Six points by urgency: CO-02 v1 note now; record the Drive-copy decision; working-method wording; register cells; a "sends"/"references" correction; a rule for off-topic finds |
| 2026-12-05T02:30Z | [The 12-05 project review: checks and actions](2026-12-05T0230Z-main-since-11-27-review-findings-and-checks.md) | each point of the two pages above, checked | All taken except two that are the operator's (off-topic rule, review-round end). CO-02 v1 note drafted; decision recorded in BRIEF §7; wording fixed and the probe widened; register cells current |
| 2026-12-05T03:00Z | [CO-44: the complete record, a final review, and `Cc: stable` research](2026-12-05T0300Z-co44-complete-record-and-stable-research.md) | self-contained: Part A the whole of CO-44 for a final verdict; Part B the stable question as research, with a dataset (`contributions/CO-44-…/stable-research-20261205/`) | — (a request). Tagged Bluetooth fixes of 7.2/7.3 reached their stable branches 245 of 246, `Fixes:`-only 247 of 280; precedents RFKILLED (selected everywhere) and `c1cec2bbbeb5` (nowhere) |
| 2026-12-05T04:00Z | [CO-02 v1: a "do not apply" note on its thread, review request](2026-12-05T0400Z-co02-v1-note-review-request.md) | self-contained request: whether to send a note withdrawing the series "fix SCO connection reuse" (sent 10-27), to whom and in which thread, and whether every statement holds | — (a request; no findings page in this directory. The next request records the outcome: six reviewers agreed to send the note now, as a reply to the cover letter, found two factual errors and several overstatements) |
| 2026-12-05T07:00Z | [CO-02 v1 note: review request, round 2](2026-12-05T0700Z-co02-v1-note-round2-review-request.md) | the revised note, with every change from round 1 and its check (for example `f99caa0d2467` is already in mainline); asks about the stable list in Cc, on which round 1 split three to three | — (a request; no findings page in this directory. The later requests record the outcome) |
| 2026-12-05T07:30Z | [CO-02 v1 note: the agreed text, round 4](2026-12-05T0730Z-co02-v1-note-round4-agreed-text.md) | the agreed note, its dry run and the corrected supporting record; its text calls round 3 an earlier round, though the file of the round 3 check carries a later time | — (a request, with the text settled: no Cc to the stable list (four to two), no `hci_conn_del()` sentence, one clause on the lock cycle (all six). Dry run "Result: OK", seven recipients; not yet posted when written) |
| 2026-12-05T08:00Z | [CO-02 v1 note: final text check, round 3](2026-12-05T0800Z-co02-v1-note-round3-final-text-check.md) | the note as intended to be sent, with round 1's changes and the two points the cross-review settled | — (a request; its outcome is in the round 4 page above: four approved as is, two asked for one clause) |
| 2026-12-05T08:15Z | [CO-44, focused round 2: findings, checks and changes](2026-12-05T0815Z-co44-round2-findings-and-checks.md) | reviewers 1, 2, 3, 6 and 7 on the round 2 request of 12-04 17:15Z (answers stored privately) | **No defect in either diff; all five: send the kernel patch.** Changes: the message's "direct" reworded; the testing note separates the two campaigns and says hung-task detection was added; two blank lines in the BlueZ test (a BlueZ style rule, confirmed; new patch-id `2653a1e97353c8c3`, being re-measured). One reviewer rebuilt both patched files from the mails: blobs and patch-ids match |
| 2026-12-05T17:18Z | [Defect classes in the Linux Bluetooth stack and a test-suite vision, for independent review](2026-12-05T1718Z-bluetooth-defect-classes-and-test-suite-vision-for-outside-review.md) | self-contained document: about forty defects found by the project, a classification tree, ways to find every member of a class, and a test-suite design; sections 5 to 8 are a plan, nothing built | — (a request, with ten questions in section 10; "this already exists" is the answer most wanted). Its section 3 is checked in the page of 12-06T01:00Z |
| 2026-12-06T01:00Z | [Section 3 of the vision document, checked against the registers](2026-12-06T0100Z-vision-section-3-checked-against-the-registers.md) | every bullet and id of section 3 of the page above, against STATUS, issues, the contributions index and BRIEF, as of `main` at `96a2f64a`; the vision page itself not edited | **54 rows: correct 25, state missing or wrong 15, imprecise 12, wrong 2 (BT-10, CO-41); no id undefined.** Nine corrections to the classification, for example BT-10 is a self-deadlock under a lock (not a backport without its dependency), BT-4 is a negative length limit in a decoder, BT-23 and BT-24 are races (parked, not leaked) |
| 2026-12-08T07:30Z | [CO-02 v2 focused review request](2026-12-08T0730Z-co02-v2-focused-review-request.md) | self-contained: v1 and why it was withdrawn, the two kernel patches regenerated on bluetooth-next `37d36a7c7d90` and the BlueZ test in full, the race argument with code lines and interleavings, the 12-08 retest, the one behaviour difference, the 2/2 sentence true only without `f99caa0d2467`, the stable-trailer variants | — (a request; twelve questions, the central one whether refusing instead of waiting closes the race v1's patch 3 closed) |
| 2026-12-12T20:00Z | [X9, the BlueZ CI bot: review request](2026-12-12T2000Z-x9-bluez-ci-bot-review-request.md) | self-contained, off-topic: the CI bot tells submitters that an applied series must be resent; the cause in `cleanup_pr.py`, two commits, the pull request text, the unit test and its results | — (a request; nine questions) |
| 2026-12-12T23:00Z | [X9, round 1: reviewer 2's findings and what was done](2026-12-12T2300Z-x9-round1-reviewer-2-findings-and-checks.md) | sixteen findings, each checked: bad patchwork answers, the unreadable series, the mail's claims, the test's gaps | submit after changes; all taken but two that the reviewer himself advises against; three commits now |
| 2026-12-12T23:30Z | [X9, the BlueZ CI bot: round-2 review request](2026-12-12T2330Z-x9-bluez-ci-bot-round2-review-request.md) | self-contained: what changed since round 1, the three commits in full, the unit test's and the replay's results, the pull request text | — (a request; nine questions) |
| 2026-12-13T02:30Z | [X9, round 2: the reviewers' findings and what was done](2026-12-13T0230Z-x9-round2-findings-and-checks.md) | six reviewers, a cross-review and their answers to the owner's remarks: 25 findings, each checked; the scope question; what was found here while reworking | all six: submit after changes; the sync's defect becomes a second patch set; one pull request or two is the owner's decision during the rounds |
| 2026-12-13T02:45Z | [X9, the BlueZ CI bot: round-3 review request, two patch sets](2026-12-13T0245Z-x9-round3-review-request.md) | self-contained: the mail fix (A, 3 commits) and the sync fix (B, 4 commits) in full, their unit tests, the replay of the whole bot (19 runs), the comparison of the mails with the tree (7 of 24 wrong), both pull request texts | — (a request; ten questions) |
| 2026-12-13T04:00Z | [X9, round 3: the reviewers' findings and what was done](2026-12-13T0400Z-x9-round3-findings-and-checks.md) | five distinct answers (the sixth text was a copy): 33 findings, each checked; verdicts per patch set; what is left open | A: submit after small changes, now made; B: split verdicts, held; all five: two pull requests, A first |
| 2026-12-13T05:00Z | [X9, the BlueZ CI bot: round-4 review request](2026-12-13T0500Z-x9-round4-review-request.md) | self-contained: every change since round 3, before and after; A (3 commits) for a last look; B (4 commits) held, with the options for it; unit tests, 19 variants, the replay (23 runs), both pull request texts; research asked for the owner's two decisions | — (a request; eight questions) |
| 2026-12-14T05:00Z | [X9, round 4: the reviewers' findings and research, and what was done](2026-12-14T0500Z-x9-round4-findings-and-checks.md) | six answers with their own research: 23 findings, each weighed and checked where it could be; what they found about the state the sync fix repairs; the evidence corrected | A: four "submit", two "after one correction", which is made; B: all six "do not send now, offer it"; all six: two pull requests, A first |
| 2026-12-14T05:30Z | [X9, the BlueZ CI bot: round-5 review request, two pull requests as a pair](2026-12-14T0530Z-x9-round5-review-request.md) | self-contained, second issue (the first covered A alone): A's one change since round 4 (the whole mail composed before the close); B as a draft pull request beside A, the owner's preference, with what was kept from round 4's advice; both patch sets in full, their tests, the replay (23 runs), both texts | — (a request; six questions) |
| 2026-12-15T00:15Z | [U36: a headset disconnected by hand connects again two seconds later. Research request](2026-12-15T0015Z-u36-research-request.md) | self-contained: three dated attempts with the HCI capture and the logs, what was read in BlueZ, gnome-bluetooth and the kernel, the 2020 list thread, the owner's proposal of a short central hold; asks outside reviewers for their own reading of the source, the exact candidates for a change, and a search of outside sources | — (a research request; seven tasks) |
| 2026-12-15T03:00Z | [U36: six research answers, and what was checked](2026-12-15T0300Z-u36-research-findings-and-checks.md) | where the six agree; thirteen findings checked in source, in the log and in named documents (the Hands-Free Profile's rule on reconnecting after an explicit release, the headset's manual, a timer in current BlueZ that completes such a reconnection, a wrong revision in our request); where they differ; six experiments, none run | all six: a real defect for the user, not a breach of the documented API; change bluetoothd if anything; measure the headset's retries before any patch; ask on the list first |
| 2026-12-15T06:00Z | [U36: the cross-review after the experiments, and what was checked](2026-12-15T0600Z-u36-cross-review-findings-and-checks.md) | six cross-reviews of the answers, of our reaction and of the laptop and emulator experiments; seven of our statements narrowed to what the runs show; one logged case of "suspend, then disconnect"; source points the reviewers disagreed on, checked; process points accepted; five further experiments, none run | all six: ready for a question on the linux-bluetooth list, not for a patch; no mechanism or number chosen in it |
| 2026-12-15T23:00Z | [U36: the reviewers on the route (finished work, not a question), and where the work stands](2026-12-15T2300Z-u36-route-reviews-findings-and-checks.md) | six answers to the owner's objection and six cross-reviews; the qualifications kept (one solution, "complete" not "final", a short mail, a stop rule, criteria before comparing); what they called open against the evening's runs; nine criteria for choosing between two candidate fixes | all six withdraw "ask first": a finished, tested patch (RFC if it changes what Disconnect means), one solution |
| 2026-12-15T23:05Z | [Project status review: operative knowledge](2026-12-15T2305Z-project-status-review-operative-knowledge.md) | written at the owner's request from working knowledge: summary, contents, a short form and a detailed form of what is in hand (U36 with every measurement, the two candidate fixes and their criteria, BT-31, X9, the items waiting, tooling, corrections, open questions, lessons) | — (a status record) |
| 2026-12-15T23:05Z | [Addendum to the status review: clarifications](2026-12-15T2305Z-project-status-review-operative-knowledge-addendum-clarifications.md) | fifteen points of the status review checked one by one against the result files, the commits and the records; four corrections; two gaps closed (the hand-off did not name the work in hand; the history ended a day early); three things left open and named | — (a check of the status record) |
| 2026-12-21T03:49Z | [gvfs !369 and libcdio: the complete answer, final check, round 9](2026-12-21T0349Z-gvfs-369-and-libcdio-complete-answer-final-check-round9-selfcontained.md) | self-contained request for a "no objection" or an objection on each of seven pieces: both gvfs commits, the libcdio commit with the per-track guard chosen by experiment (13,824 fake-driver combinations, 27 crafted images), all tests rerun on libcdio's head of 12-20, eight stated limits, the texts to post | — (a request) |
| 2026-12-18T14:00Z | [gvfs !369 and libcdio, round 8: findings and final texts](2026-12-18T1400Z-gvfs-369-libcdio-round8-findings-and-final-texts.md) | reviewers 1, 2, 3, 6, 8 and 9 on the round-8 request (findings only; full texts kept privately), with the texts to post | **No code defect in any of the three commits; all six: push both gvfs commits as they are.** Adopted: wording of one comment and of the messages, a libcdio test case for tracks 97 to 99, text corrections. A known limit recorded: an audio first track does not prove an audio pregap (CD-i Ready) |
| 2026-12-18T11:01Z | [gvfs !369 and libcdio: the final revision, round 8](2026-12-18T1101Z-gvfs-369-and-libcdio-final-revision-round8-selfcontained.md) | self-contained request: the two changes folded into commit 2 since round 7 (Track 0 only with an audio first track; one sector lookup for file info), both gvfs commits and the libcdio commit in full, tests on simulated drives, images, a real disc, upstream's current configuration and under a leak checker, the texts to post | — (a request) |
| 2026-12-18T07:00Z | [gvfs !369, round 7: findings and checks](2026-12-18T0700Z-gvfs-369-round7-findings-and-checks.md) | reviewers 1, 2, 3, 6, 8 and 9 on the round-7 request (findings only; full texts kept privately) | **Both commits: push (four as is, two after small changes). The libcdio draft was stale: current libcdio has a second symptom.** Adopted: the commit message says which revision ran on the real disc. Not adopted: two minority code changes, recorded as open points. Two more defects in the file registered (X10, X11) |
| 2026-12-18T04:54Z | [gvfs !369: the revision after the maintainer's second review, round 7](2026-12-18T0454Z-gvfs-369-second-maintainer-review-revision-round7-selfcontained.md) | self-contained request: his four requests of 12-10 verbatim, two commits in full (leak fixes; the change with `has_pregap()` taking the sectors and file info for Track 0), tests on simulated drives and an image, the replies, a draft report for libcdio | — (a request) |
| 2026-12-18T04:45Z | [Qualcomm offered firmware: what to answer and how to test it, round 1](2026-12-18T0445Z-co25-qualcomm-firmware-offer-reply-round1-selfcontained.md) | self-contained request on the unanswered mail of 12-07 on the CO-25 thread: the thread, what the offered files are, why the kernel would not load them under their names, the test plan with its guard, the proposed reply, three options | — (a request) |
| 2026-12-18T04:47Z | [CO-02 v2, the promised second version: focused review, round 1](2026-12-18T0447Z-co02-v2-sco-connect-reuse-promised-second-version-round1-selfcontained.md) | the request of 12-08, never given out, re-issued unchanged with a section on the tree of 12-18: both patches still apply; no build or test on the new tip; five newer commits to weigh | — (a request) |

---

## Action register

Live status of every recommendation, keyed to the IDs in the report. **This table is the
current truth; the report is history.** Each row carries a command that decides its own
status — run it rather than trusting the column.

Legend: **done** · **partial** · **open** · **blocked** (waiting on a decision, not on work)

### From `2026-08-13T1214Z-unit-testing-assessment.md`

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| UT-01 | Guard `systemd-analyze` in `repo-validate` | done | `d016249` | `grep -c 'command -v systemd-analyze' devtools/repo-validate` → 1 |
| UT-02 | `tests/` + devtools in both READMEs | done | `d0a4704` | `grep -c 'devtools/coverage' README.md` → ≥1 |
| UT-03 | `tests/README.md` house rules | done | `d016249` | `test -r tests/README.md` |
| UT-04 | CI: validate + suite + coverage floor | done | `d016249` | `test -r .github/workflows/checks.yml` |
| UT-05 | Table-driven awk fixture harness | done | `d016249` | `tests/run-tests --section "awk libraries"` |
| UT-06 | Fixtures for `trial-summary.awk` | done | `d016249` | `ls tests/fixtures/trial-summary/*.in \| wc -l` → 5 |
| UT-07 | Fixtures for `trial-sco-table.awk`, `stage2.awk` | done | `795705e` | `tests/run-tests --section "awk libraries"` — 17 cases across 3 libraries |
| UT-08 | Journal seam `tools/lib/journal.sh` | done | `d016249` | `test -r tools/lib/journal.sh` |
| UT-09 | Convert `bt-phase`, `bt-boot-provenance` | done | `d016249` | `tests/run-tests --section "whole tools" \| grep 'journal seam'` |
| UT-10 | Convert the remaining journal-reading tools | **partial** 15/25 | `8abfd75` | `reviews/verify.sh` — prints converted vs remaining |
| UT-11 | `lib/phase.awk`; delete the Python extractor | done | `d016249` | `test -r tools/lib/phase.awk`; extractor gone: `grep -c re.search tests/run-tests` → 0 |
| UT-12 | Split `tests/run-tests` into per-area files | **open** — now the single largest file in the repo | — | `wc -l tests/run-tests` |
| UT-13 | Settle `repo-scan`'s pre-existing hits, then add to CI | done | `383b991` + merge | `devtools/repo-scan . --all` → clean; step present in `checks.yml` |

### From `2026-08-13T1244Z-coverage-strategy.md`

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| CS-01 | Test `sanitize-logs.sh` (+ fix its awk gate) | done | `795705e` | `tests/run-tests --section "sanitize-logs"` |
| CS-02 | Test `install.sh` / `uninstall.sh` dry run | done | `795705e` | `tests/run-tests --section "install.sh and uninstall"` |
| CS-03 | Test the devtools against a scratch repo | done | `795705e` | `tests/run-tests --section "publish gates"` |
| CS-04 | Test `bt-capdiff`/`bt-sco`/`bt-context`/`bt-incident` via `BT_*` overrides | **done** — btmon was never the blocker; it emits text, so it is a `PATH` stub | `7276bb0` | `tests/run-tests`; fixtures in `tests/btmon/` |
| CS-05 | Convert + test `bt-actions` (seam) | done | `795705e` | `grep -c 'journal.sh' tools/bt-actions` → 2; `tests/run-tests --section "whole tools"` |
| CS-06 | `bt-logvolume`, `bt-boot-stats`, `bt-timeline.sh` | done | `def19bc` | `tests/run-tests --section "whole tools"` |
| CS-07 | `bt-env-history`, `bt-boot-list`, `bt-boots` | done | `def19bc` | `tests/run-tests --section "whole tools"` |
| CS-08 | A sysfs/device seam, then `bin/bt-hang-watchdog` | done | `795705e` | `devtools/coverage \| grep bt-hang-watchdog` → 81.8% |
| CS-09 | Argument/refusal paths only for the hardware-bound five | **partial** — `bt-sco`/`bt-capdiff` remain (need `btmon`) | `8abfd75` | `tests/run-tests --section "whole tools"` |

### From session 3 — the reporting tools and the machine-bound tools

Not a new report: these close CS-08's successors and the Group 1/2 work described in the
[work log](2026-08-13T1214Z-coverage-effort-worklog.md). Each row is a tool that was at
0% and the seam that reached it.

| Tool | Was | Now | Seam added | Findings |
|---|---|---|---|---|
| `bt-status` | 0% | 81.7% | `BT_SYSFS_USB`, `BT_SYSFS_BT`, journal | one verdict, two exit codes |
| `bt-postmortem` | 0% | 73.2% | sysfs + journal | — (introduced `SEAM-ADVICE`) |
| `bt-health-report.sh` | 0% | 78.0% | `BT_SYSFS_MODULE`, `BT_METRICS`, journal | `column(1)` unguarded; advice line corrupted by my own seam pass |
| `bt-exhibit` | 0% | 94.7% | none needed (`BT_REPO` existed) | missing sanitiser treated as safe; address in `--cmd` published verbatim |
| `bt-verify-install` | 0% | 82.4% | `BT_UDEV_DIR`, `BT_MODE_STAMP` | — |
| `verify-restored.sh` | 0% | 86.1% | `BT_INSTALL_SH`, `BT_HEALTH_DIR`, sysfs, journal | — |
| `bt-diagnose` | 0% | 91.8% | `BT_SYSFS_USB`, journal | — (added `bt_journal_available`) |
| `bt-mode` | 0% | 98.0% | every path, plus `--dry-run` | — |
| `bt-verify-kernel-mechanism` | 0% | 95.9% | `BT_MODULES_DIR` | `hexdump` absent ⇒ every device ID reported ABSENT |
| `bt-state` | 0% | 94.9% | sysfs + journal | — |
| `bt-health-snapshot` | 0% | 100% | `BT_METRICS`, sysfs, journal | — |
| `bt-evidence` | 0% | 92.8% | `BT_EVIDENCE_STATE`, `BT_TRACE_DIR`, sysfs, journal | — |
| `bt-mark` | 0% | 100% | `BT_SYSFS_USB` | — |
| `bt-dyndbg` | 0% | 73.6% | `BT_DYNDBG_CTL`, append-writes | — |
| `bt-sco` | 0% | 59.0% | **btmon on `PATH`** | — |
| `bt-capdiff` | 0% | 86.6% | **btmon on `PATH`** | overlap bound manufactured disagreements at both edges; one-sided loss described as two-sided |
| `bt-trace` | 0% | 38.0% | `--check` | — |
| `bt-usbmon` | 0% | 53.1% | `--check`, `BT_USBMON_DEBUGFS` | tracked mode 100644 — exits 126 from a checkout |
| `devtools/repo-save` | 0% | 83.3% | none needed (scratch repo + `--no-push`) | — |

**Two figures in the table below are floors, not gaps.** `tools/bt-actions` (16.4%) and
`tools/bt-trial` (62.2%) embed large inline awk programs, and bash traces a multi-line
command once at its opening line — so the bodies count as uncovered and can never be
otherwise. `devtools/coverage` documents this bias in its own header. A change to exclude
them was implemented and **backed out** when it moved the numerator by six unexplained
lines; see the work log. The remedy is extraction to `tools/lib/`, as was done for
`phase.awk`, and it is open.

Verify: `tests/run-tests` (329 invariants when this was written; the suite prints its own count now) and `devtools/coverage`.

**Three assertions written during this work could not fail for the reason their names
gave** — a row-width check blind to a blank column, a sandbox check using `[[ -e ]]` with
a glob, and a `PIPESTATUS` check that `$?` satisfied under `pipefail`. All three were
written carefully and all three passed. They are recorded in the work log, and they are
the argument for mutation-testing *every* new check rather than the interesting ones.

### From `2026-08-13T1517Z-test-classes-and-mocks.md`

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| TC-01 | Action-tool mocks + spy for the watchdog | done — **not as `device.sh`** | `795705e` | `tests/run-tests --section "bt-hang-watchdog"` |
| TC-02 | CI-gated system round trip (`--apply` both ways) | done | `795705e` | `BT_SYSTEM_TEST=1 tests/system-roundtrip`; CI step in `checks.yml` |
| TC-03 | Fixture provenance comments + real-tool contract check | **partial** | `795705e` | `devtools/journal-contract` |
| TC-04 | Mock-equivalence: real journalctl over a BUILT journal, diffed vs fixtures | done | `def19bc` | `devtools/journal-contract` — phase 2 runs without a host journal |

**TC-01 deviated from its report's design, deliberately.** The report proposed
`tools/lib/device.sh` wrapper functions; the implementation uses PATH stubs written by
the test (each recording to a spy log) plus two env-var sysfs seams (`BT_SYSFS_USB`,
`BT_SYSFS_DRIVERS`) in the watchdog itself. Wrappers would have rewritten every action
call site in the single most safety-critical tool; PATH resolution substitutes the same
tools with a two-line production diff. The report stays as written — the register records
what was built, and why it differs.

### From `2026-08-14T0443Z-why-100-percent-is-hard-here.md`

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| HC-01 | `devtools/coverage --uncovered` — list the missing lines | done | `7e9e9f2` | `devtools/coverage --uncovered tools/bt-sco` |
| HC-02 | `devtools/awk-coverage` — statement coverage via `gawk --profile` | done | `eeef93d` | `devtools/awk-coverage` → 88.2% |
| HC-03 | Exclusion list with reasons + executed-line self-check | done | `d58866f` | add a bogus entry; the run aborts |
| HC-04 | Two CI floors, one per language | done | `331e7a2` | `--min 80` shell, `--min 85` awk in `checks.yml` when it landed; on 2026-11-16 `checks.yml` has `--min 80` shell and `--min 95` awk (and `--min 75` comprehensiveness, `--min 80` python) |
| HC-05 | Fold the CI-gated round trip into the measurement (206 lines) | **open** — recommended first | — | see §5 of the report |
| HC-06 | Work the long tail with `--uncovered` (~266 lines, ~25 tools) | **open** | — | `devtools/coverage --uncovered` |
| HC-07 | Extract remaining inline awk to `tools/lib/*.awk` | **open** | — | shrinks the exclusion list rather than growing it |
| HC-08 | Raise both floors to 100% | **blocked** on HC-05..07 | — | judgement call; see §5 |
| HC-09 | The numerator counted traced lines per file and clamped to the total | done — every total before this was inflated | this commit | `devtools/coverage` vs `--uncovered`: (coverable − covered) must equal the uncovered count, for every file |
| HC-10 | `done`/`fi` with a redirect, and commented function headers, were in the denominator | done — untraceable by construction, derived by tracing both forms | this commit | `bash -x` a loop with `done < f` and with `done < <(cmd)`: only the second is traced |

### From `2026-08-15T0142Z-test-comprehensiveness.md`

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| TX-01 | `tools/bt-window` is shipped and has never been executed | done — 0% → 91%, 15 scenarios | this commit | `devtools/test-comprehension bt-window` |
| TX-02 | Drive every mode of the four units below 35% (16 verbs/flags) | done — worst unit is now 80% | this commit | `devtools/test-comprehension --min 75` |
| TX-03 | Drive the 14 refusal paths nothing has reached | done — 2 remain, both argued | this commit | `devtools/test-comprehension` — "never exercised" section |
| TX-04 | `bin/bt-capture` is Python; no instrument here measures it | done — instrumented, not stated: `devtools/py-coverage`, 85.9%, CI floor 80 | `2026-08-22` | `devtools/py-coverage --min 80` |
| TX-05 | Untested watchdog seams decide WHEN it intervenes (`BT_WINDOW`, `BT_EARLY_*`) | done — 13/13 seams driven | this commit | `devtools/test-comprehension bt-hang-watchdog` |
| TX-06 | A comprehensiveness floor in CI | done — `--min 75`, a ratchet below the current 80 | this commit | `grep -c "comprehensiveness floor" .github/workflows/checks.yml` → 1 |

### From `2026-08-14T1328Z-sandbox-escape-postmortem.md`

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| SE-01 | PATH guard for every bare-name project tool | done | `251a6cb`, corrected `6f12ad3` | reverse the guard's PATH order → 3 invariants fail |
| SE-06 | Derive the guard from `install.sh`, not from call-site spellings | done — the first derivation missed `bt-boots`, invoked via a `have()` wrapper | `6f12ad3` | break the derivation → the suite exits 2 rather than running unguarded |
| SE-02 | Decoy behind the guard, so the hazard is constructed not inherited | done | `251a6cb` | `tests/run-tests` — "no bare-name call reached a tool behind the guard" |
| SE-03 | Route every `install.sh` dry run through `BT_MODE_STAMP` | done | `251a6cb` | `grep -n './install.sh' tests/run-tests` → only via `install_dry()` |
| SE-04 | Replace the unsatisfiable `/root/exp` assertion | done | `251a6cb` | reinstate the discarding fallback in `bt-incident` → 4 invariants fail |
| SE-05 | Run the suite only in a worktree on the investigation machine | **open** — a habit, not a patch | — | see §7 of the report |
| SE-07 | The open-trial refusal is a window check — nothing re-reads the state | done — detection, not prevention | `795705e` | snapshot a trial after the baseline is taken → the closing check goes red |
| SE-08 | `bt-mode` seam check asserted absolute state, not a change | done — failed on the investigation machine for its correct configuration | `795705e` | delete a real `.disabled` mid-section → "A SEAM LEAKED" names the file |
| SE-09 | Missing-baseline branch unreachable where the project is installed | done — `BT_SHARE_DIR` / `BT_HEALTH_DIR` seams | `795705e` | drop the two seams with `baseline.tsv` installed → the assertion fails |
| SE-10 | An exclusion entry pointing at a blank line, excluding nothing | done | `795705e` | `devtools/coverage --uncovered tools/bt-health-report.sh` → 0, not 1 |

### From `2026-08-15T1752Z-comprehensive-code-review.md`

The complete per-finding disposition — all 84 CR IDs with statuses — is the catalogue
table in [the fixes document](2026-08-16T0022Z-fixes-and-elaboration-for-2026-08-15T1752Z-review.md);
[GOOD] practices carry `REVIEWED-KEEP 2026-08-15T1752Z` markers at their source sites
(`grep -rn 'REVIEWED-KEEP' --include='*' .` enumerates them). The rows below are the
HIGH/MED items only. Every behavioural change on the fixes branch is pinned by a
suite assertion observed to fail (tracker Addendum 2). The one gap Addendum 2
accepted — bt-trace's crash backoff — was closed on main (`e93319a`,
BT_TRACE_RAPID_MAX seam, bt-trace at 99%); tracker Addendum 3 records the
correction.

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| CR-01 | README volatile numbers replaced by executable sources | done | fixes branch | `grep -c '18.3%' README.md` → 0 |
| CR-42 | metrics.tsv gains `wd_early_ok` with tool-mediated migration | done | fixes branch | `tests/run-tests --section "bt-health-snapshot"` |
| CR-52 | uninstall.sh failure accumulator + INCOMPLETE banner | done | fixes branch | `grep -c 'UNINSTALL INCOMPLETE' uninstall.sh` → 1 |
| CR-56 | bt-trial `$KJ` cleanup trap | done | fixes branch | `grep -c "trap 'rm -f \"\$KJ\"' EXIT" tools/bt-trial` → 1 |
| CR-57 | civil-date arithmetic deduplicated into `tools/lib/` | done | fixes branch | `ls tools/lib/boot-hours.awk tools/lib/sco-window.awk tools/lib/actions-render.awk` |
| CR-58 | probe/abort counts exclude systemd lifecycle noise | done | fixes branch | `grep -c '^Finished Snapshot' tools/bt-trial tools/bt-env-history` → 1 each |
| CR-60 | trial-summary RESCUED column (rec[] was dead) | done | fixes branch | `tests/run-tests --section "awk libraries"` — `rescued-shown` case |
| CR-64 | postmortem counts EARLY interventions | done | fixes branch | `tests/run-tests` — "counted as an intervention" |
| CR-68 | width-check nesting | done on main | `944b1eb` | comment at the unnested block cites the finding |
| CR-72 | stale coverage exclusions | done on main; re-derived here | fixes branch | `devtools/coverage --quiet --min 80` |
| CR-73 | eval'd helper xtrace corruption | done on main | `944b1eb` | helper is sourced from a temp file |
| CR-80 | pre-fix CHANGED row re-enters the denominator at read time | done | fixes branch | `test -r tools/lib/trial-reclass.awk`; report prints the reclassification note |
| CR-84 | mawk hosts: loud skips; repo-validate blind spot | done | fixes branch | run the suite with mawk first on PATH → 582 green with skip notes |

### Check every row at once

```bash
reviews/verify.sh              # runs every row's check and prints pass/fail
devtools/coverage --uncovered  # WHICH lines are missing, not just how many
devtools/awk-coverage          # the other language, measured separately
devtools/check                 # syntax, invariants, drift, install state
devtools/coverage              # the number UT-05..UT-11 were meant to move
```

`verify.sh` is the register in executable form. It exists because the first draft of this
table shipped four verify commands that did not work — one pointed `--section` at a
comment rather than a heading, one asserted `python3` had left `run-tests` when three
legitimate uses remain, and two quoted counts that were simply wrong. A register nobody
runs rots exactly like the documentation it was meant to replace.

Coverage was **13.1%** (503/3846) when the report was written, **18.3%** at `d016249`,
**28.5%** after UT-07 + CS-02/03/05, **38.3%** (1692/4423) after the watchdog, the six
seam conversions and `bt-incident`, and **72.6%** (3685/5073) after session 3's twenty
tools. The CI floor is a ratchet below the current figure — 30 until session 3, then 65 (the shell floor in `checks.yml` is 80 on 2026-11-16).
If `devtools/coverage` prints materially less than the last figure, something regressed
and the register is stale. (Two of those points are not comparable naively: main's merge and the `./`-prefix
join fix in `devtools/coverage` both moved the denominator — the trend is what matters.)

### UT-13 — closed, from the other side

This was blocked on a publish-safety decision, not on work: `repo-scan . --all` failed on
a kernel `MODULE_AUTHOR` address and a filesystem UUID in a sanitised log, and choosing
between widening the allowlist, redacting, or dropping the check was the owner's call.

Main settled it (`b9cbf9e`..`383b991`) and went further — `devtools/check` now gates on
`repo-scan . --all` locally. The CI step has been added to match, so a pull request from a
fork is screened before anyone reads it. `devtools/repo-scan . --all` is clean on the
merged tree.

### From `2026-09-16T0420Z-comprehensive-code-review.md`

The per-finding list is the report itself (`R2-01`..`R2-122`, severity in the label).
Rows below are the HIGH items and the MED items that change what the record means;
everything else is fixed or declined by the reaction, which will add its own tracker.

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| R2-01 / R2-100 | Two suite invariants cannot pass on any host; CI red since 08-25 | **closed** | `456daba` | `compgen -G` at `:7887`; suffix derived at `:7410`; each driven to fail on purpose. Actions green on `456daba` (run 35148266458), `00138a7`, `2839ecc` — first greens since `d70cb2e` |
| R2-58 | `--tools-only` reinstalls files `bt-mode experiment` moved aside; baseline reverted 08-19 | **tool fixed; machine pending operator** | `456daba` | `install_file()` and the generated udev rule skip any destination with a `.disabled` sibling and say so; both-direction staged test in `tests/run-tests` (R2-102). Verified live: active files dated **Sep 1 05:45 — this side's own deploy** beside `.disabled` from Aug 15. The pair is still on the machine: which treatment the series continues under was the operator's decision (`BRIEF` §9.5, decided 09-16: original configuration, executed 09-17), recorded in `EX-042`. **Reopened and closed 09-18**: the fix guarded `install_file()` and the 50- rule but not the third generated file, `51-bluetooth-health-snapshot.rules`; a `--tools-only` deploy at 07:40 wrote it beside its `.disabled` sibling. `bt-verify-install` showed it within minutes; the file was byte-identical to the `.disabled` copy, removed, rules reloaded; no udev event and no snapshot unit ran in the interval (journal checked). The skip now covers all three and the staged test asserts three, both directions |
| R2-04 / R2-05 / R2-07 | README: "kept current", contradictory baseline claims, no central finding | **partial** — R2-04 closed, R2-05/R2-07 open | `456daba` (R2-04) | "kept current" now points at `BRIEF.md` and says `issues.md` stops at `EX-021`. The alt-1 finding is still absent from README (`grep -c 'alt-1' README.md` in a finding paragraph → 0); waits on the bug-report rewrite |
| R2-21 | `docs/issues.md` stale at EX-021 | **done** (re-run 2026-11-16) | in the tree | `grep -c 'EX-04' docs/issues.md` → 7 (≥1) |
| R2-25 | bug-report timing 7.6–16.2 s vs measured 2.076–2.191 s | **done** (re-run 2026-11-16) | in the tree | `grep -c '2.19' docs/bug-report.md` → 1 (≥1; the one match is a table row, `EX-038`'s 2.191 s) and `grep -c -E '7\.6\|16\.2' docs/bug-report.md` → 0 |
| R2-64 / R2-65 | `bt-trial abort` deletes tracked evidence; `autostop` probes a live controller (BL-03, BL-08) | **done** (re-run 2026-11-16) | in the tree | `grep -c 'ls-files' tools/bt-trial` → 2 (≥1; the abort path refuses when tracked files are in the directory). `autostop)` is passive since 2026-09-19; the one `hci_alive` call left in it is behind the opt-in `BT_TRIAL_PROBE=1` (`tools/bt-trial:487-488`, read 2026-11-16), so the old "→ 0 in `autostop)`" check no longer fits the code |
| R2-105 | Commit path on the machine never runs the suite and nothing reads CI | **partial** — CI is read; suite still refused while a trial is open | this commit | `devtools/ci [sha]` reads the verdict on the machine (`--wait`, `--recent`); `devtools/status` prints a CI row and goes rc=1 on a red. The suite-on-machine half stays as designed: `run-tests` refuses during an open trial, correctly, so CI is the verdict while one is open |
| R2-70 | `sanitize-logs.sh` redacts SIG base UUIDs; profile identity lost in every session log | open | — | `echo 0000110b-0000-1000-8000-00805f9b34fb \| tools/sanitize-logs.sh /dev/stdin /dev/stdout` prints it unchanged |
| R2-76 | `bt-status` counts `discovery` lines as audio | **closed** | `456daba` | `\bsco\b` and `\besco\b`; the bare form is gone from `tools/bt-status` |
| R2-81 / R2-106 | verifiers and `devtools/status` advise `--apply` in experiment mode; `.disabled` + active pair invisible | open | — | `tools/bt-verify-install` reports CONFLICT on a staged pair |
| R2-111 | Four instruments disagree on what a red suite means | open | — | each of the four exits non-zero without a figure on a red run |
| R2-114 | Exhibit index truncates 16 of 41 claims | **closed** | `2839ecc` | Extractor takes the whole `**Claim.**` paragraph; 42 rows, 0 cut, 0 empty (17 of 42 were cut at the tip). A wrapped-claim test fails against the old `grep -m1` on the same file. ⚠️ The verify command as written matches every table row — `' |$'` is the row terminator; the honest check is "no claim cell ends without `.`/`!`/`?`/`)`/`` ` ``/`*`" |
| R2-117 | patches README says the guards were never watched firing; EX-041 shows four | **closed** | `456daba` | The runtime paragraph now separates the two: `0002` fired four times (watched preventing it), `0001`'s guard has not, the 09-08 `free()` is a third crash and stays out of the submission |
| R2-119 | `reviews/verify.sh` covers 13 of ≈60 register rows | open | — | `reviews/verify.sh` prints a line per block |


### From `2026-09-17T2251Z-front-door-review.md`

The per-finding disposition — all 25 `FD` IDs — is the catalogue in
[the fixes document](2026-09-17T2251Z-fixes-for-front-door-review.md), on branch
`review/2026-09-17T2251Z-fixes` (the branch name of 09-17; whether it still exists is not checked here, and the 11-15 deletion of old remote branches did not touch the fixes document, which is a file on `main`).

| ID | Item | Status | Landed | Verify |
|---|---|---|---|---|
| FD-01 / FD-03 / FD-05 / FD-06 | README rewritten to the §7.1 skeleton; watchdog material moved to `docs/install.md`; branch map; no retired numbers | **fixed** | `b07a4ef` | `wc -l README.md` ≤ ~200; `grep -c 'being rewritten' README.md` → 0; `grep -c '287' README.md` → 0 |
| FD-02 | "For maintainers" block on the front page (BRIEF §6 + crash-site link + reproduction shape) | **fixed** | `b07a4ef` | `grep -c 'EX-041' README.md` → ≥1; `grep -c '2026-08-23T2340Z' README.md` → ≥1 |
| FD-04 / FD-24 | "Is this your problem?" — four failure modes, what transfers to another controller, why this class goes unreported | **fixed** | `b07a4ef` | `grep -c 'different controller' README.md` → ≥1 |
| FD-09 | README carries its own status copy; BRIEF labelled internal | **fixed** | `b07a4ef` | README Status block names the newest exhibit (extend `devtools/save`) |
| FD-12 | Mail-body note below `---` in both patch mails (§7.2) | **fixed** — notes written; mails not yet sent | `b07a4ef` `139deb5` | `git format-patch --notes` output shows the note below `---` and `git am` drops it |
| FD-13 | Track the `git am` verification script the README quotes | **fixed and run** — against the real BlueZ tree at `c73fa2f9a`, 6/6, after a trailer-exemption fix (its first real run flagged `0001`'s 75-column `Fixes:` as a body line) | `b07a4ef`, `694e365` | `git ls-files patches/bluez devtools \| grep -c am-check` → 1 |
| FD-14 / FD-15 | `patches/bluez/README.md` in the maintainer's order; 5.72-build sentence | **fixed** | `139deb5` | first heading after the table is the environment/runtime block |
| FD-17 / FD-18 / FD-19 / FD-20 | `docs/bug-report.md` rewritten around BRIEF §1–§3; one gate; no revision history | **fixed** — rewritten; still gated on a kernel patch before sending | `139deb5` | `grep -c 'alt' docs/bug-report.md` → ≥5; `grep -c 'Do not send' docs/bug-report.md` → 1 |
| FD-22 / FD-23 | `docs/issues.md`: BT-1 stage-2 closed against EX-023/025/029/042; alt-1 and EX-032 entries; BT-3 and BT-5 restated | **fixed** | `139deb5` | `grep -c 'EX-04' docs/issues.md` → ≥3 |

### TP — third-party review of the BlueZ patches, 2026-09-18T07:00Z

| ID | Finding | Status | Where | Check |
|---|---|---|---|---|
| TP-01 | `0001` is a real ordering defect, present at master `2401054`; patch correct, very low regression risk; accept | **no action** — agrees with the record | — | `git -C /var/cache/bt-investigation/bluez grep -n 'cp.type = rp->type' src/adapter.c` → above the `length <` check |
| TP-02 | `0002` is a real lifetime defect at the right boundary; accept; four field firings | **no action** — agrees with the record | — | `tools/bt-guards` → 0002 firings listed |
| TP-03 | Our exhibit and patch called opcode `0x0023` `START_SERVICE_DISCOVERY` (`0x003A`); the reviewer inherited it | **fixed** — label corrected in `EX-041`, patch message, `patches/bluez/README.md`, BRIEF, README, `docs/issues.md`, mail note | `EX-041` ⚠️ block | `grep -c START_SERVICE_DISCOVERY patches/bluez/0001-*.patch` → 0 |
| TP-04 | Hypothesis: the short reply reached the callback through `request_complete()`'s index-only fallback after an opcode mismatch | **refuted by the log** — the request sent 2.05 s earlier was `0x0023`, the event named `0x0023`; exact match, no fallback | `EX-041` ⚠️ block, `patches/bluez/README.md` "Notes from the route" | `grep -n -B1 'command 0x23 status: 0x00' evidence/sessions/20260814-212211-trial-stock-2-hang/bluetoothd.log \| grep -c 'command 0x0023'` → 5 |
| TP-05 | Reword `0001`'s message so it does not read as "the kernel normally emits successful parameterless Command Status" | **superseded by evidence** — the message now quotes the daemon's own last lines (Command Status `0x00`, list empty, fault), states the event, and leaves the kernel's reason open | patch `0001` body | `grep -c 'is not established' patches/bluez/0001-*.patch` → 1; `patches/bluez/git-am-check.sh <tree> c73fa2f9a` → 6/6 |
| TP-06 | Deterministic regression tests for both callbacks (unit harness / fault injection matrix) | **open** — a BlueZ `unit/` test is the maintainer's call; the matrices are in the review | — | — |
| TP-07 | Residual after `0001`'s guard: with no `type`, the no-clients branch cannot send Stop Discovery | **recorded** as a known residual, preferable to the crash | `patches/bluez/README.md` "Notes from the route" | `grep -c 'Residual behaviour' patches/bluez/README.md` → 1 |
| TP-08 | Defence in depth: `if (!stream) return FALSE;` at the top of `avdtp_stream_set_transport()` | **open** — not part of this submission; separate patch if a maintainer wants it | — | — |
| TP-09 | Capture raw `btmon` management traffic on the next occurrence to identify the kernel path that emits Command Status `0x00` for Start Discovery | **answered from the existing 08-14 capture** (`bin/bt-capture`'s copy survived the `bt-trace` rotation); the reading is kernel-side material and is held with its patch, per the practice that a kernel finding and its fix travel together | `reviews/2026-09-18T0700Z-…` §TP-09 | `ls /var/log/bt-health/capture/hci-20260814-201826.btsnoop` |

### TP2 — second independent review of the BlueZ patches, 2026-09-19T17:00Z

| ID | Finding | Status | Where | Check |
|---|---|---|---|---|
| TP2-01 | `0001`'s message says the daemon log "ends with" a sequence whose last line is the kernel's `segfault at 0`; that line is in the session's kernel log / timeline, not in `bluetoothd.log` | **fixed** — message names both sources and labels the quoted lines by origin; `mail-notes/0001.txt` likewise | patch `0001`, mail note | `grep -c segfault evidence/sessions/20260814-212211-trial-stock-2-hang/bluetoothd.log` → 0; `grep -c 'segfault at 0' …/kernel.log` → 1; `grep -c 'kernel:' patches/bluez/0001-*.patch` → 1 |
| TP2-02 | `0001` correct, no valid reply path changed; `Fixes: 3597d1377723` is the introducing commit | **no action** | — | — |
| TP2-03 | `0001` residual (no Stop Discovery without a `type`) is the right local trade | **no action** — agrees with TP-07 | `patches/bluez/README.md` | — |
| TP2-04 | `0002` correct at the right invariant and point; `drop:` preferable to new teardown; callee guard only as defence in depth | **no action** — agrees with TP-08 | — | — |
| TP2-05 | `0002` without `Fixes:` is defensible; neither cited commit is the introducing one | **no action** — matches the README's reasoning | — | — |
| TP2-06 | Regression tests: `unit/test-mgmt.c`'s socketpair harness could lock the mgmt-layer contract; the fixed callbacks are static and not reachable without a seam — follow-up, not prerequisite | **open** — refines TP-06 | — | — |
| TP2-07 | Disagrees with the first review's index-fallback lead; opcode matched, fallback not taken | **agrees with our verification** (TP-04) | `reviews/2026-09-18T0700Z-…` §TP-04 | — |
| TP2-08 | Both defects present at BlueZ master `ebbb4ee3` (2026-09-18), newer than our `c73fa2f9a` | **recorded** — not re-run locally | `patches/bluez/README.md` | — |

### TP3 — third independent review of the BlueZ patches, 2026-09-19T19:00Z

| ID | Finding | Status | Where | Check |
|---|---|---|---|---|
| TP3-01 | Both defects present at `ebbb4ee3`; `patch -p1 --dry-run` succeeds at offsets 18 / 22 | **recorded** — reviewer's observation | `patches/bluez/README.md` | — |
| TP3-02 | `0001`: every factual sentence follows from the log and `mgmt.c` (read at `f068921`, before the provenance fix of TP2-01, which this reviewer did not flag) | **no action**; divergence between reviewers recorded | review file §Verification | — |
| TP3-03 | `Fixes:` trailer is 75 characters; would not wrap | **kept** — trailer, exempt in `git-am-check.sh`; checkpatch does not flag it | — | `awk 'length>72' patches/bluez/0001-*.patch` → the `Fixes:` line only |
| TP3-04 | `0001` reuses the existing diagnostic string; a distinct one would make field logs cheaper to read | **kept** — reviewer: nit, would not delay; the ambiguity is handled by `tools/bt-guards` and EX-041 | — | — |
| TP3-05 | `confirm_cb()` already refuses the accept when `!setup->stream`; `0002` is the missing end-of-accept half | **adopted** — one sentence added to `0002`'s message, verified at `c73fa2f9a` `a2dp.c:2726` | patch `0002` | `grep -c 'confirm_cb' patches/bluez/0002-*.patch` → 1 |
| TP3-06 | Two `complete: 0x05` completions took the no-clients branch in the 10 s before the fatal Status | **recorded** as extra support, not added to the message (reviewer: not a missing sentence) | review file §Verification | `grep -c 'complete: 0x05' evidence/sessions/20260814-212211-trial-stock-2-hang/bluetoothd.log` |
| TP3-07 | Task document's `mail-notes/` path lacks the `patches/bluez/` prefix and 404s | **fixed** | `docs/review-task-bluez-patches.md` | `grep -c 'patches/bluez/mail-notes' docs/review-task-bluez-patches.md` → 1 |
| TP3-08 | No cheap `unit/` hook; `test-mgmt.c` would test `mgmt.c`, not the adapter branch | **agrees with TP2-06**; open follow-up | — | — |
| TP3-09 | Disagrees with the first review's index-fallback lead (`Unable to find request` 0 in the log) | **agrees with TP-04 / TP2-07** | — | — |

### DR — comprehensive review at `682d15c`, 2026-09-19T22:00Z

| ID | Finding | Status | Where | Check |
|---|---|---|---|---|
| DR-01 | `13d3:3503` entered btusb's quirks table upstream (`dc16388d45ec`, committed 2026-08-07, master; absent from v7.0, 6.6.y, 6.12.y); record said "matches no entry" in the present tense | **fixed** — version-qualified everywhere, commit named; the entry's setup/reset path recorded as untested | BRIEF §1/§3, README, `docs/bug-report.md`, `docs/issues.md` BT-3, `docs/missing-quirks-entry.md` | `grep -c dc16388d45ec BRIEF.md README.md docs/bug-report.md docs/issues.md docs/missing-quirks-entry.md` → ≥1 each |
| DR-02 | "27-byte frames do not fit a 9-byte endpoint" — `__fill_isoc_descriptor()` splits into 3×9 | **fixed** — wording in BRIEF, README, bug report, issues, three tools; correction blocks on EX-033/EX-037 | as listed | `grep -rn "do not fit" BRIEF.md README.md docs tools` → 0 outside correction notes |
| DR-03 | "a command into the stream wedges the controller" overstated; both named dying commands are Disconnect | **fixed** — "first command observed … gets no response; cause vs discovery not established" | BRIEF §1/§3, README, bug report, issues | `grep -c "not established" BRIEF.md` → ≥1 |
| DR-04 | "no software recovery exists" / "falsifies the author's assumption" overstated | **fixed** — "every tested recovery failed"; fallback applies, compatibility is the question | BRIEF §1/§3, README, bug report | `grep -c "Every tested recovery failed" BRIEF.md` → 1 |
| DR-05 | `bt-capture` rotation ignores a failed `prune()`; `AF_BLUETOOTH` absent → `AttributeError` | **fixed** + tests | `bin/bt-capture` | `scripts/prove-dr-review.sh` → "PASS rotation", "PASS no-socket" |
| DR-06 | `bt-incident` manifest `sanitised=yes` after sanitiser failure (= R2-77) | **fixed** + tests; `BT_SANITIZER` seam | `tools/bt-incident` | `scripts/prove-dr-review.sh` → DR-06 both PASS |
| DR-07 | `bt-trial autostop` probes at shutdown (BL-08, R2-65); `abort` deletes tracked evidence (BL-03, R2-64); and `bt-mark`, called by the closer, probed on every mark | **fixed in the checkout** + tests (spy: zero HCI commands on the passive path, through `bt-mark` too); the pinning tests replaced; **not deployed** — `install.sh --tools-only` is the operator's step, it changes every shutdown | `tools/bt-trial`, `bin/bt-mark`, `systemd/bt-trial-auto.service` | `scripts/prove-dr-review.sh` → DR-07 five PASS; `grep -c hciconfig-calls tests/run-tests` → ≥3 |
| DR-08 | `uninstall.sh` leaves `.disabled` files, declares COMPLETE | **fixed** + test | `uninstall.sh` | `scripts/prove-dr-review.sh` → DR-08 PASS |
| DR-09 | `bt-usbstate` reads port 3-3 regardless; **R2-88's "done" was a token count** | **fixed** + four behavioural tests; R2-88 reopened and closed here | `tools/bt-usbstate` | `scripts/prove-dr-review.sh` → DR-09 four PASS |
| DR-10 | committed EX-043 session cannot regenerate the 910 count (keyword-filtered `kernel.log`) | **open** — shape recorded: unfiltered bounded kernel window in `bt-incident`; supplementary exhibit from the archived boot | review file §DR-10 | — |
| DR-11 | capture timestamps are userspace receive time; declared length unchecked; drops field constant zero | **open** — shape recorded (`SO_TIMESTAMP`/`SCM_TIMESTAMP`, length check, discontinuity count) | review file §DR-11 | — |
| DR-12 | (§5) `repo-scan` derives the allowed address from the invoker's git identity | **open** — a tracked allowlist of public identities | `devtools/repo-scan` | — |

### DRF — the follow-up at `e19fd61`, 2026-09-20T00:00Z (amends DR-02/03/04/06/07/08)

| ID | Finding | Status | Where | Check |
|---|---|---|---|---|
| F1 | passive autostop recorded `survived` without measuring liveness (also with an unreadable journal) | **fixed** — new outcome `ended_unprobed`; consumers accept it; rate unchanged | `tools/bt-trial`, `tools/lib/trial-summary.awk` | `scripts/prove-dr-followup.sh` → F1 three PASS |
| F2 | `BT_TRIAL_PROBE=0` still probed | **fixed** — `== 1` at every site, `BT_TRIAL_PASSIVE` likewise | `tools/bt-trial` | `scripts/prove-dr-followup.sh` → F2 PASS |
| F3 | a colliding pre-existing file was overwritten by install and deleted by uninstall (the second half of DR-08) | **fixed** for installed files — `<dst>.pre-qca9377-bt-hang` kept and moved back, summary conditional; generated files (udev, modprobe) **not** covered → `DRF-01` open | `install.sh`, `uninstall.sh`, `docs/install.md` | `scripts/prove-dr-followup.sh` → F3 two PASS |
| F4 | no sanitiser available was still exit 0 | **fixed** — exit 1, "NOT PUBLISHABLE"; `BT_SANITIZER=none` seam | `tools/bt-incident` | `scripts/prove-dr-followup.sh` → F4 PASS |
| F5 | abort still deleted untracked evidence (DR-07's narrower half was called fixed) | **fixed** — abort keeps `<dir>.aborted-<stamp>` + `ABORTED`, no row; `--discard` deletes and refuses tracked | `tools/bt-trial` | `scripts/prove-dr-followup.sh` → F5 three PASS |
| narrative | eight residual sentences (README ×3, bug report ×4, BRIEF ×2, issues ×1) contradicting the added caveats | **fixed** — table in the follow-up file | as listed | `grep -c "any HCI command" README.md docs/bug-report.md` → 0; `grep -c "is safe" BRIEF.md docs/bug-report.md` → 0 |
| deploy | `--tools-only` skips `daemon-reload`; `TimeoutStopSec` not live until reload or reboot | **recorded** in `docs/install.md`; tools still not deployed — operator's step | `docs/install.md` | — |
| DRF-01 | backup/restore does not cover the generated files (two udev rules, modprobe drop-in) | **open** | `install.sh` | — |

### DP — deep review of the repository, 2026-09-20T01:00Z

| ID | Finding | Status | Where | Check |
|---|---|---|---|---|
| DP-01 | three negative assertions used `rg … \|\| true`; with `rg` absent in CI they passed green (log: `rg: command not found` ×3 in a green run) | **fixed** — `grep -E` with the exit code read (1 pass, 0 fail on matches, 2 broken search); an invariant forbids `rg` in the suite | `tests/run-tests` | `scripts/ci-log-search.sh <sha> "command not found"` → 0 on the next green run; `scripts/prove-neg-search.sh` |
| DP-02 | main red on a stale coverage exclusion | **already fixed** at `4c68064`/`b618a1e` (R2-112) | `devtools/coverage-exclude` | `devtools/ci b618a1e` → success |
| DP-03 | `docs/fix-proposal.md` still frames the quirk as the proposed fix (= R2-29) | **fixed** — superseded banner | `docs/fix-proposal.md` | `grep -c SUPERSEDED docs/fix-proposal.md` → 1 |
| DP-04 | next step is a controlled kernel experiment, not more logging: Build B (QCA setup on, automatic reset off) first | **recorded** as BRIEF §9.6 — a kernel build on the laptop, the operator's decision | `BRIEF.md` §9 | — |
| DP-05 | kernel version no longer predicts whether `dc16388d45ec` is present (backports); read the driver | **adopted** — bug report and BRIEF §9.6; `tools/bt-verify-kernel-mechanism` | `docs/bug-report.md` | — |
| DP-06 | unprotected `main`, 23 branches, monolithic runner (= UT-12) | **recorded** — operator's | — | — |
| DP-07 | (follow-up) the anti-`rg` guard read only `$0` and matched only `rg -`/`rg '` | **fixed** — reads `${SUITE_FILES[@]}`; matches the `rg` command token at a command start regardless of the next argument; positive control in `scripts/prove-neg-search.sh` | `tests/run-tests` | `scripts/prove-neg-search.sh` → guard detects all three shapes |
| DP-08 | (follow-up) the new proof scripts hardcoded `/root/exp/qca9377-bt-hang`; `ci-log-search.sh` could cache a failed download as the log | **fixed** — every script under `scripts/` derives the checkout from its own path; download to a temp file, `mv` on success only | `scripts/*.sh` | `grep -L 'BASH_SOURCE' scripts/*.sh` → none hardcode the path |
| DP-09 | (follow-up) `fix-proposal.md` heading still said "Fix proposal"; "destroying this device" overstates the evidence | **fixed** — heading "Historical fix proposal — superseded …"; every current-facing "destroying" is now "driving an already-wedged controller off the USB bus until power is removed — not permanent damage" (README, BRIEF, install.md, tooling-index, issues, install.sh, fix-proposal) | as listed | `grep -c "destroying this" README.md BRIEF.md docs/*.md install.sh` → 0 |

### CB — the BlueZ CI bot on the two mailed patches, 2026-09-20T03:00Z

| ID | Finding | Status | Where | Check |
|---|---|---|---|---|
| CB-01 | CheckPatch FAIL: 1 `COMMIT_LOG_LONG_LINE` warning each, the quoted disassembly / `segfault` line; 0 errors | **kept** — quoted tool output, exempt under `HACKING` §5; identical to the 09-18 local run | `patches/bluez/README.md` | `patches/bluez/checkpatch-check.sh <tree>` → 0 errors, 1 warning each |
| CB-02 | GitLint FAIL: B3 hard tabs on every quoted C line of both messages (16 / 11 lines); BlueZ's `.gitlint` does not relax B3 | **fixed — v2 sent 2026-09-21 22:47 CEST on the operator's word** (Message-IDs in `patches/bluez/README.md`). History of the row: it stood as the operator's decision: a v2 with the quoted code indented by spaces clears it; sending a v2 for a linter before a maintainer has replied may be noise. **v2 prepared** in `patches/bluez/v2/` (gitlint 0, checkpatch 0/0, `git am` 6/6), not sent. **Measured 09-21** (`reviews/2026-09-21T0900Z-…`): lint is advisory (40 % of applied series carry it), a v2 is mailed and becomes a new PR by design; nothing is ever done on GitHub | `patches/bluez/README.md` §Sent | `awk '/^---$/{exit} /\t/' patches/bluez/000?-*.patch \| wc -l` → 0 once re-indented |
| CB-03 | TestFunctional FAIL: `test_bap_unicast_set_transport_created` / `_acquire`, ASan coredumps at teardown in BAP/GATT device code; no patched function in any frame | **recorded — not ours, verified**: the same two tests fail on 12 patches from 10 unrelated series, 09-17 → 09-19, one `monitor/`-only | `reviews/2026-09-20T0300Z-…` | `scripts/patchwork-checks.sh --failed-functional 60` |
| CB-05 | **Both v1 patches applied upstream 2026-09-21T10:10-04:00** (`a734b0605`, `0bed9886c`), as sent; the v2 mails went 6.5 h later, checked against a month-old checkout, not a fetched `origin/master` | **recorded** — method gap fixed: `scripts/pre-send-check.sh` fetches, reports ALREADY APPLIED / does-not-apply; reproduces both bot verdicts on the v2 files. Verified at kernel.org (tip `17e624d1c`); sequence UTC v1 09-19 18:44 → applied 09-21 14:10 → v2 20:47; `0002` v2 "passed" as a duplicate insertion (PR #2559, lines 2697+2702). **No reply sent** (decision 09-22); v2 states watched | `patches/bluez/README.md` §Applied | `scripts/pre-send-check.sh <tree> patches/bluez/v2/*.patch` → `DO NOT SEND` |
| CB-04 | Everything else — `pre-ci_am`, BuildEll, BluezMake, bluezmakeextell, IncrementalBuild, ScanBuild, CheckSmatch, and for `0002` MakeCheck, MakeDistcheck, CheckValgrind — PASS | **recorded** | `patches/bluez/README.md` | `scripts/patchwork-checks.sh --patch 14831546` / `14831547` |

### CO — contribution opportunities, 2026-10-20T23:09Z

**Superseded on 2026-10-21 by [`contributions/README.md`](../contributions/README.md):** the
index there carries every `CO-nn` with its state and next step, and the active items have a
dossier each. The table below is kept as it stood that day.

| ID | Item | Status | Where | Check |
|---|---|---|---|---|
| CO-01 | Test the call-audio series "Fix SCO setup failures after an abandoned setup" (QEMU; btusb on the laptop only on the operator's word) | open | `docs/STATUS.md` | `grep -c "abandoned setup" docs/STATUS.md` → ≥1 |
| CO-02 | Re-read `U7` against the kernel's SCO connect path | open | `docs/STATUS.md`, `U7` | the `U7` row names the kernel's part, confirmed or ruled out |
| CO-03 | Rebuild bluetoothd (5.8 source, BT-7, `a14d59725`); then a Launchpad request for `U12` | open; install and request are the operator's | `docs/STATUS.md`, `U12` | the `U12` row carries a Launchpad bug number |
| CO-04 | Test Igor Putko's mesh patch 14888791 exactly, the device-removal lockdep case included | open | `docs/STATUS.md`, mesh row | a STATUS row records the run |
| CO-05 | The `I12` locking patch for `mesh_send_sync()` | open | `docs/STATUS.md` | `grep -c "I12" docs/STATUS.md` → ≥1 |
| CO-06 | Review reply on Jiale Yao's 14864878 | **blocked** — operator's decision | `docs/STATUS.md`, mesh row | the row records it sent or dropped |
| CO-07 | `U6` Launchpad request for the GNOME 47 meter fix | open | `docs/STATUS.md`, `U6` | the `U6` row carries a Launchpad bug number |
| CO-08 | `U10` PipeWire quirk entry | **blocked** — the operator's test sound per mode | `docs/STATUS.md`, `U10` | the `U10` row records the test |
| CO-09 | The QCA9377 entry in Ubuntu's kernel | open — watch; a request is the operator's | `docs/STATUS.md` | `scripts/btusb-has-device.py` FOUND on a stock Ubuntu btusb |
| CO-10 | Tested-by on 6.6.160-rc2 | **blocked** — operator's decision; due 2026-10-22 07:53 UTC | — | sent, or the deadline passed |

*State on 2026-11-16, for the rows whose Status above is stale (the table itself is kept as it
stood; `contributions/README.md` and `docs/STATUS.md` are current):* CO-02: the series was sent on
2026-10-27 and v2 is being prepared (`docs/STATUS.md`, Submissions). CO-03: built and tested,
staged on disk since 2026-11-13, not filed; the headset test is the operator's. CO-08: still waits
for the operator's test sound per mode. CO-09: `7.0.0-43`, which carries the entry, has run on the
laptop since 2026-11-12 22:55. CO-10: sent 2026-10-21 (`docs/STATUS.md`, the Tested-by row). The
others (CO-01, CO-04 to CO-07): see their rows in `contributions/README.md`; this table does not
track them.

## Files not listed in the tables above

Added 2026-11-16. These files were in this directory but had no row. Each is listed with its
own first heading and nothing else: no verdict is given here, and the register above does not
track them. Read a file for its content; the date in its name is when it was written.

| File | First heading |
|---|---|
| [2026-09-19T2100Z-first-reviewer-followup-kernel-mgmt-status.md](2026-09-19T2100Z-first-reviewer-followup-kernel-mgmt-status.md) | The first reviewer's follow-up on the kernel finding — 2026-09-19T21:00Z |
| [2026-09-20T0200Z-deep-review-followup-verbatim.md](2026-09-20T0200Z-deep-review-followup-verbatim.md) | Follow-up to the deep review — verbatim, from the operator's paste of 2026-09-20 |
| [2026-09-26-source-review-followup.md](2026-09-26-source-review-followup.md) | Source review — follow-up comments, 2026-09-26 |
| [2026-09-26-source-review-report.md](2026-09-26-source-review-report.md) | QCA9377 Bluetooth Hang: Source-Level Review and Upstream Fix Assessment |
| [2026-09-27-research-gnome-settings.md](2026-09-27-research-gnome-settings.md) | GNOME Settings Sound panel: U4 (Configuration row) and U6 (input meter), against upstream code |
| [2026-09-27-research-pipewire-wireplumber.md](2026-09-27-research-pipewire-wireplumber.md) | U1–U6 against upstream PipeWire / WirePlumber — source research (2026-09-27) |
| [2026-10-13T0200Z-u11-outside-research-text.md](2026-10-13T0200Z-u11-outside-research-text.md) | U11 outside research, the text |
| [2026-10-13T0200Z-u11-outside-research-web-sources.md](2026-10-13T0200Z-u11-outside-research-web-sources.md) | u11 reviewer 2: web source check |
| [2026-10-13T0200Z-u11-outside-research.md](2026-10-13T0200Z-u11-outside-research.md) | U11 outside research: claim check |
| [2026-11-12T1508Z-upstream-contributions-status.md](2026-11-12T1508Z-upstream-contributions-status.md) | Upstream contributions: what was accepted, what is still waiting (2026-11-12 15:08 UTC) |
| [2026-11-12T1537Z-all-contributions-explained.md](2026-11-12T1537Z-all-contributions-explained.md) | Every contribution, past, present and possible, explained (2026-11-12 15:37 UTC) |
| [2026-11-13T0003Z-bt17-source-investigation-task.md](2026-11-13T0003Z-bt17-source-investigation-task.md) | Source investigation task — `BT-17`: an idle QCA9377 Bluetooth controller never came back from USB runtime suspend, was reset off the bus, and returned only after a power-off (2026-11-12) |
| [2026-11-13T0120Z-registers-and-contributions-status.md](2026-11-13T0120Z-registers-and-contributions-status.md) | The registers, the bugs and the contributions: where each one stands (2026-11-13 01:20 UTC) |
| [2026-11-13T0200Z-bt17-source-investigation-reviewer-1-verbatim.md](2026-11-13T0200Z-bt17-source-investigation-reviewer-1-verbatim.md) | BT-17 source investigation — the first outside reviewer's answer |
| [2026-11-13T0230Z-bt17-source-investigation-reviewer-2-verbatim.md](2026-11-13T0230Z-bt17-source-investigation-reviewer-2-verbatim.md) | BT-17 source investigation — the second outside reviewer's answer |
| [2026-11-13T0300Z-bt17-source-investigation-reviewer-3-verbatim.md](2026-11-13T0300Z-bt17-source-investigation-reviewer-3-verbatim.md) | BT-17 source investigation — the third outside reviewer's answer |
| [2026-11-13T0330Z-bt17-source-investigation-reviewer-6-verbatim.md](2026-11-13T0330Z-bt17-source-investigation-reviewer-6-verbatim.md) | BT-17 source investigation — the sixth outside reviewer's answer |
| [2026-11-13T0400Z-bt17-source-investigation-reviewer-7-verbatim.md](2026-11-13T0400Z-bt17-source-investigation-reviewer-7-verbatim.md) | BT-17 source investigation — the seventh outside reviewer's answer |
| [2026-11-13T1100Z-bt17-patches-intermediate-review.md](2026-11-13T1100Z-bt17-patches-intermediate-review.md) | Intermediate review: btusb resume-failure patches (CO-43) and the MGMT timeout status (CO-44) |
| [2026-11-13T1530Z-bt17-patches-reviewer-2-verbatim.md](2026-11-13T1530Z-bt17-patches-reviewer-2-verbatim.md) | BT-17 patches — the second outside reviewer's assessment |
| [2026-11-13T1600Z-bt17-patches-review-reviewer-1-verbatim.md](2026-11-13T1600Z-bt17-patches-review-reviewer-1-verbatim.md) | BT-17 patches — outside reviewer 1's review of the intermediate document |
| [2026-11-13T1600Z-bt17-patches-review-reviewer-2-verbatim.md](2026-11-13T1600Z-bt17-patches-review-reviewer-2-verbatim.md) | BT-17 patches — outside reviewer 2's review of the intermediate document |
| [2026-11-13T1600Z-bt17-patches-review-reviewer-3-verbatim.md](2026-11-13T1600Z-bt17-patches-review-reviewer-3-verbatim.md) | BT-17 patches — outside reviewer 3's review of the intermediate document |
| [2026-11-13T1600Z-bt17-patches-review-reviewer-6-verbatim.md](2026-11-13T1600Z-bt17-patches-review-reviewer-6-verbatim.md) | BT-17 patches — outside reviewer 6's review of the intermediate document |
| [2026-11-13T1600Z-bt17-patches-reviews-checks-and-plan.md](2026-11-13T1600Z-bt17-patches-reviews-checks-and-plan.md) | BT-17 patches — outside reviews of the intermediate document (four, then a fifth): our checks, and the plan |
| [2026-11-13T1700Z-bt17-patches-review-reviewer-7-verbatim.md](2026-11-13T1700Z-bt17-patches-review-reviewer-7-verbatim.md) | BT-17 patches — outside reviewer 7's review of the intermediate document |
| [2026-11-13T1740Z-bt17-open-work-answer-reviewer-1-verbatim.md](2026-11-13T1740Z-bt17-open-work-answer-reviewer-1-verbatim.md) | BT-17 open work — outside reviewer 1's answer to the task document |
| [2026-11-13T1740Z-bt17-open-work-answer-reviewer-2-verbatim.md](2026-11-13T1740Z-bt17-open-work-answer-reviewer-2-verbatim.md) | BT-17 open work — outside reviewer 2's answer to the task document |
| [2026-11-13T1740Z-bt17-open-work-answer-reviewer-3-verbatim.md](2026-11-13T1740Z-bt17-open-work-answer-reviewer-3-verbatim.md) | BT-17 open work — outside reviewer 3's answer to the task document |
| [2026-11-13T1740Z-bt17-open-work-answer-reviewer-6-verbatim.md](2026-11-13T1740Z-bt17-open-work-answer-reviewer-6-verbatim.md) | BT-17 open work — outside reviewer 6's answer to the task document |
| [2026-11-13T1740Z-bt17-open-work-answer-reviewer-7-verbatim.md](2026-11-13T1740Z-bt17-open-work-answer-reviewer-7-verbatim.md) | BT-17 open work — outside reviewer 7's answer to the task document |
| [2026-11-13T1740Z-bt17-open-work-for-outside-reviewers.md](2026-11-13T1740Z-bt17-open-work-for-outside-reviewers.md) | BT-17 patches — open work for outside reviewers, in parallel with ours (2026-11-13) |
| [2026-11-13T1750Z-bt17-open-work-answers-checks.md](2026-11-13T1750Z-bt17-open-work-answers-checks.md) | BT-17 open work — answers to the task document, and our checks |
| [2026-11-14T0300Z-kernel-patches-ready-to-send-for-outside-review.md](2026-11-14T0300Z-kernel-patches-ready-to-send-for-outside-review.md) | Linux kernel Bluetooth patches ready to send: a self-contained review document |
| [2026-11-14T0300Z-kernel-patches-review-reviewer-1-verbatim.md](2026-11-14T0300Z-kernel-patches-review-reviewer-1-verbatim.md) | Kernel patches ready to send — outside reviewer 1's answer |
| [2026-11-14T0300Z-kernel-patches-review-reviewer-2-verbatim.md](2026-11-14T0300Z-kernel-patches-review-reviewer-2-verbatim.md) | Kernel patches ready to send — outside reviewer 2's answer |
| [2026-11-14T0300Z-kernel-patches-review-reviewer-3-verbatim.md](2026-11-14T0300Z-kernel-patches-review-reviewer-3-verbatim.md) | Kernel patches ready to send — outside reviewer 3's answer |
| [2026-11-14T0300Z-kernel-patches-review-reviewer-6-verbatim.md](2026-11-14T0300Z-kernel-patches-review-reviewer-6-verbatim.md) | Kernel patches ready to send — outside reviewer 6's answer |
| [2026-11-14T0300Z-kernel-patches-review-reviewer-7-verbatim.md](2026-11-14T0300Z-kernel-patches-review-reviewer-7-verbatim.md) | Kernel patches ready to send — outside reviewer 7's answer |
| [2026-11-14T1300Z-bt17-open-work-reviewer-3-checks.md](2026-11-14T1300Z-bt17-open-work-reviewer-3-checks.md) | BT-17 open work — reviewer 3's answer, and our checks (2026-11-14) |
| [2026-11-14T1400Z-kernel-patches-review-answers-checks.md](2026-11-14T1400Z-kernel-patches-review-answers-checks.md) | Kernel patches ready to send — five outside answers, and our checks (2026-11-14) |
| [2026-11-15T0115Z-submitted-contributions-status.md](2026-11-15T0115Z-submitted-contributions-status.md) | Submitted, not yet accepted: live status and options (2026-11-15) |
| [2026-11-15T0115Z-submitted-status-review-reviewer-1-verbatim.md](2026-11-15T0115Z-submitted-status-review-reviewer-1-verbatim.md) | Submitted contributions status — outside reviewer 1's answer |
| [2026-11-15T0115Z-submitted-status-review-reviewer-2-verbatim.md](2026-11-15T0115Z-submitted-status-review-reviewer-2-verbatim.md) | Submitted contributions status — outside reviewer 2's answer |
| [2026-11-15T0115Z-submitted-status-review-reviewer-3-verbatim.md](2026-11-15T0115Z-submitted-status-review-reviewer-3-verbatim.md) | Submitted contributions status — outside reviewer 3's answer |
| [2026-11-15T0115Z-submitted-status-review-reviewer-6-verbatim.md](2026-11-15T0115Z-submitted-status-review-reviewer-6-verbatim.md) | Submitted contributions status — outside reviewer 6's answer |
| [2026-11-15T0115Z-submitted-status-review-reviewer-7-verbatim.md](2026-11-15T0115Z-submitted-status-review-reviewer-7-verbatim.md) | Submitted contributions status — outside reviewer 7's answer |
| [2026-11-15T0300Z-submitted-status-review-checks.md](2026-11-15T0300Z-submitted-status-review-checks.md) | Checks of the five answers to the 2026-11-15 submitted-contributions status report |
| [2026-11-15T1751Z-project-review-fixes-reaction-checks.md](2026-11-15T1751Z-project-review-fixes-reaction-checks.md) | Checks of the reviewer's reaction to the fixes after the 2026-11-15 whole-project review |
| [2026-11-15T1751Z-project-review-fixes-reaction-findings.md](2026-11-15T1751Z-project-review-fixes-reaction-findings.md) | The whole-project review of 2026-11-15: the reviewer's reaction to the fixes (findings) |
| [2026-11-16T0000Z-project-review-recheck-reaction-findings.md](2026-11-16T0000Z-project-review-recheck-reaction-findings.md) | The whole-project review of 2026-11-15: the findings of the reviewer's recheck |
| [2026-11-16T1355Z-project-review-third-recheck-findings.md](2026-11-16T1355Z-project-review-third-recheck-findings.md) | The whole-project review of 2026-11-15: findings of the third recheck (privacy) |
| [2026-11-16T1300Z-co46-noble-sru-review-reviewer-7-verbatim.md](2026-11-16T1300Z-co46-noble-sru-review-reviewer-7-verbatim.md) | CO-46 noble stable-update request: reviewer 7's answer |
| [EXTERNAL-SOURCES-TASK.md](EXTERNAL-SOURCES-TASK.md) | External-sources review task — the open defects of the QCA9377 (`13d3:3503`) project |
| [coverage-of-review-full-project-code-review-20260813-111346.md](coverage-of-review-full-project-code-review-20260813-111346.md) | Actionable-item coverage — review 20260813-111346 |
| [elaboration-of-review-results-20260813-165243.md](elaboration-of-review-results-20260813-165243.md) | Elaboration of review results — 20260813-165243 |
| [fixes-full-project-code-review-20260813-123326.md](fixes-full-project-code-review-20260813-123326.md) | Fixes for the full project code review — 2026-08-13 12:33 |
| [project-completion-plan-20261019-045758.md](project-completion-plan-20261019-045758.md) | Project completion plan — 2026-10-19 04:57 UTC |
| [report-test-suite-work-for-main-branch-maintainer-20261019-110000-corrected.md](report-test-suite-work-for-main-branch-maintainer-20261019-110000-corrected.md) | Report: the test-suite work, for the main branch maintainer — checked and corrected |
| [report-test-suite-work-for-main-branch-maintainer-20261019-110000.md](report-test-suite-work-for-main-branch-maintainer-20261019-110000.md) | Report: the test-suite work, for the main branch maintainer |
| [report-uncovered-code-for-outside-reviewers-20261108-052325.md](report-uncovered-code-for-outside-reviewers-20261108-052325.md) | Report: the code the test suite never runs, for outside reviewers' coverage ideas |
| [review-comprehensive-code-review-20261019-014718.md](review-comprehensive-code-review-20261019-014718.md) | Comprehensive code review — 2026-10-19 01:47 UTC |
| [review-entry-level-ingestion-second-maintainer-20261019-223627.md](review-entry-level-ingestion-second-maintainer-20261019-223627.md) | Entry-level review for ingestion: a second project maintainer — 2026-10-19 22:36 UTC |
| [review-full-project-code-review-20260813-111346.md](review-full-project-code-review-20260813-111346.md) | Full project code review — 2026-08-13 11:13 |
| [review-reaction-plan-20261019-045758.md](review-reaction-plan-20261019-045758.md) | Review reaction plan — 2026-10-19 04:57 UTC |
| [test-suite-synchronization-plan-20261019-045758.md](test-suite-synchronization-plan-20261019-045758.md) | Test-suite synchronization plan — 2026-10-19 04:57 UTC |
| [verification-of-review-full-project-code-review-20260813-111346.md](verification-of-review-full-project-code-review-20260813-111346.md) | Verification of review 20260813-111346 — what was implemented, what stands, what was skipped |
| [2026-11-16T0000Z-project-review-recheck-checks.md](2026-11-16T0000Z-project-review-recheck-checks.md) | Checks of the reviewer's recheck of the 2026-11-15 whole-project review (added 2026-11-16) |
| [20261115-005742-project-consistency-review-findings.md](20261115-005742-project-consistency-review-findings.md) | Findings-only copy of the whole-project consistency review of 2026-11-15 (the review, at `da23558`): ids, severities, file:line references, summary |
| [20261115-005742-project-consistency-review-detailed-findings.md](20261115-005742-project-consistency-review-detailed-findings.md) | Findings-only copy of that review's companion file (the parts' findings, per part) |
| [20261115-204454-first-recheck-findings.md](20261115-204454-first-recheck-findings.md) | Findings-only copy of the first recheck (`main` at `a8d0eb45`): verdicts per finding and what was left |
| [20261115-204454-first-recheck-detailed-findings.md](20261115-204454-first-recheck-detailed-findings.md) | Findings-only copy of the first recheck's companion file |
| [20261116-132247-second-recheck-findings.md](20261116-132247-second-recheck-findings.md) | Findings-only copy of the second recheck (`main` at `bbec102f`): what was confirmed, what is left |
| [20261116-132247-second-recheck-detailed-findings.md](20261116-132247-second-recheck-detailed-findings.md) | Findings-only copy of the second recheck's companion file |
| [20261116-135757-third-recheck-findings.md](20261116-135757-third-recheck-findings.md) | Findings-only copy of the third recheck (the save-time wording check and the second round's remains) |
| [20261116-142253-fourth-recheck-findings.md](20261116-142253-fourth-recheck-findings.md) | Findings-only copy of the fourth recheck (`main` at `ea994867`): what the round answered, the short list left |
| [20261122-025747-fifth-recheck-findings.md](20261122-025747-fifth-recheck-findings.md) | Findings-only copy of the fifth recheck (`main` at `e420203b`): the older wording carried out, the same short list |
| [2026-11-22T0400Z-project-review-fourth-and-fifth-recheck-checks.md](2026-11-22T0400Z-project-review-fourth-and-fifth-recheck-checks.md) | Each item of the fourth and fifth rechecks checked on the tree and on the machine, and what was done; both ancestry checks confirmed |

## Adding a report

```bash
date -u +%Y-%m-%dT%H%MZ          # the timestamp for the filename
```

Give every recommendation an ID (`<PREFIX>-nn`) and a command that decides whether it has
been done. A recommendation nobody can mechanically check is a recommendation that gets
argued about instead of finished — the same reason `tests/run-tests` exists rather than a
document describing the invariants.

Then add a row to **Reports** and a block to the **Action register**.
