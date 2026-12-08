# Defect-discovery suite: the recheck of architecture version 3.4.4, the checks, and the errata that make version 3.4.5 (2026-12-08)

**Status of this page:** findings of one recheck and the list of errata, written once and
not edited afterwards. The living pages are in `bt-defect-discovery/`. **Nothing of the
suite is built or run.**

**For a reviewer:** the section "The errata, old and new wording" below holds every
passage that differs between version 3.4.4 (`reviews/2026-12-08T0030Z-defect-discovery-architecture-v3.4.4-for-recheck.md`) and version 3.4.5 (`reviews/2026-12-08T0051Z-defect-discovery-architecture-v3.4.5-final-with-errata.md`),
apart from the head, the foot and the tallies. Nothing else needs reading. Reviewer 3 held
four corrections; the passages for those are E1, E2, E3a to E3c and E4a to E4c.

## What arrived

Rechecks of version 3.4.4 by reviewers 1, 2, 3, 6, 7 and 8, passed on by the operator.
Reviewer 9's had not arrived. The full texts are kept privately.

| reviewer | answer on 3.4.4 | rows held | dissents |
|---|---|---|---|
| 1 | go, dissent recorded | none | card K1-b was allowed beside the unmodified base |
| 2 | go; all four blocks withdrawn | none | D6 (new). D12, D15, D23, D34 kept. D22, D41 withdrawn |
| 3 | go on C4, C5, C6, C8 | C1, C2, C3, C7 | none |
| 6 | go on all eight | none | D29, D38, and D22 with D23, all withdrawn |
| 7 | go; three blocks withdrawn | none | none |
| 8 | go; four blocks withdrawn | none | D13 with D23 kept, for K2 to settle |

Reviewer 3's four holds are of one kind, and reviewer 3 says so: the correction is right
where it was made, and a sentence elsewhere still says what it removed. For C3 there is
one thing more: decision D22 let the record envelope be frozen after three traces, while
D47 asks of any stable interface that it be reviewed and have compatibility tests. Reviewer
3 asks for these edits and for only the changed passages to come back, not for another text
to review. Reviewers 2, 6, 7 and 8 ask for the remaining seams to be mended as errata
without another ballot. No reviewer asks for another round on the whole text.

## Checks against the sources

| statement | from | result |
|---|---|---|
| upstream's management tester has 15,584 lines at the pinned revision, not 16,801 | 8 | not reproduced. At the full revision id `1adfe662efeff12997df9ddd0960dbd0de9c8ea7` the file has 16,801 lines and 568,325 bytes, counted again; reviewers 3 and 6 report 16,801 as well. F-072 stays, with a note of the recount |
| the tester registers its cases inside its own `main()`, so a separate program cannot simply drive the existing executable with generated sequences | 8 | holds (`main()` begins at line 14,518 and holds the registrations). Taken into the wording of Q1 and F-072 |
| the client library's debug output logs each reply it receives, with form and status, before matching it to a request | 6 | holds (`src/shared/mgmt.c`, `can_read_data()`: one log line for a Command Complete, another for a Command Status, each before the matching). **New row F-015** |
| an opening record of a socket, replayed to a monitor, can itself be missing | 8 | follows from F-013, since it is a monitor record like any other. Noted in F-014 |
| F-013, F-014, F-071 | re-derived by 3, 6, 8 | they report that all hold |

The evidence script has two more commands (47, all exit 0); its kept output is renewed.

## What was done

Every hold and every listed seam is taken; nothing is rejected. One item is more than
wording and is named as such: **a card X1-d** qualifies the transport rig's profile beside
the cards for the first profile (reviewer 6). Without it, as carded, the transport stream
would have waited behind the profile of the kernel streams, against decision D36. It adds
no part and no rule; it is a card of an iteration that already said each profile is
qualified when first needed.

Dissents in `bt-defect-discovery/DECISIONS.md` are brought up to date: five are marked
withdrawn by their reviewers (reviewer 2 on D22 and D41; reviewer 6 on D29, D38 and on D22
with D23); two are new (reviewer 2 on D6: two observation paths that can each lose a reply
do not establish completeness by agreeing; reviewer 1 on the card of K1-b), and both are
also taken into the wording. Kept: reviewer 2 on D12, D15, D23 and D34; reviewer 8 on D13
with D23.

## The errata, old and new wording

Line breaks are those of the review text; in the living pages the same words stand,
sometimes with a page named where the review text names a section.

### E1 — 10.2, "An implementer's own edits are not a run"

From: reviewer 3 (C1).

Was:

> hands the change over. Nothing an implementer
> starts runs outside a qualified profile.

Now:

> hands the change over. Outside the
> qualification payloads of X1 (its probes and a fixture program, against stand-ins),
> nothing an implementer starts runs outside a qualified profile.

### E2 — 14.1, the risk "a task is reported done by the one who did it"

From: reviewer 3 (C2); 2, 6, 7.

Was:

> Guard: the acceptance test exists
>   beforehand, is seen to fail first, and is run outside the implementer's reach (10.2).

Now:

> Guard: the acceptance criteria exist
>   beforehand and are checked outside the implementer's reach. For a change of executable
>   behaviour that is a test seen to fail first; for reading, measuring, reproducing or
>   qualifying it is that the procedure was followed and the evidence supports the result
>   (10.2).

### E3a — 10.1, rule 14

From: reviewer 3 (C3); 2, 6, 8.

Was:

> 14. **Streams share little, and say what.** The record envelope, the vocabulary of
>     properties, the fact register and the table of known defects.

Now:

> 14. **Streams share little, and say what.** The vocabulary of properties, the fact register
>     and the table of known defects. The record envelope is not among them to begin with:
>     it is private to stream K, and becomes shared when a second stream writes a trace.

### E3b — decision D22

From: reviewer 3 (C3).

Was:

> It is frozen after three different streams have each written a trace and the traces have been read side by side |

Now:

> After three different streams have each written a trace it may be made stable, and only through D47: reviewed, with compatibility tests of its own |

### E3c — 8.3, "The record envelope is not base to begin with"

From: reviewer 3 (C3).

Was:

> It is frozen after three different streams have each written a trace and those
> traces have been read side by side.

Now:

> It may be made stable (frozen) after three different streams have each written a trace,
> and only through the gate every interface passes: reviewed, with compatibility tests of
> its own (D47).

### E4a — the status paragraph at the head

From: reviewer 3 (C7).

Was:

> and a register of facts (section 14), each read from documentation and source
> with a command that re-derives it.

Now:

> and a register of facts (section 14), each with evidence that fits its grade: a
> command that re-derives it for what was read in a repository; a saved page or paper for
> what others published; a pointer into the main project's records for what was only read
> there.

### E4b — decision D9

From: reviewer 3 (C7).

Was:

> are in a register with grades and a re-runnable command each;

Now:

> are in a register with grades, each with evidence that fits its grade (a re-runnable command for what was read in a repository; a saved source for what others published; a pointer for what is only in the main project's records);

### E4c — 14.2, "Form, and how a row is re-derived"

From: reviewer 3 (C7).

Was:

> one fact per row, with its evidence (the command and the decisive output), where and when

Now:

> one fact per row, with its evidence (for a row read in a repository, the command and the
> decisive output; for the other grades, as said below), where and when

### E5 — 10.3, the closing summary of self-tests

From: reviewer 2, 6, 7.

Was:

> a run judged
> against another revision of its contract is refused;

Now:

> a run is
> never silently judged against another revision of its contract (a deliberate
> re-evaluation is allowed, and recorded as a new one);

### E6 — 6.1, the example scenario

From: reviewer 2.

Was:

> The example is the first one the plan runs (iterations K1 and K2 of section 10).

Now:

> The example is the first one the plan runs (iterations K1 and K2 of section 10; its step 6, reading the class back, comes with K3a, which adds the accessor).

### E7 — 8.4, the probes

From: reviewer 2.

Was:

> does leak costs nothing. The probes that exhaust memory, disk or processes are the
> exception: they run only under limits,

Now:

> does leak costs little. The probes that exhaust memory, disk or processes need more care:
> they run only under limits,

### E8 — 4.2

From: reviewer 6.

Was:

> (no further reply; the leak detector
> silent; a later command accepted)

Now:

> (no further reply captured, which is evidence of
> absence only with the completeness support of 7.1; the leak detector silent; a later
> command accepted)

### E9 — 10.4, seeded mutations: the mutant of K4

From: reviewer 6.

Was:

> K4: a dropped terminal reply.

Now:

> K4: a dropped terminal reply; the check it names is the count of replies seen by both observers (the monitor and the requesting socket), predicted to go from one to zero. That count is an observation that changes, whatever verdict a missing reply gets while no deadline is established.

### E10 — 10.2, the first cards: a card added so that D36 holds

From: reviewer 6.

Was:

> (no card for the transport rig's profile; as carded, stream T waited behind the profile of streams K and Q)

Now:

> | X1-d | the transport rig's launch profile (its guest, with the emulator inside it, F-118), qualified by the probes of X1-a in the same order as X1-b and X1-c. A card of its own, so that stream T does not wait behind the profile of streams K and Q (D36) | as X1-b and X1-c, for this profile | X1-b, X1-c; after X1-a |

### E11 — 10.2, card K1-b, last column

From: reviewer 1 (dissent); 2.

Was:

> no result claims a complete record | K1-a |

Now:

> no result claims a complete record | after K1-a has recorded the base on the unmodified tree. Its code may be written meanwhile, in its own file; it is not built into the tree that gives the base |

### E12 — 7.1, absence and completeness

From: reviewer 2 (dissent on D6).

Was:

> unless
>   something independent supports completeness over the interval (for example the
>   requesting socket's own receive agreeing with the monitor). Otherwise the uniqueness of
>   a reply is *not evaluated*.

Now:

> unless
>   there is evidence that the boundary at which the claim is made cannot lose the event
>   silently under the conditions tested. Agreement between the monitor and the requesting
>   socket's own receive corroborates the replies both saw; it does not show that there was
>   no other, since both paths can lose the same reply. Otherwise the uniqueness of a reply
>   is *not evaluated*.

### E13 — 10.3, iteration X1: an input on the open question of mechanism

From: reviewer 6.

Was:

> on K1's path. **The order inside X1:**

Now:

> on K1's path. (The disposable environment in which the probes are first shown to work is
> itself a candidate for that confinement.) **The order inside X1:**

### E14 — 10.2, card K1-b: a second input

From: reviewer 6.

Was:

> which is replayed to a monitor when it opens (F-014) |

Now:

> which is replayed to a monitor when it opens (F-014). A second input: the client library's debug output already logs each reply it receives, with its form and status, before matching it to a request (F-015), which gives a count of receipts at the requesting socket with no new code |

### E15 — 10.3, iteration Q1: the adapter

From: reviewer 8.

Was:

> (it does not edit the tester's source, where stream K works), to issue the commands through upstream's tester

Now:

> (it does not edit the tester's source, where stream K works). The tester registers its cases inside its own `main()` (F-072), so the adapter is more likely a sibling program built on upstream's shared tester and emulator code than a driver of the existing executable; which form works is part of Q1

### E16 — 14.2, the register

From: reviewer 6, 8.

Was:

> (no row F-015; F-014 and F-072 without their qualifications)

Now:

> F-015 added (the client library's log of received replies). F-014: an opening record can itself be missing. F-072: the count confirmed at the full revision id; the cases are registered inside `main()`. The evidence script has 47 commands


## Where this leaves the sign-off

| reviewer | state |
|---|---|
| 1 | go, with dissents recorded and taken into the text |
| 2 | go |
| 6 | go |
| 7 | go |
| 8 | go |
| 3 | go on all decisions except the four corrections held; the passages asked for are changed (E1 to E4) and wait for reviewer 3's look |
| 9 | go on all decisions except C1 and C4 of the ballot on 3.4.3; recheck not yet received |

Nothing is started. Each iteration starts on the operator's word.
