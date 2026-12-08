# Defect-discovery suite: the ballot on architecture version 3.4.3, the checks, and the corrections (2026-12-08)

**Status of this page:** findings of one ballot, written once and not edited afterwards.
The living pages are in `bt-defect-discovery/`. **Nothing of the suite is built or run.**

## What arrived

Ballots of all seven reviewers (1, 2, 3, 6, 7, 8, 9) on version 3.4.3
(`reviews/2026-12-08T0006Z-defect-discovery-architecture-v3.4.3-for-sign-off.md`), passed on
by the operator. The full texts are kept privately.

| reviewer | answer | decisions blocked | dissents recorded |
|---|---|---|---|
| 1 | go, dissent recorded | none | the first cards: K1-b with K1-c; K1 with Q1 in one tester |
| 2 | go on the foundation and the component model; four blocks | D33, D37, D38, D39 | D12, D15, D22, D23, D34, D41 |
| 3 | go on all else; six blocks | D26 with D27 and D37; D33; D21 with D22; the cards K1-b and K1-d; D23; D9 | none |
| 6 | go on every decision | none | D29, D38; D22 and D23 as before |
| 7 | go on all else; three blocks | D37, D39, D41 | the earlier reservation on D22 and D23 withdrawn as met by D47 |
| 8 | go on all else; four blocks | D6 with D38; D9; D22; D33 | D13 with D23 |
| 9 | go on all else; two blocks | D27 with D37; D38 | none |

No reviewer asked for a redesign, a new part, a new property or another round on the whole
text. Each block came with a counterexample and a small correction. Reviewers 2, 3, 7, 8
and 9 each say which decisions should come back and that their other votes stand.

Reviewer 3 names the kind of thing this round found: not wrong technical premises, as in
the round on 3.3, but seams left in the text when corrected decisions were consolidated.
Most of the list below is of that kind. Two items are not: the order of X1 (a safety
matter) and what a monitor record shows (a matter of source).

## Checks against the sources

Revisions as in `bt-defect-discovery/FACTS.md`. Every statement of fact made in a block or
a correction was checked; all hold.

| statement | from | result |
|---|---|---|
| the monitor copy of a reply is allocated separately, without waiting, and the reply is queued to its socket even when that allocation fails | 8, 9 | holds (`mgmt_util.c`, `create_monitor_ctrl_event()`, `mgmt_cmd_complete()`, `mgmt_cmd_status()`). **New row F-013.** Our F-012 had the opposite direction only (the copy is sent even if queueing the reply fails) |
| a monitor socket can lose a record when the copy for it cannot be made or its queue refuses it | 9 | holds (`hci_sock.c`, `__hci_send_to_channel()`); in F-013 |
| the immediate rejections of Set Device Class are Not Supported, Busy and Invalid Parameters; a powered-off adapter gets Command Complete with success | 6, 8, 9 | holds at the pinned kernel (`set_dev_class()`). The candidate DD-0001 named "not powered" among the rejections: wrong, corrected; noted in F-027 |
| the emulator has no query for the class of device it holds | 6 | holds (`hciemu.h`, `btdev.h`: address, features, commands, scan state, advertising address). **New row F-071** |
| upstream's management tester is one source file of 16,801 lines | 6 | holds. **New row F-072** |
| a socket's cookie cannot be asked for; it appears in the monitor's record of the socket's opening, which is replayed when a monitor opens | 6 | holds as far as read: no socket option offers it, and the opening records are replayed (`hci_sock.c`). **New row F-014.** That two sockets of one process are told apart by the order of opening is the reviewer's advice and is not checked |
| "fifteen corrected to thirteen by excluding three helpers" does not add up | 2 | right. The directory holds sixteen Python files, thirteen named `test_*.py` and three helpers; "fifteen" was a miscount. F-066 reworded |
| the register says one script re-derives every `ext` row, while F-032, F-033 and F-100 have other evidence; `rec` is not in the table of grades | 2, 3, 8 | right. The page's own description corrected; the script covers every `doc` and `read` row and every `ext` row that rests on a commit, which was checked row by row |
| the corrections made after the round on 3.3 (overlapping sends; the reply's addressee and monitor copy; Set Device Class's form; the two-step status translation; the discovery-race test; the audio check; the runner's shares) | 3, 6, 8 re-derived them | they report that all hold; nothing to change |

The evidence script has five more commands (45, all exit 0); its kept output is renewed.

## The blocks, and what was done

Every block is taken. None is rejected.

| # | decisions | blocked by | what was wrong | correction |
|---|---|---|---|---|
| C1 | D37, with D26, D27, D29 | 2, 3, 7, 9 (6: dissent) | the cards ran an existing tester in the candidate profile before the probes had qualified it; the probes were to be shown working "with no testbed", exhaustion of memory and disk included; the bare runner is known to expose the host's root to its guest | probes are shown to work in a disposable environment that shares nothing with the host; the profile is shown to start with a fixture program; probes run inside it and are judged from outside; only then a tester. Exhaustion probes only under limits. The first profile is the runner inside an outer confinement, which puts the open question of mechanism on K1's path. Each stream starts when its own profile is qualified |
| C2 | D33 | 2, 3, 8 | "fails before, passes after" was required of every package | that only for a change of executable behaviour. For reading, measuring, reproducing and qualifying: criteria fixed beforehand, the procedure followed, the evidence supporting the result, a negative result included. All checked by someone else. An implementer's edits are not a run |
| C3 | D38, D22, D21, D47 | 2, 3, 8 (1, 6: dissent) | K1-b, K1-c and K1-d listed as parallel while each needed another's unfinished output; two definitions of the envelope; the envelope called base | card K1-d removed; one example record pinned by the operator; K1-b, then K1-c; cards name files and new code goes into new files; stream Q's adapter in a file of its own. One definition of the envelope; private to stream K first, shared when a second stream writes a trace, base only if every stream needs it |
| C4 | D6, D38 | 8, 9 | "a copy of every reply" on the monitor channel | a captured record is evidence of an emission; "no further reply" is not claimed from the monitor alone; K1 reports how many replies were captured; uniqueness is not evaluated without independent support for completeness |
| C5 | D39 | 2, 7 | "a mutant must not pass" is met on both trees by an unrelated disagreement | a mutation counts as detected only by the check it names, when that check's own result changes as predicted; the expected results of K2's mutant tabulated |
| C6 | D41 | 7 (2: dissent) | a labelled file cannot show which device recorded it, or when | wrong-device and stale controls are fixture records of receiver and phase; what the sample check distinguishes and what the live fixture established reported apart |
| C7 | D9 | 3, 8 (6, 9) | DD-0001's "not powered"; the register's description of itself; `rec` undefined; background counts without rows | all four corrected; the counts are marked as background on which no decision rests (lead L-15) |
| C8 | D23 | 3 (2, 9) | one sentence kept "the monitors" outside any upstream tree | corrected: stream K's checks live inside the tester, in the private copy |

Where reviewers proposed different corrections for the same fault (K1's cards: pin an
interface and stay parallel; drop the envelope card; decide the envelope first and then
go in order; one implementer), the choice made is recorded as a known disagreement in
`DECISIONS.md` with what would reopen it.

## Corrected without a block

Stale sentences and slips that reviewers listed; none changes a decision. In the review
text (3.4.4): the closing stamp, which still named version 3.4 (all seven); what the sound
server's restart test checks (1, 2, 7); that a hook's meaning is per command (2); that the
properties and the requirement a finding names are not one list (2, 6, 9); where a timeout
came from (9); an answer "within the observation budget" as an invariant, in the contract's
F6 and by inheritance in F4, and "a bounded ending" in the common baseline (2, 3, 7, 9);
the discovery race placed under the Stop Discovery contract in one more sentence (2); the
refusal of any evaluation under another contract revision, which D13 allows when
deliberate (2); what iteration H3 leaves (8); two names left from the withdrawn map of
parts (6); where overlap is first witnessed (2, 3); bounds before H2, and what makes a
field base (2, 3); the reason given for D17, which spoke of cost where only the number of
relations is established (3); D29, which forgot the hardware regime (3); the seeded
mutations assigned to iterations that cannot produce them (6). In the living pages: the
same, where the sentence exists there; the contract page's F4 and F6; the candidate
DD-0001.

One consequence beyond wording: K3a reads the controller's class back, and the emulator
cannot be asked for it (F-071). K3a therefore adds a small accessor in the private copy.
That is a second possible emulator change beside the delayed answer; the text says so.

## Dissents recorded

In `bt-defect-discovery/DECISIONS.md`, each with the observation that would settle it:
reviewer 1 (the first cards; taken into the correction, the observation stays); reviewer 2
on D12, D15, D22, D23, D34 and D41; reviewer 6 on D29 and D38 (both taken into the
correction) and on D22 with D23 as before; reviewer 8 on D13 with D23 (whether kept
observations are enough for a later re-evaluation: K2 is to show). Reviewer 7's earlier
reservation is withdrawn by reviewer 7 as met by D47.

## What comes back, and to whom

By the ballot's own rule, only what a block changed. Version 3.4.4
(`reviews/2026-12-08T0030Z-defect-discovery-architecture-v3.4.4-for-recheck.md`) opens with the table of corrections.

| reviewer | rows to recheck |
|---|---|
| 2 | C1, C2, C3, C5 |
| 3 | C1, C2, C3, C7, C8 |
| 7 | C1, C5, C6 |
| 8 | C2, C3, C4, C7 |
| 9 | C1, C4 |
| 1, 6 | none of their own. They are asked only whether a correction breaks something they approved; both had the K1 cards as a dissent, which C3 takes in |

## Not done

Nothing is started. Reviewer 6's earlier suggestion (three probes of the existing
isolation instrument on the operator's machine) still needs the operator's word, and under
C1 its probes would aim at stand-ins in a disposable environment, not at the machine
itself.
