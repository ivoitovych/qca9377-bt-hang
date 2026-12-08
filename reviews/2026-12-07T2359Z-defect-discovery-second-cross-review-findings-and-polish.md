# Defect-discovery suite: the second cross-review before the sign-off round, the checks, and the polish taken (2026-12-07)

**Status of this page:** findings of one review exchange, written once and not edited
afterwards. The living pages are in `bt-defect-discovery/`. **Nothing of the suite is
built or run.**

## What arrived

Texts of reviewers 1, 2, 3, 6, 7 and 8, passed on by the operator. Reviewer 9 was not in
this exchange. They were written while version 3.4 was being prepared and before it had
gone to anyone, so they answer the earlier exchange and not 3.4.

Four of the six attached a baseline of their own, each under the name "3.4":

| reviewer | their text | first wave it proposes |
|---|---|---|
| 1 | about 2,400 words: requirements, fourteen facts, six properties, four tasks, a ballot | isolation; the discovery tests re-read; K1; the audio check re-read |
| 2 | about 14,300 words, sixteen sections | isolation, three history tasks, K1, the transport seed, the audio check, the set model, a static rule |
| 7 | "review candidate 1", ten sections | isolation, K1, history, the transport seed, the audio check |
| 8 | about 16,300 words, seventeen sections, with a separate request to reviewers | isolation, three reading tasks, K1, the audio check, a static rule, the transport seed, preparation of the set model |

The full texts are kept privately.

## What the exchange settles

Reviewers 1, 2, 3 and 6 each summarise the position of all seven, and the summaries
agree. They are reports of agreement, not votes on a text. `bt-defect-discovery/DECISIONS.md`
now carries them as a table ("What reviewers agree on"), and beside it a table of the
differences that are known and are not blocks, each with what keeps it under control.

In short: nobody blocks the operator's aims (local change, separately tested parts, work
divisible into narrow tasks, isolation, iterations from something working). Three
dependencies is a threshold. A role in the design, a part cut out, and a task given to an
implementer are three different things. The answer to the sign-off text is one of three:
go; go with a dissent recorded; block with a concrete failure and the smallest correction.

Reviewer 6 states a vote in advance: go on the aims and on a first wave defined by cards,
with the reservation reviewer 7 already has on record (the interface between observing
and judging stays provisional until a second user has exercised it). Recorded.

## Checks against the sources

Revisions as in `bt-defect-discovery/FACTS.md`. No statement of fact in this exchange was
found false.

| statement | from | result |
|---|---|---|
| a cancel answered "command disallowed" with no inquiry running is treated as success | 1, 2 | holds at the pinned kernel (`hci_cc_inquiry_cancel()`); it is F-025. That it dates from a 2020 commit (`adf1d6926444`) could not be checked: the trees stored here do not hold that history. Lead L-16 |
| two timeout sources of two seconds; the handler may call the driver's reset | 1 | F-020, F-028 |
| "the USB driver sets a reset callback; the virtual driver does not" | 1 | the first half is in the project's own record for the path its device takes; the second half is not checked (that driver is not in the trees stored here). Lead L-16 |
| a separate four-second timer for a controller that grants no credits | 2 | holds (`HCI_NCMD_TIMEOUT`, 4000 ms); it is F-021 |
| BlueZ `49a70562f0bf4c1d19e26337a7c44c17c9283e8e` is the discovery-race test; kernel `60b10121db602a43ada3dbc39792bbf93d25991b` is the failed-stop fix | 7 | both ids resolve and are what they are said to be (2026-10-10; 2026-11-02, another author) |
| kernel `96d006ae6445` is the discovery-race fix | 2, 7 | named in the test's commit message (F-068); still not in the trees stored here |
| BlueZ `9015ae322`, `86dfa8e3b` corrected the tester's accounting; `a7e9a42a7` has the timings | 2 | all three resolve (2026-09-20, 2026-09-20, 2026-10-20); F-007, F-065 |
| the restart test came in as an expected failure (`094cdbfb7`) and has no such marker now | 2 | holds; F-081 |
| the tester uses immediate sends for forced power-off and for an overlapping add and remove of a device | 8 | holds: four call sites, two of them that pair; F-008 |
| the discovery-race test rests on a 10.24 s scan timeout | 8 | the tester's own comment says so (`tools/mgmt-tester.c`, at the pinned revision) |
| switch after 500 ms, back after 4,000 ms | 2 | F-082 |
| nine tester-facing controller types, ten in the emulator | 2, 8 | F-070 |
| in the user-mode path a guest's read-only root can be remounted by the guest | 1 | not checked by a run; consistent with F-069 (the read-only root is the guest's own setting) |
| the discovery tests are "not yet re-derived here" | 1 | they are: F-068, read 2026-12-07. The task reviewer 1 calls R0 is done |
| where the two ends of the transport emulation's link run | 1, 6 | **read now, from the project's own record: F-118 (new).** The emulated controller runs inside the guest and hands a socket pair to the guest's own virtual host controller. There is no server and no host end. Lead L-13 is closed |

**A hazard in the four baselines.** Reviewers 2 and 8 number their facts F-0nn, as the
register does, but not with the register's numbers: their F-068 to F-072 are other
statements than ours. A ballot or a BLOCK that cites a fact by id has to cite the
register's.

## Found on the way: a mistake of ours in 3.4

Version 3.4 cited F-117 and had no such row. The eight rows from the main project's
records (F-110 to F-117) stood only in version 3.3 of the review document; the register
page never had them, and 3.4 took its register from the page. They are restored in the
page and in 3.4.1. This is the kind of slip reviewer 6 warns of: each text written afresh
has supplied the next round's findings.

## The polish taken

All of it is in the living pages and in version 3.4.1 (`reviews/2026-12-07T2359Z-defect-discovery-architecture-v3.4.1-for-sign-off.md`), which replaces 3.4.
None of it adds a part, a rule or a property.

| change | from | where |
|---|---|---|
| K1 feeds its observer one labelled duplicate; it does not build a kernel that emits a reply twice. The duplicate tests the observer and claims nothing about the kernel | 1, 7 | `PLAN.md`, card K1-c and iteration K1 |
| card T1-a closed by reading (F-118) | 1, 6 | `PLAN.md`; `COMPONENTS.md`, the isolation table |
| every probe aims at a disposable stand-in, never at a real file, service or device | 2, 7 | `COMPONENTS.md` |
| a qualification belongs to one profile as launched, lapses when the profile changes, and does not carry from one kind of work to another | 2, 7 | `COMPONENTS.md` |
| the fact that Bluetooth sockets exist only in the initial network namespace makes its own probe a weak one | 1, 8 | `COMPONENTS.md` |
| nothing of the suite runs with the host's administrative privilege | 8 | `COMPONENTS.md` |
| a change found outside a package's "may touch" fails the package | 1 | `PLAN.md` |
| a seed that has only been read counts as working after its first qualified run | 2, 7, 8 | `PLAN.md` |
| work that only reads does not wait for X1 | 2, 7, 8 | `PLAN.md` |
| the clause mark for "our proposed reading" is `[prop]`, no longer `[read]`: the register uses `read` as a grade, and one of the four baselines used the mark in the grade's sense | 8 (who renamed it in their own text) | `contracts/`; 3.4.1 section 5.3 |
| the ballot: which text a vote is on; a conditional go is either a BLOCK or a dissent; a BLOCK names what it holds; after corrections only the changed decisions come back; a bare go is a complete answer; seven goes are agreement, not seven checks | 1, 2, 3, 7, 8 | `DECISIONS.md` |
| an addition names the operator's requirement that cannot be met without it (one sentence) | 3, 6 | `DECISIONS.md` |
| the list of every statement of fact new or changed since 3.3 | 6 | 3.4.1, head of section 14.2 |

## Not taken, and why

| proposal | from | why not |
|---|---|---|
| one of the four baselines as the text voted on | 1, 2, 7, 8 | the operator's plan is one text from the project; the four differ from each other in the first wave and in their numbering of facts; none carries the register's commands. Reviewer 1's shows that the first wave fits on four pages, which is worth keeping in mind for the iteration records |
| four classes of objection (block; go with guard; empirical; non-blocking) and a return form | 2 | three answers are agreed by five of six; a fourth and fifth class are what reviewer 6 calls machinery answering the question of how to stop adding machinery |
| further marks for clauses (`[policy]`, `[hyp]`) | 8 | one rename removes the confusion; a project policy that is not upstream's is a `[prop]` clause until someone accepts it |
| named isolation profiles fixed now (pure; one guest; several; transport; hardware) | 3, 8 | the page already says there may be several, each qualified by the same probes; which exist is X1's result |
| eight measurements, a ten-item readiness gate | 2 | two measures are kept: parts edited as against only retested after an interface change (D19), and changes outside a package (which fail it) |
| a wider or a narrower first wave than the plan's | 1, 2, 7, 8 | recorded as a known disagreement; each first iteration is on the ballot by itself and the operator starts each one |
| run the existing isolation instrument against three probes now | 6 | two of reviewer 6's three items were readings and are done (F-068, F-118). The third is a run on the operator's machine: it is the start of X1 and needs the operator's word |

## For the operator

- The text to send is 3.4.1. It asks each reviewer to name it in the vote, because four
  other texts called "3.4" exist.
- Reviewer 6's third item (three probes of the existing isolation instrument; whether
  unprivileged namespaces work on the machine at all) is the cheapest first step of X1.
  Authorising it does not depend on the ballot's outcome for any other stream.
