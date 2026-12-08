# Defect-discovery suite: architecture version 3.4.5 signed off by all seven reviewers (2026-12-08)

**Status of this page:** the record of the sign-off, written once and not edited
afterwards. The living pages are in `bt-defect-discovery/`. **Nothing of the suite is
built or run, and this page starts nothing.**

## The result

All seven outside reviewers (1, 2, 3, 6, 7, 8, 9) answer **go** on version 3.4.5
(`reviews/2026-12-08T0051Z-defect-discovery-architecture-v3.4.5-final-with-errata.md`). No block stands on any decision. No reviewer asks for a further text or a
further round on the design. Several say the same thing in their own words: the next
thing to review is the record of an iteration and its evidence.

The full texts of every round are kept privately.

## How it was reached

| step | text | what happened |
|---|---|---|
| ballot | 3.4.3 | all seven voted. Two go with dissents; five blocked single decisions, nineteen blocks in all touching thirteen decisions, each with a counterexample and a small correction. Every block was taken |
| recheck of the corrections | 3.4.4 | six rechecked. Five go with nothing held. Reviewer 3 held four corrections, each on a sentence elsewhere that had not caught up |
| recheck of the errata | 3.4.5 | all seven answered go. Reviewer 3 withdrew the four holds; reviewer 9, whose recheck of 3.4.4 had not arrived, withdrew both blocks on this text |

| reviewer | answer on 3.4.5 | dissents |
|---|---|---|
| 1 | go | the dissent on card K1-b withdrawn |
| 2 | go | D6 withdrawn. Kept: D12, D15, D23 with D13, D34 |
| 3 | go | none |
| 6 | go | none |
| 7 | go | none |
| 8 | go | one new, on the adapter of Q1. Kept: D13 with D23 |
| 9 | go | none |

## What the go covers, in the reviewers' own terms

Readiness to undertake the first wave of experiments under their stated gates. It is not
a statement that the isolation works, that the observer is complete, that any check is
right, or that the method is cheaper than hand-written tests: those are what the
iterations are for. Reviewers 2, 3, 7, 8 and 9 each say that their recheck was of the
text, at the grades the register gives its facts; reviewers 3, 6 and 8 re-derived the
newest source rows themselves and found them to hold.

A go starts nothing. Each iteration starts on the operator's word, and every stream that
runs code starts only when the profile it runs in has been qualified.

## Dissents that remain on record

None holds anything. Each has the observation that would settle it, in
`bt-defect-discovery/DECISIONS.md`.

| decision | reviewer | dissent | settled by |
|---|---|---|---|
| D12 | 2 | that the requested controller effect is in place is not always enough for success at the higher layer | iteration K6 |
| D15 | 2 | a history whose legality the specification leaves unsettled should be neither "valid" nor "hostile" by default | a scenario of that kind |
| D23 with D13 | 2, 8 | keeping raw evidence does not by itself make a later re-evaluation practical | iteration K2 |
| D34 | 2 | a withheld control is needed for claims of generality, not to confirm one newly found defect | a new violation reproduced without one |
| the adapter of Q1, with card K1-b | 8 | both may need an edit to upstream's one build file for the testers | the first cards; taken into the plan (one integration owner, or private builds until integration) |

Reviewer 1's standing remark on the rounds themselves is also kept: that each further full
text invited new commitments. The rounds did change planned experiments and rules of
evidence, and they have now ended by the text's own rule.

## Checks made in this last step

| statement | from | result |
|---|---|---|
| the client library's log of received replies reaches the tester's output only in the tester's debug mode | 3, 8 | holds (`tools/mgmt-tester.c` sets the library's debug callback when its debug mode is on). Noted in F-015 and on card K1-b: the record of the iteration says the mode was on |
| upstream declares the management tester's sources and the tester programs in one build file | 8 | holds (`Makefile.tools`). **New row F-073**; the plan now treats a build file several streams would edit as an overlap |
| the replay of opening records skips a socket whose record cannot be built, and loses one a monitor's queue refuses | 6 | consistent with F-013 and with the note already in F-014 |
| the tester has 16,801 lines | 8 withdrew the earlier 15,584; 3 and 6 confirm | F-072 stands |

The evidence script has two more commands (49, all exit 0); its kept output is renewed.

## Three sentences of 3.4.5 with older wording

Reviewers 2, 7, 8 and 9 noted them and said they do not warrant another text:

- the sentence before the contents: "the fact register (14.2) gives the command behind each fact";
- the row of iteration H1: "a command and its output for every row";
- the short form of F-009, which does not say that the monitor copy can be missing.

Decision D9 and row F-013 govern all three. The living pages are corrected. Version 3.4.5
is the text that was signed and is not reissued.

## What the review rounds were worth, for the record

Between the vision of 5 December and this page the design was read by seven reviewers in a long series
of exchanges. The corrections that would have spoiled a first experiment, had work
started earlier, were: where a management reply can be observed at all; that the client
library does overlap requests; that the first command to be tested answers failure in a
form its documentation does not give; that a historical defect belonged to another
procedure than the one its contract described; that a timeout has two sources which one
log line does not tell apart; that the first isolation profile exposes the host's root to
its guest; that the qualification itself would have run a workload in an unqualified
profile; and that the channel the first kernel iteration observes does not carry every
reply. Each of these was found by a reviewer reading a source or a card, not by agreement
between reviewers.

## What is needed before each first card can start

Not started, and listed only so that the operator's word can be given card by card.

| card | needs first |
|---|---|
| H2, S1 (reading only) | nothing but the word |
| X1-a (the probes) | a disposable environment that shares nothing with the host, on the machine where the suite will run |
| X1-b, X1-c, X1-d | X1-a; a choice of outer confinement to try first (decision D28 is open, and the probes decide) |
| K1-a | a profile that has passed X1-c |
| K1-b | K1-a's base recorded; **one example record pinned by the operator** (a draft can be prepared for that) |
| K1-c | K1-b |
| T1 | a profile that has passed X1-d |
| A1-a (the two files) | nothing but the word; the two fixture records need a qualified audio profile |
| Q1 | a profile that has passed X1-c; its adapter's form is part of the iteration |
