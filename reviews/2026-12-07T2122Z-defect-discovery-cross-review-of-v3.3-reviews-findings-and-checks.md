# Defect discovery: the cross-review of the version 3.3 reviews — findings and checks

2026-12-07. Six of the seven outside reviewers (1, 2, 3, 6, 7, 8; reviewer 9 was not asked)
read each other's reviews of version 3.3. This page records what the cross-review adds to
the findings page written before it arrived
(`2026-12-07T0755Z-defect-discovery-architecture-v3.3-reviews-findings-and-checks.md`),
what was checked, and what changes. Findings only; the full texts are kept privately.

## 1. The short answer

- **Nothing in the cross-review reverses a correction already made.** All six repeat: a
  short list of corrections, then run; no further design round. Several re-derived, from
  the pinned trees, the points that only one reviewer had found the first time (above all
  that the discovery race is not a Stop Discovery history), and agree.
- **It adds five facts** (section 2), two of which close leads; **settles three points on
  which the reviewers had differed** (section 3); and **corrects one statement of mine**
  on the earlier findings page (section 4).
- **One reviewer asks for a narrowly corrected version 3.4 as a baseline; the others say
  no rewrite.** The corrections are in the living pages. That remains the operator's call.

## 2. New facts, checked

| # | Statement (reviewers) | Check | Result |
|---|---|---|---|
| 1 | The kernel sends the monitor copy of a reply even when queueing it to the requester fails; the cookie names a socket, not a request (2, 7) | read `mgmt_util.c`, `mgmt_cmd_complete()` | **Confirmed.** So there are four different events, and no observer shows all: the kernel built the reply; the monitor copy was emitted; the requesting socket received it; the library's callback was called. F-012 |
| 2 | The client library can produce a Timeout status by itself, with no reply from the kernel (6, 2) | read `src/shared/mgmt.c`, the request timeout handler | **Confirmed.** A Timeout seen in a callback is not evidence of what the kernel sent. F-011 |
| 3 | The fix of 2026-11-02 required the opposite outcome when first posted (1, 2, 7) | read the two postings in a public archive of the kernel list | **Confirmed.** First posting, 2026-10-27: "Move the discovery to DISCOVERY_STOPPED also when stopping it failed". From the third version: "Go back to DISCOVERY_FINDING instead of DISCOVERY_STOPPED". A contract fixed on the first posting would have called the merged fix a defect. Lead L-01 closed; F-032 |
| 4 | Its author reproduced it with a new tester case and offered to send it; tested on the emulator only (1, 7) | same postings | **Confirmed** as reviewer 7 words it: offered, not sent with the patch. Not in BlueZ at the pinned revision. Lead L-02 closed; F-033 |
| 5 | The sound server's broadcast test is marked flaky in its own comments (6) | read the test file | **Confirmed:** "the bcast test is sometimes flaky", with its reason. F-085 |
| 6 | The kernel fix named in the discovery-race test's message exists (2, 7) | the public hosting site is not reachable from here for that repository; the commit is not in the clones read | not checked here; two reviewers report having read it. It stays as the main project's record states it |
| 7 | The report against the daemon about a stuck "discovering" flag: open since 2024 with a fix referenced in October 2026 (1); closed in July 2025 and cited again in October 2026 (7) | not reachable from here | **the two reviewers disagree**; recorded as they report it, lead L-03 |
| 8 | Whether one end of the project's usbip emulation sits on the host (1); reviewers 2, 7 and 8 caution that this is not established | the project's record of that emulation was not re-read for this | lead L-13 stands, worded as a question |

## 3. Points on which the reviewers differed, and how each is settled here

| Point | Positions | Settled as |
|---|---|---|
| **Isolation first, or the first observation run first** | 8 and 2: an isolation experiment before any Bluetooth run. 6, 7, 3, 1: the corrected first run, with the probes in it; 6 adds that upstream's virtual-machine runner with coverage off already protects against writes at the guest boundary | both, without a general sandbox: X1 qualifies **the launch profile the next run will use**, beginning with that runner, coverage off. It protects against writes; the guest can still read the host's files, so the host-only marker decides whether an outer confinement is needed first. The user-mode runner waits until it is confined from outside |
| **Where a check is computed** | 6: inside the native tester, the trace secondary. 2, 3, 7: keep the check local and keep the raw evidence; an offline check only when re-judging saved traces has a use | as 2, 3 and 7 combine it: the first checks are native assertions beside the existing case; the raw evidence is kept; no check is written twice to satisfy a diagram |
| **Is "command lost against answer lost" a question that can fail?** | 6: by the hooks' code the answer is known. 2, 1: only for the hooks; what the *host* then reports is open, and the hooks' meaning must be read per command | the iteration (K3a) asks the host's question, on one command whose hook sites have been read |
| **How wide the first run is** | several list many capabilities; 2 notes that a doubled controller answer is not a doubled management reply | one case, one question; the doubled reply must be produced at the management boundary, and how is part of the iteration |
| **Which stream matters most** | all but one discuss K; 2: T is the only stream whose seed has already found defects | the plan now says that no stream has priority, and why T must not wait behind K |
| **The dependency number** | 1: build no checker or manifests yet. 2, 8: keep the discipline, a small checker when there is a real graph | as already corrected: nothing of the machinery before there are parts to check |
| **The outside sample of defects** | 2: start now. 3: a selection rule and the first five to ten cases. Others: later | asked of the operator; the main maintainer has offered to draw it by a published rule |

## 4. A statement of mine corrected

The earlier findings page (row 12) says BlueZ's diagnostic meanings for statuses are "in the
pairing section". The file has **two** tables: one in its pairing section, and a general one
that reads Authentication Failed as "Pairing or authentication procedure failed", Timeout
as "Operation timed out" and Failed as "Generic failure; check HCI events for root cause".
The general table is the one that bears on the timeout-status defect. Corrected in F-010.
It is still diagnostic text, and the status table of this sub-project stays "proposed".

## 5. What changes

| Where | Change |
|---|---|
| `bt-defect-discovery/FACTS.md` | F-010 corrected; F-011, F-012, F-032, F-033, F-085 added, each with its command (40 commands in the evidence script, all exit 0); leads L-01 and L-02 closed; L-03 records the disagreement; L-15 says the background counts have no rows yet |
| `bt-defect-discovery/PLAN.md` | X1 narrowed to the launch profile in use; K1's doubled reply placed at the management boundary; what may be claimed about the timeout's path; no stream has priority; seven self-tests added to the list; a finding keeps requirement, mechanism and detection apart |
| `bt-defect-discovery/COMPONENTS.md` | a probe for the wrong fixture; the first profile and its limit |
| `contracts/mgmt.stop-discovery.md` | the monitor copy shows emission, not receipt; a callback's Timeout may be the library's; O3 cites the fix's change of required outcome as the reason the clause is dated and open |

## 6. Not taken

| Proposal | Why |
|---|---|
| a version 3.4 (reviewer 2) | the others say no rewrite, and so does the main maintainer; the living pages carry the corrections. The operator may still ask for one |
| split every check into its own part now (reviewer 8, as reviewer 1 reads it) | nothing is cut out before a second user exists |
| different authors for the two halves of a cost comparison (reviewer 1) | where it can be had; otherwise the order is reversed on the next procedure, as already planned |
