# Decisions: what is settled, what is provisional, what is open

The design of the defect-discovery suite as a numbered list of decisions, so that a
reviewer can answer each one separately and so that disagreement is recorded where it
lies and not spread over a long document. This page is the ballot for a sign-off.
The text behind each decision is in `PLAN.md`, `COMPONENTS.md`, `FACTS.md`, `contracts/`
and part 4 of the design; the self-contained statement for outside readers, with this ballot as its last section, is
version 3.4.2 in `reviews/` (`2026-12-08T0001Z-defect-discovery-architecture-v3.4.2-for-sign-off.md`); it replaces 3.4 and 3.4.1 of 2026-12-07, neither of which had gone out.

**Nothing here is built or run.**

## How a reviewer answers

For each decision, one of three answers, and nothing else:

| answer | meaning | what must come with it |
|---|---|---|
| **GO** | start on this basis | nothing |
| **GO, dissent recorded** | start, although I would decide otherwise | one or two sentences: what, and what observation would prove me right |
| **BLOCK** | starting on this basis would make us run a wrong experiment, believe a wrong result, endanger the machine, or commit to something expensive to undo | a concrete counterexample: a source line, a contradiction between two named decisions, or a scenario; and which decision it changes |

**Which text.** A vote names the text it is on (version 3.4.2 of 2026-12-08). Several
reviewers attached baselines of their own under the name "3.4"; a vote on another text, an
earlier opinion, or silence is not a vote on this one.

**No additions.** A proposal to add a part, a rule or a property is accepted only as a
BLOCK with its counterexample, and names the owner's requirement that cannot be met
without it. "It would also be good to have" is not an answer. A reviewer may propose
**removing** something at any time.

**A conditional go is one of two things.** "Go, once the text is changed" is a BLOCK until
it is changed. "Go, and watch for this" is a dissent recorded.

**What "go" covers.** A decision marked *provisional* is a go to **try** it in the named
iteration, not a go to rely on it. A decision marked *open* is not on the ballot; it is
listed so that nobody takes it for decided. A go says that the reviewer knows of nothing
that should stop the work. It starts nothing: the operator starts each iteration.

**When the work starts.** Per stream, not all at once: a stream's first iterations start
when no BLOCK stands on the decisions they need (last column). A BLOCK names the
iterations it holds; the others start. Dissent does not hold anything up; it is kept in
the table at the end and looked at again when its named observation exists.

**After corrections.** Only the decisions that a BLOCK changed come back, with one
question: is the objection met, and did the correction break anything beside it? A
reviewer's other answers stand.

**A bare GO is a complete answer.** Nobody is asked to find something. Seven goes are an
agreement to proceed, not seven independent checks: reviewers can share a source and a
mistake, which is why a fact is graded by what was done and not by who agreed (D9).

**When architecture rounds end.** After a sign-off round, a further round on the design as
a whole is held only if the round before it changed a planned experiment, a boundary
between parts, a rule of evidence or the isolation guarantee. Otherwise what goes to
reviewers is an iteration's record and data. Review of single decisions goes on for as long
as it finds something.

## A. What the suite is for

| # | Decision | Status | Needed by |
|---|---|---|---|
| D1 | Its own ground is behaviour that is wrong without any detector noticing (a wrong status, a missing event, a stuck state, silent audio). Finding crashes from malformed input is left to existing fuzzers | settled | all |
| D2 | No claim that every defect of a kind is found. "Exhaustive" is said only of a finite, listed set of situations | settled | all |
| D3 | Every iteration leaves something that is useful alone: a native test in upstream's form, a static rule, an emulator hook, a corrected clause, a reproducer, a written negative result | settled | all |

## B. Rules of evidence

| # | Decision | Status | Needed by |
|---|---|---|---|
| D4 | What the code does today is never the judge of what is correct. It may decide where to interrupt | settled | all |
| D5 | Every clause carries a mark of its authority (specification; documentation; structural invariant; our reading; what the code does). A result against a clause that is only our reading is "agrees" or "disagrees with the proposed clause", never "violated" | settled | K2 |
| D6 | A pass must be witnessed: the stimulus was realised, the target was exposed to it, the observer was alive. An armed injection that never fired proves nothing | settled | all that run |
| D7 | Stored per run: results per property, with evidence and the authority of the clause. A single verdict is computed from them for display and is never the primary record | settled | K1 |
| D8 | A violation seen on the base and on the changed tree is still a result; the difference between them only says what changed | settled | K2 |
| D9 | Facts the design leans on are in a register with grades and a re-runnable command each; a grade is raised by doing, never by agreement; the design is changed only through the registers | settled | all |
| D10 | A finding keeps apart the requirement violated, the mechanism once diagnosed, and how it was detected. The twelve properties are what the suite checks, not a list every defect must fit | settled | — |

## C. Contracts and scenarios

| # | Decision | Status | Needed by |
|---|---|---|---|
| D11 | Contracts in three layers: shared definitions and a status table; one row per command; a full contract only where a procedure has state of its own | provisional: K2 writes the first row, K6 asks whether a full contract judges anything more | K2, K6 |
| D12 | A clause of a full contract takes precedence over the general status table where the requested effect is in place | settled | K6 |
| D13 | A contract is identified by its exact revision; a corrected contract gives a new evaluation of the kept observation and does not rewrite the old result | settled | K2 |
| D14 | A perturbation says where it acts (command lost; answer lost; and the two delayed forms); its meaning is read per command before a case relies on it | settled | K3a |
| D15 | A run is classed by the history that really happened (valid; a known deviation; hostile), not by how it was produced | settled | K6 |
| D16 | No deadline is asserted that no source establishes. Until one is, a wait is an observation budget, and a stuck state is judged by the recovery probe and by truthful state | settled | K2, K6 |

## D. Construction

| # | Decision | Status | Needed by |
|---|---|---|---|
| D17 | The suite is small parts in the manner of a distribution's packages, each with a stated interface, its own tests, its own development cycle and few dependencies. The aim is that the cost of a change stays local and the whole does not grow toward "everything depends on everything". Bounded dependencies are a means to that, not a proof of it | settled as an aim; how well it holds is measured (D19) | all |
| D18 | Enforced: no cycles; no import across streams; use only through the stated interface; own tests that run without a user; exact revisions recorded | settled | from the first shared part |
| D19 | Thresholds, not laws: a fourth direct dependency needs a written reason; reported at every iteration is who uses each shared part and how many users one change touched | settled | — |
| D20 | A part is cut out when it has an interface testable alone and a second user or an inherent reason (the testbed, which every stream runs in). No machinery (manifests, checker) before there are parts to check | settled | — |
| D21 | Three tiers: private to a stream; shared by named streams; base, only what every stream needs | settled | — |
| D22 | The shared record format is an envelope only; payloads belong to their boundary; it is frozen after three different streams have each written a trace | provisional: K1, T1, A1 | K1 |
| D23 | Checks live with the stream that needs them; in stream K inside the native tester, with the raw evidence kept. A check becomes shared when a second stream needs the same one | provisional: K2, K4 | K2 |
| D24 | The first adapter is tried inside upstream's existing management tester; a sibling tester only if that proves structurally wrong, and then the reason is evidence | provisional: K1 | K1 |
| D45 | **Development locality** is a requirement: a part can be understood, changed and verified from its own source, interface and tests and the interfaces of what it declares, so that work can be given out in small, well-scoped tasks to several implementers at once, each doable with modest effort and little context, the quality secured by the card and its acceptance test. Measured by how many parts an ordinary change touches | settled | all |
| D46 | A part is built and tested seeing only what it declares, in the testbed; an undeclared dependency fails | settled; applies from the first part cut out | — |
| D47 | An interface is provisional (first user defines it; at most two build against it), then candidate (two different users have exercised it), then stable (reviewed, with compatibility tests); only a stable interface is built against by many at once | settled | K4 on |
| D48 | Three levels of checking: a part's own tests; its direct users' tests when its interface changes; runs across parts at intervals | settled | — |
| D25 | What reaches upstream is small and stands alone: a fix, a native test, where wanted an emulator feature. Nothing upstream depends on this suite existing | settled | all |

## E. Isolation

| # | Decision | Status | Needed by |
|---|---|---|---|
| D26 | The guarantee: outside an expressly authorised hardware experiment, a run makes no persistent change to the host's files, services or devices except in one declared result directory, and reaches no undeclared host resource, for reading either. Where this cannot be set up, nothing runs | settled | all that run |
| D27 | Isolation is a tested capability: a versioned testbed profile with probes that do leak and must each be caught, checked from outside; every run records its profile | settled | X1 |
| D28 | Which mechanism makes the boundary (a virtual machine around the whole run; a container; unprivileged namespaces) is decided by X1 on the machine at hand. Preference, not yet decision: the heavier, proven boundary unless the lighter one passes every probe | **open** | X1 |
| D29 | The kernel under test is always a guest's; the first profile is upstream's virtual-machine runner with coverage off | provisional: X1 | X1, K1 |

## F. Process

| # | Decision | Status | Needed by |
|---|---|---|---|
| D30 | Work runs as independent streams (what is known; management interface; USB transport; audio; sequences against a model; static search). Independent means: each builds, runs and checks against pinned versions without an unfinished part of another | settled | all |
| D31 | Iterations: one question each; prediction, acceptance and stop condition written first; each ends with something that works; five possible endings, one of them "could not be made trustworthy within its allowance: approach suspended" | settled | all |
| D32 | Each stream starts from something that already works (a seed), which is history and not yet part of the suite; nothing shared is built ahead of its second use | settled | all |
| D33 | An iteration is split into work packages small enough to be given out in parallel (`PLAN.md`): one goal, pinned inputs, the files it may touch, an acceptance test that exists beforehand, is seen to fail first and is run outside the implementer's reach, what is out of scope. Judgements about what is correct (clauses, authority, verdict rules) are not given out | settled | all |
| D34 | Controls: the project's own fixed defects calibrate; a claim beyond calibration needs a control chosen by someone else under a written protocol | settled | K4 on |
| D35 | Cost comparisons record shared investigation apart, reverse the order of writing on the next procedure, and treat one pair as an observation | settled | K4, K5 |
| D36 | No stream has priority; the transport stream, whose seed has already found defects, does not wait behind the management stream | settled | T1 |

## G. The first iterations

| # | Decision | Status | Needed by |
|---|---|---|---|
| D37 | X1: qualify the launch profile the next run will use, with the probes of `COMPONENTS.md` | settled | — |
| D38 | K1: on the existing silent-controller case for Set Device Class, a monitor-channel observer; one question (what does it establish: emitted, received, delivered, and for which socket); a base run of the unmodified tester first | settled | — |
| D39 | K2: three results reported apart on that case: a kernel timeout witnessed; the status against the proposed table; the reply's form against the documentation, expected to differ on both trees | settled | — |
| D40 | T1: the project's transport emulation made re-runnable with both ends of its link inside the testbed | settled | — |
| D41 | A1: one existing audio test run four ways (muted; wrong device; unrelated nonzero signal; stale content) to find what its check establishes | settled | — |
| D42 | Q1: a set model with generated sequences for advertising instances, against hand-written sequence tests of the same commands | settled | — |
| D43 | S1: one written pattern over the management source (an internal error number where a protocol status is expected), with a known positive and named negatives | settled | — |
| D44 | H2: the table of known defects by what each needs and how it was found; bounds from it are provisional until checked against defects found by others | settled | — |

## Open, on purpose (not on the ballot)

| # | Question | Decided by |
|---|---|---|
| O1 | Which isolation mechanism (D28) | X1 |
| O2 | Whether anything shared survives a second procedure of another form, and so whether there is a "row format" at all | K4, K5 |
| O3 | Whether a generated or tabulated case ever costs less than a hand-written one for the same obligations | K4, K5 |
| O4 | What the record envelope must hold | K1, T1, A1 |
| O5 | Which rows of the status table the maintainers accept | asked upstream; K2 supplies the observation |
| O6 | Whether the Set Device Class reply form is a defect of the code or of the documentation (`REGISTER.md`, DD-0001) | the maintainers |
| O7 | How faults are combined beyond single ones | after K4, from H2 |
| O8 | Whether an answer can be delayed without an emulator change | K3b |

## What reviewers agree on

As summarised by reviewers 1, 2, 3 and 6, each speaking of all seven, in the second cross-review (2026-12-07). These are reports of agreement, **not yet votes on this text**; reviewer 9 did not take part in that exchange.

| # | Agreed | Decisions |
|---|---|---|
| 1 | The owner's aims stand, and nobody blocks them: change that stays local; parts with their own tests and versions; work divisible into narrow tasks for several implementers; an isolated testbed; iterations that start from something working | D17, D45, D33, D26, D31, D32 |
| 2 | Three direct dependencies is a threshold that asks for a written reason, not a cap. The bound on edges is arithmetic; the cost of maintenance is measured, not claimed | D19 |
| 3 | Three things are kept apart: a role named in the design; a part cut out when it has earned it; a task given to one implementer. Twelve implementers do not require twelve parts | D20, D33 |
| 4 | Streams are independent in building and running against pinned versions. A fact found in one may correct another, and a conclusion that compares two may wait for both | D30 |
| 5 | Isolation is a property with tested profiles. The kernel under test is a guest's. The mechanism for host-side work is chosen by probes, the same for every candidate | D26 to D29 |
| 6 | Nothing shared is built before its second use. The first wave builds no generator, no shared monitor, no checker of parts and no frozen record format | D20, D32 |
| 7 | A task's pass is established by someone other than its implementer | D33 |
| 8 | The corrections of fact from the 3.3 round, as listed in the register (where a reply can be observed; overlapping requests; the reply form of Set Device Class; the discovery race; two timeout sources; the status table as a proposal; what the audio check accepts) | D9 |
| 9 | The answer to this text is one of three: go; go with a dissent recorded; block, with a concrete failure and the smallest correction. A preference for another way is not a block | — |

## Known disagreements, each with its control

Differences between reviewers that are known, are not blocks, and are not resolved by this page. Each has what was decided here and what would reopen it.

| # | Topic | Positions | Decided here | What keeps it under control |
|---|---|---|---|---|
| 1 | A further full text, or errata and a start | 1: errata and four tasks at once. 6: one more round, provided it adds nothing. 2, 3, 7, 8, 9: a self-contained text and a ballot | the owner asked for a self-contained text and a go from each reviewer | the stop rule (no further round on the whole design unless this one changes an experiment, a boundary, a rule of evidence or the isolation guarantee) and the rule against additions |
| 2 | The number of direct dependencies | from a firm cap to "only that undeclared use must fail" | D19: a fourth needs a written reason; no wrapper is built to keep a count | measured each iteration: parts edited, as against only retested, after an interface change |
| 3 | When an interface is fixed | 1, 6: an interface drawn early becomes the coupling. 2, 9: a minimum must exist before implementers diverge | D47: provisional, candidate, stable | a card that forces two implementers to invent one interface counts against the split (question 1 below) |
| 4 | A shared record format | 1: none yet. 2, 3, 8: a small envelope with payloads per boundary | D22: an envelope only, provisional, written by K1 for what K1 needs | frozen only after three different streams have each written a trace |
| 5 | Where a check runs | 6: inside the native tester. 2, 3, 8: so that it can also be re-evaluated later | D23: inside the tester, with the raw evidence kept | a second stream that needs the same check |
| 6 | The isolation mechanism | 6: a proven tool for host-side work, the virtual machine first. 2, 8: the user-mode path too, once confined from outside. 8: a container is made of the same namespaces and is not stronger for its name | D28 open; D29 | the probes of X1, the same for every candidate |
| 7 | How wide the first wave is | 1: four tasks. 7: five. 8: eight. 2: nine. Here: X1, then the first iteration of each of six streams | each first iteration is on the ballot by itself (part G). Two of reviewer 1's four are already done by reading (H3; F-080 to F-085) | a go is per stream; the owner starts each iteration; a BLOCK holds only what it names |
| 8 | When defects fixed by others are sampled | 1: not in the first wave. 2, 8: a small draw early | D34: before any claim beyond calibration, drawn by someone else | it gates no first iteration |
| 9 | The words of the third answer | 2, 8: "go with conditions". 3, 6, 7: "go, reservation recorded" | a condition that needs the text changed first is a BLOCK; any other is a dissent recorded | — |
| 10 | Whether upstream is shorter of findings or of review | open between reviewers | not decided | nothing in the first wave depends on it |

## Recorded dissent

One row per dissent: the decision, the reviewer, the dissent in a sentence, the observation
that would settle it, and the iteration that could supply it. Three were given before the
ballot, in the reviewers' discussion of the review rounds (2026-12-07):

| Decision | Reviewer | Dissent or reservation | Settled by |
|---|---|---|---|
| D22, D23 | 7 | go, with a reservation on the boundary shared by observation and judging: approve a narrow experimental interface now, and require evidence from a second user before several implementers build against it as stable | D47 states this; K1 and K2 supply the first user, T1 or A1 the second |
| D22, D23 | 6 | stated before the ballot (2026-12-07): go on the aims and on a first wave defined by cards, with the same reservation as reviewer 7; a vote on the text itself is to follow | as the row above |
| the round itself | 1 | a further version of the whole document invites new commitments for the next round to take apart; the agreed corrections should have been issued as errata and the first tasks started | the sign-off round: if it changes no experiment, boundary, rule of evidence or the isolation guarantee, this dissent was right, and no further round on the whole design is held |

## Two questions to every reviewer, beside the ballot

1. Name any two pieces of work that the plan calls independent and that would, in
   practice, force their implementers to agree an unsettled interface or to edit the same
   part.
2. Does the design let many narrowly scoped, separately testable tasks be given to
   separate implementers without frequent coordinated changes across unrelated parts? If
   not, what is the smallest correction?
