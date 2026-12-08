# Decisions: what is settled, what is provisional, what is open

The design of the defect-discovery suite as a numbered list of decisions, so that a
reviewer can answer each one separately and so that disagreement is recorded where it
lies and not spread over a long document. This page is the ballot for a sign-off.
The text behind each decision is in `PLAN.md`, `COMPONENTS.md`, `FACTS.md`, `contracts/`
and part 4 of the design; the self-contained statement for outside readers, with this ballot as its last section, is
version 3.4.3 in `reviews/` (`2026-12-08T0006Z-defect-discovery-architecture-v3.4.3-for-sign-off.md`); it replaces 3.4, 3.4.1 and 3.4.2, none of which had gone out.

**Nothing here is built or run.**

## Why the design is what it is

The rules in these pages are consequences. This section gives the line of thought they
follow from, and every numbered decision carries its own reason in a column beside it. Two
things follow from writing them that way. Where a case arises that no rule covers, it is
decided by the reason. And where a reason no longer holds, the rule is open again: a rule
is not kept for its own sake.

1. **What went wrong, and how it was found.** Four months of ordinary use of one laptop
   with three headsets produced about forty code defects. Most were not crashes. They were
   a wrong status, a missing reply, a state that never ended, silence where audio should
   be, nearly always around an interruption: a second request, a lost answer, a
   power-off, a restart. No detector reports these. They were found by people reading
   logs, and by a few tools built for one defect each and then put aside; one of those,
   an emulation of a controller that stops answering, found four defects in two days.
   **So** the suite looks where no detector looks (D1), and it begins by making those
   occasional tools systematic instead of inventing new ones (D32, D36).
2. **A test system deceives its makers more easily than the code under test does.** The
   main project had to retract claims that rested on a search's own filter, on one boot's
   count, on a deployment that had silently reverted. Its tests once reached the real
   machine and wrote a fabricated result. **So** a pass has to be witnessed (D6), facts
   are graded by what was done to establish them (D9), isolation is a tested capability
   and not an intention (D26, D27), and a task's pass is established by someone other than
   its implementer (D33).
3. **We know what is correct less well than we thought.** In the review rounds, clauses
   written here as documented turned out not to be in the documentation; the place where
   a reply can be observed was wrong on paper; one historical defect stood under the wrong
   procedure. **So** every clause carries the authority it really has, and a result
   against our own reading is a disagreement, never a violation (D4, D5); no deadline is
   asserted that no source gives (D16); and what a run showed is stored fact by fact, not
   as one word (D7, D8).
4. **We do not know whether the general method pays.** A tabulated or generated case may
   cost more than the hand-written test it replaces, and the one full contract
   written so far is at its fifth draft. **So** the work goes in iterations with one question,
   a prediction and a stop condition each (D31); every iteration leaves something useful
   alone (D3); the rival is always the best hand-written test (D23, D35); and nothing
   shared is built before a second use needs it (D20, D32).
5. **It has to stay cheap to change, and many must be able to work on it at once.** A
   program that grows as one piece ends with every fix needing knowledge of the whole, and
   cannot be split afterwards. The work here is to be given out as small, well-scoped
   tasks that can be done with modest effort and still be done well. **So** the suite is
   small parts with stated interfaces and their own tests (D17, D18), a part can be judged
   from what is next to it (D45, D46), interfaces mature before many build against them
   (D47), and the streams do not wait for each other (D30).
6. **What it is all for.** A fix, a test or a rule that reaches upstream and stays there.
   **So** whatever leaves is small and stands alone (D25), and for each kind of defect the
   first question is whether a change of interface would make it hard to write at all.

**Kept as a rule of this page:** a decision is not entered without its reason, and the
reason names the experience or the fact (by id, where the register has it) that it rests
on.

## How a reviewer answers

For each decision, one of three answers, and nothing else:

| answer | meaning | what must come with it |
|---|---|---|
| **GO** | start on this basis | nothing |
| **GO, dissent recorded** | start, although I would decide otherwise | one or two sentences: what, and what observation would prove me right |
| **BLOCK** | starting on this basis would make us run a wrong experiment, believe a wrong result, endanger the machine, or commit to something expensive to undo | a concrete counterexample: a source line, a contradiction between two named decisions, or a scenario; and which decision it changes |

**Which text.** A vote names the text it is on (version 3.4.3 of 2026-12-08). Several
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

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D1 | Its own ground is behaviour that is wrong without any detector noticing (a wrong status, a missing event, a stuck state, silent audio). Finding crashes from malformed input is left to existing fuzzers | Most of the roughly forty code defects that started this work were wrong behaviour around an interruption, and no crash detector reports a wrong status or a stuck state. Fuzzers already look for crashes; doing that again would add nothing | settled | all |
| D2 | No claim that every defect of a kind is found. "Exhaustive" is said only of a finite, listed set of situations | A bounded search says nothing outside its bound. The main project has had to retract claims of "never" that rested on one boot's count; the suite is built so that it cannot make that kind of claim | settled | all |
| D3 | Every iteration leaves something that is useful alone: a native test in upstream's form, a static rule, an emulator hook, a corrected clause, a reproducer, a written negative result | The general method may turn out to cost more than hand-written tests. If each step has left a test, a rule or a corrected clause, the work was worth doing either way; and small things that stand alone are what upstream accepts | settled | all |

## B. Rules of evidence

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D4 | What the code does today is never the judge of what is correct. It may decide where to interrupt | A contract learned from the code contains the code's defects. Two examples are already on record: the kernel answers a failed Set Device Class in a form the documentation does not give (F-027), and reports a silent controller as an authentication failure (F-029) | settled | all |
| D5 | Every clause carries a mark of its authority (specification; documentation; structural invariant; our reading; what the code does). A result against a clause that is only our reading is "agrees" or "disagrees with the proposed clause", never "violated" | More than once in these review rounds, clauses of ours were found marked as documentation that the documentation does not contain. A table that is only our reading, used as a judge, would send upstream a "violation" of a rule nobody but us wrote, and one such report costs more trust than many good ones earn | settled | K2 |
| D6 | A pass must be witnessed: the stimulus was realised, the target was exposed to it, the observer was alive. An armed injection that never fired proves nothing | A test whose injection never fires passes every time. The main project's retracted claims include a deployment that had silently reverted and was read as an effect of the treatment | settled | all that run |
| D7 | Stored per run: results per property, with evidence and the authority of the clause. A single verdict is computed from them for display and is never the primary record | One run can hold a real disagreement of form, a clause whose authority is open, and a collector that failed later. One word for the whole run erases two of the three | settled | K1 |
| D8 | A violation seen on the base and on the changed tree is still a result; the difference between them only says what changed | The reply form of Set Device Class differs from the documentation on the broken tree and on the fixed one (F-027). "Only the difference counts" would hide exactly the result nobody had | settled | K2 |
| D9 | Facts the design leans on are in a register with grades and a re-runnable command each; a grade is raised by doing, never by agreement; the design is changed only through the registers | The review rounds kept finding errors of fact that several readers had agreed with. Agreement did not catch them; re-deriving did (writing the commands found a wrong count, F-066). A fact is worth what was done to establish it | settled | all |
| D10 | A finding keeps apart the requirement violated, the mechanism once diagnosed, and how it was detected. The twelve properties are what the suite checks, not a list every defect must fit | The founding defect was a missing table entry, which no dynamic property detects, and one mechanism is often seen by several detectors. Filing by detector would misplace the first and split the second | settled | — |

## C. Contracts and scenarios

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D11 | Contracts in three layers: shared definitions and a status table; one row per command; a full contract only where a procedure has state of its own | The one full contract written so far is at its fifth draft, with errors found by reviewers in earlier ones, while most commands need only a form, a list of statuses and a probe. A document per command would cost more than the tests it serves | provisional: K2 writes the first row, K6 asks whether a full contract judges anything more | K2, K6 |
| D12 | A clause of a full contract takes precedence over the general status table where the requested effect is in place | The general table would call "success after the controller refused" wrong. But when an inquiry has ended by itself and the cancel is refused, success is the truthful answer, and the kernel gives it (F-025) | settled | K6 |
| D13 | A contract is identified by its exact revision; a corrected contract gives a new evaluation of the kept observation and does not rewrite the old result | A change of wording changes what an old result means. An upstream fix changed its own required outcome between its first and third posting (F-032); a contract of ours will do the same | settled | K2 |
| D14 | A perturbation says where it acts (command lost; answer lost; and the two delayed forms); its meaning is read per command before a case relies on it | A command that is lost and an answer that is lost leave the controller in different states, and the host owes different things after each. What a hook withholds also differs from command to command (F-061) | settled | K3a |
| D15 | A run is classed by the history that really happened (valid; a known deviation; hostile), not by how it was produced | A fault put in through a controller model can produce a history no real controller may produce, and then the normal guarantees do not apply. The discovery race stood under the wrong history until the reviewers of version 3.3 found it (F-068) | settled | K6 |
| D16 | No deadline is asserted that no source establishes. Until one is, a wait is an observation budget, and a stuck state is judged by the recovery probe and by truthful state | Two seconds is a timer of the kernel's, not a promise of the interface (F-020). A deadline we invent turns correct code into failing tests, and failing tests on correct code teach everyone to ignore the suite | settled | K2, K6 |

## D. Construction

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D17 | The suite is small parts in the manner of a distribution's packages, each with a stated interface, its own tests, its own development cycle and few dependencies. The aim is that the cost of a change stays local and the whole does not grow toward "everything depends on everything". Bounded dependencies are a means to that, not a proof of it | The owner's experience of how a program grown as one piece ends: each fix needs knowledge of the whole, the cost of a change rises with the square of the size, and a later split fails because the dependencies were never explicit. A suite meant to live for years starts where that is still cheap to avoid | settled as an aim; how well it holds is measured (D19) | all |
| D18 | Enforced: no cycles; no import across streams; use only through the stated interface; own tests that run without a user; exact revisions recorded | A rule that nothing checks decays. These are the ones that keep a later cut possible; without them the parts are parts in name only | settled | from the first shared part |
| D19 | Thresholds, not laws: a fourth direct dependency needs a written reason; reported at every iteration is who uses each shared part and how many users one change touched | A hard cap is met by a wrapper that hides the coupling instead of removing it, and a base part is properly used by many. What matters is how far one change travels, so that is what is counted | settled | — |
| D20 | A part is cut out when it has an interface testable alone and a second user or an inherent reason (the testbed, which every stream runs in). No machinery (manifests, checker) before there are parts to check | An interface drawn before anything uses it is a guess, and a wrong guess is itself coupling. The map of parts in earlier versions was withdrawn as a list of things to build for this reason | settled | — |
| D21 | Three tiers: private to a stream; shared by named streams; base, only what every stream needs | What two kernel streams share is not thereby something the audio stream needs. Without tiers, everything shared drifts into the base, and the base becomes the monolith | settled | — |
| D22 | The shared record format is an envelope only; payloads belong to their boundary; it is frozen after three different streams have each written a trace | A socket cookie, a USB transfer and an audio sample have nothing in common except order, source and whether the capture was complete. A common format that knows more than that ties every stream to every other | provisional: K1, T1, A1 | K1 |
| D23 | Checks live with the stream that needs them; in stream K inside the native tester, with the raw evidence kept. A check becomes shared when a second stream needs the same one | The rival of every tabulated check is a hand-written case in upstream's tester. If the check lived elsewhere, each would exist twice, and the comparison of cost would be unfair to both | provisional: K2, K4 | K2 |
| D24 | The first adapter is tried inside upstream's existing management tester; a sibling tester only if that proves structurally wrong, and then the reason is evidence | Upstream's tester already has the event loop, the emulated controller and over five hundred cases, and it runs in upstream's own automation. A new runner would have to earn all of that again before it tested anything | provisional: K1 | K1 |
| D45 | **Development locality** is a requirement: a part can be understood, changed and verified from its own source, interface and tests and the interfaces of what it declares, so that work can be given out in small, well-scoped tasks to several implementers at once, each doable with modest effort and little context, the quality secured by the card and its acceptance test. Measured by how many parts an ordinary change touches | The work is to be done by several implementers at once, each with a narrow task and little context. That is possible only if a part can be judged from what is next to it | settled | all |
| D46 | A part is built and tested seeing only what it declares, in the testbed; an undeclared dependency fails | A list of declared dependencies is believed, not tested. In a clean environment an undeclared one is simply absent and the build fails; this is what makes a distribution's packages independent in fact and not only on paper | settled; applies from the first part cut out | — |
| D47 | An interface is provisional (first user defines it; at most two build against it), then candidate (two different users have exercised it), then stable (reviewed, with compatibility tests); only a stable interface is built against by many at once | Work is cheap to give out in parallel, and a dozen implementations against an interface that is still moving are a dozen incompatible ones | settled | K4 on |
| D48 | Three levels of checking: a part's own tests; its direct users' tests when its interface changes; runs across parts at intervals | A part's own tests cannot see a shared clock, a reset or a lifecycle that crosses parts, and running everything on every change would undo the locality. Three levels put each check where its cost belongs | settled | — |
| D25 | What reaches upstream is small and stands alone: a fix, a native test, where wanted an emulator feature. Nothing upstream depends on this suite existing | Maintainers review small things that stand alone, and nothing of theirs may come to depend on a private suite. The main project's kernel fix and its eleven BlueZ commits reached upstream in that form | settled | all |

## E. Isolation

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D26 | The guarantee: outside an expressly authorised hardware experiment, a run makes no persistent change to the host's files, services or devices except in one declared result directory, and reaches no undeclared host resource, for reading either. Where this cannot be set up, nothing runs | The main project's own tests once closed a live trial, wrote a fabricated row of results and read the real system journal for weeks (F-117). A suite that drives a kernel can damage its machine, and can quietly test that machine in place of its fixture | settled | all that run |
| D27 | Isolation is a tested capability: a versioned testbed profile with probes that do leak and must each be caught, checked from outside; every run records its profile | Those accidents happened because redirection was opt-in and nobody tested the boundary, and the instrument built afterwards needed tightening more than once. A boundary that is not probed is only assumed | settled | X1 |
| D28 | Which mechanism makes the boundary (a virtual machine around the whole run; a container; unprivileged namespaces) is decided by X1 on the machine at hand. Preference, not yet decision: the heavier, proven boundary unless the lighter one passes every probe | Whether unprivileged namespaces can be used differs between distributions, a container shares the host's kernel, and a virtual machine can be handed the host's root (F-069). Reviewers differ on the choice, and only the probes on the machine at hand can settle it | **open** | X1 |
| D29 | The kernel under test is always a guest's; the first profile is upstream's virtual-machine runner with coverage off | A defect in the kernel under test must not be a defect in the machine that runs the suite. Upstream's runner already provides a guest; with coverage on it shares one directory writable (F-069), hence coverage off | provisional: X1 | X1, K1 |

## F. Process

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D30 | Work runs as independent streams (what is known; management interface; USB transport; audio; sequences against a model; static search). Independent means: each builds, runs and checks against pinned versions without an unfinished part of another | One stream's delay or failure must not stop the others, and several implementers must be able to work at once. Streams that need each other's unfinished parts are one stream | settled | all |
| D31 | Iterations: one question each; prediction, acceptance and stop condition written first; each ends with something that works; five possible endings, one of them "could not be made trustworthy within its allowance: approach suspended" | An experiment that can only succeed teaches nothing, and one without an allowance is repaired for ever. Writing the prediction and the stop condition first is what makes a negative result a result | settled | all |
| D32 | Each stream starts from something that already works (a seed), which is history and not yet part of the suite; nothing shared is built ahead of its second use | The tools the main project built for single defects work (one emulation found four defects in two days, F-111), but they were occasional: no stated bound, no account of what they missed, never run again. Starting from them keeps something running at every step. Building shared machinery ahead of its use is how a framework that tests nothing gets built | settled | all |
| D33 | An iteration is split into work packages small enough to be given out in parallel (`PLAN.md`): one goal, pinned inputs, the files it may touch, an acceptance test that exists beforehand, is seen to fail first and is run outside the implementer's reach, what is out of scope. Judgements about what is correct (clauses, authority, verdict rules) are not given out | A pass reported by whoever did the work is not a pass: the main project has a fabricated result in its history. And the costliest errors of these review rounds were in judgements of what is correct, which is why those are not given out | settled | all |
| D34 | Controls: the project's own fixed defects calibrate; a claim beyond calibration needs a control chosen by someone else under a written protocol | The project's own fixed defects shaped the checks. Passing them shows that the suite recognises what it was built around, and nothing about defects it has not seen | settled | K4 on |
| D35 | Cost comparisons record shared investigation apart, reverse the order of writing on the next procedure, and treat one pair as an observation | Of two things written one after the other, the second is always cheaper, because the investigation was done for the first. Unless the order is reversed, the comparison measures the order | settled | K4, K5 |
| D36 | No stream has priority; the transport stream, whose seed has already found defects, does not wait behind the management stream | The transport emulation is the only seed that has already found defects. Making it wait behind the stream with the subtler questions would delay the most direct test of what systematic use adds | settled | T1 |

## G. The first iterations

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| D37 | X1: qualify the launch profile the next run will use, with the probes of `COMPONENTS.md` | Nothing may run before it is shown to run isolated (D26), and the cheapest moment to learn that the boundary cannot be built as hoped is before anything depends on it | settled | — |
| D38 | K1: on the existing silent-controller case for Set Device Class, a monitor-channel observer; one question (what does it establish: emitted, received, delivered, and for which socket); a base run of the unmodified tester first | On paper, the place where a reply can be observed was wrong until the reviewers of version 3.3 found it. So the first step only observes, and asks what the observation establishes, before anything is judged by it | settled | — |
| D39 | K2: three results reported apart on that case: a kernel timeout witnessed; the status against the proposed table; the reply's form against the documentation, expected to differ on both trees | The existing hand-written case asserts one status. The same run holds three separate results, one of them not known to us before these reviews (F-027). Reporting them apart is the first test of whether the method says more than its rival | settled | — |
| D40 | T1: the project's transport emulation made re-runnable with both ends of its link inside the testbed | The instrument that has found the most is the one to make repeatable first; there the question "what does systematic use add to occasional use?" can be asked most directly | settled | — |
| D41 | A1: one existing audio test run four ways (muted; wrong device; unrelated nonzero signal; stale content) to find what its check establishes | The existing audio check passes on any nonzero byte (F-083). If it cannot tell the right signal from a stale or a foreign one, every later audio result is in doubt, so that is found out before anything is built on it | settled | — |
| D42 | Q1: a set model with generated sequences for advertising instances, against hand-written sequence tests of the same commands | One known defect confused a count with an identifier (the hidden advertising instance). Errors of that kind live in sequences of add, remove and list, which a small model generates and hand-written cases rarely cover | settled | — |
| D43 | S1: one written pattern over the management source (an internal error number where a protocol status is expected), with a known positive and named negatives | One defect of this kind was found by a reviewer reading the source. A written pattern can look for its siblings in an afternoon, with no testbed at all | settled | — |
| D44 | H2: the table of known defects by what each needs and how it was found; bounds from it are provisional until checked against defects found by others | The bounds of every stream (how many faults, how many actors) should come from what the known defects needed, not from taste; and which instrument found what shows where effort pays | settled | — |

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
