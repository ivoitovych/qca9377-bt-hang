# Decisions: what is settled, what is provisional, what is open

The design of the defect-discovery suite as a numbered list of decisions, so that a
reviewer can answer each one separately and so that disagreement is recorded where it
lies and not spread over a long document. This page is the ballot for a sign-off.
The text behind each decision is in `PLAN.md`, `COMPONENTS.md`, `FACTS.md`, `contracts/`
and, as history, `archive/`; the self-contained statement for outside readers, with this ballot as its last section, is
version 3.4.5 in `reviews/` (`2026-12-08T0051Z-defect-discovery-architecture-v3.4.5-final-with-errata.md`): 3.4.3, the text all seven reviewers voted on, corrected after that ballot (3.4.4) and with the errata of the recheck.

**Signed off 2026-12-08.** All seven outside reviewers answer go on version 3.4.5; no block
stands on any decision. The steps were a ballot on 3.4.3, a recheck of the corrections
(3.4.4) and a recheck of the errata (3.4.5); the tallies are below, and the sign-off page is
`reviews/2026-12-08T0219Z-defect-discovery-architecture-v3.4.5-signed-off-by-all-seven-reviewers.md`. A go says that the reviewer knows of nothing that should stop the work. It
starts nothing: each iteration starts on the operator's word.

**Names.** Since 2026-12-09 a decision is written `DEC-nn` and an open item `DEC-On`, so that
no other page of the repository can mistake them for its own D-numbers. `DEC-17` here is
"D17" of version 3.4.5 and of every review page; those pages are not changed. `BRIEF.md`,
"Names used here", lists the other forms.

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
   **So** the suite looks where no detector looks (DEC-01), and it begins by making those
   occasional tools systematic instead of inventing new ones (DEC-32, DEC-36).
2. **A test system deceives its makers more easily than the code under test does.** The
   main project had to retract claims that rested on a search's own filter, on one boot's
   count, on a deployment that had silently reverted. Its tests once reached the real
   machine and wrote a fabricated result. **So** a pass has to be witnessed (DEC-06), facts
   are graded by what was done to establish them (DEC-09), isolation is a tested capability
   and not an intention (DEC-26, DEC-27), and a task's pass is established by someone other than
   its implementer (DEC-33).
3. **We know what is correct less well than we thought.** In the review rounds, clauses
   written here as documented turned out not to be in the documentation; the place where
   a reply can be observed was wrong on paper; one historical defect stood under the wrong
   procedure. **So** every clause carries the authority it really has, and a result
   against our own reading is a disagreement, never a violation (DEC-04, DEC-05); no deadline is
   asserted that no source gives (DEC-16); and what a run showed is stored fact by fact, not
   as one word (DEC-07, DEC-08).
4. **We do not know whether the general method pays.** A tabulated or generated case may
   cost more than the hand-written test it replaces, and the one full contract
   written so far is at its fifth draft. **So** the work goes in iterations with one question,
   a prediction and a stop condition each (DEC-31); every iteration leaves something useful
   alone (DEC-03); the rival is always the best hand-written test (DEC-23, DEC-35); and nothing
   shared is built before a second use needs it (DEC-20, DEC-32).
5. **It has to stay cheap to change, and many must be able to work on it at once.** A
   program that grows as one piece ends with every fix needing knowledge of the whole, and
   cannot be split afterwards. The work here is to be given out as small, well-scoped
   tasks that can be done with modest effort and still be done well. **So** the suite is
   small parts with stated interfaces and their own tests (DEC-17, DEC-18), a part can be judged
   from what is next to it (DEC-45, DEC-46), interfaces mature before many build against them
   (DEC-47), and the streams do not wait for each other (DEC-30).
6. **What it is all for.** A fix, a test or a rule that reaches upstream and stays there.
   **So** whatever leaves is small and stands alone (DEC-25), and for each kind of defect the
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

**Which text.** An answer names the text it is on (version 3.4.5 of 2026-12-08; votes on 3.4.3 and answers in the recheck of 3.4.4 stand for everything the errata did not touch). Several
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
mistake, which is why a fact is graded by what was done and not by who agreed (DEC-09).

**When architecture rounds end.** After a sign-off round, a further round on the design as
a whole is held only if the round before it changed a planned experiment, a boundary
between parts, a rule of evidence or the isolation guarantee. Otherwise what goes to
reviewers is an iteration's record and data. Review of single decisions goes on for as long
as it finds something.

## A. What the suite is for

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| DEC-01 | Its own ground is behaviour that is wrong without any detector noticing (a wrong status, a missing event, a stuck state, silent audio). Finding crashes from malformed input is left to existing fuzzers | Most of the roughly forty code defects that started this work were wrong behaviour around an interruption, and no crash detector reports a wrong status or a stuck state. Fuzzers already look for crashes; doing that again would add nothing | settled | all |
| DEC-02 | No claim that every defect of a kind is found. "Exhaustive" is said only of a finite, listed set of situations | A bounded search says nothing outside its bound. The main project has had to retract claims of "never" that rested on one boot's count; the suite is built so that it cannot make that kind of claim | settled | all |
| DEC-03 | Every iteration leaves something that is useful alone: a native test in upstream's form, a static rule, an emulator hook, a corrected clause, a reproducer, a written negative result | The general method may turn out to cost more than hand-written tests. If each step has left a test, a rule or a corrected clause, the work was worth doing either way; and small things that stand alone are what upstream accepts | settled | all |

## B. Rules of evidence

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| DEC-04 | What the code does today is never the judge of what is correct. It may decide where to interrupt | A contract learned from the code contains the code's defects. Two examples are already on record: the kernel answers a failed Set Device Class in a form the documentation does not give (F-027), and reports a silent controller as an authentication failure (F-029) | settled | all |
| DEC-05 | Every clause carries a mark of its authority (specification; documentation; structural invariant; our reading; what the code does). A result against a clause that is only our reading is "agrees" or "disagrees with the proposed clause", never "violated" | More than once in these review rounds, clauses of ours were found marked as documentation that the documentation does not contain. A table that is only our reading, used as a judge, would send upstream a "violation" of a rule nobody but us wrote, and one such report costs more trust than many good ones earn | settled | K2 |
| DEC-06 | A pass must be witnessed: the stimulus was realised, the target was exposed to it, the observer was alive. An armed injection that never fired proves nothing. A claim that something did *not* happen needs more than a live observer: support for the completeness of what was captured (F-013) | A test whose injection never fires passes every time. The main project's retracted claims include a deployment that had silently reverted and was read as an effect of the treatment | settled | all that run |
| DEC-07 | Stored per run: results per property, with evidence and the authority of the clause. A single verdict is computed from them for display and is never the primary record | One run can hold a real disagreement of form, a clause whose authority is open, and a collector that failed later. One word for the whole run erases two of the three | settled | K1 |
| DEC-08 | A violation seen on the base and on the changed tree is still a result; the difference between them only says what changed | The reply form of Set Device Class differs from the documentation on the broken tree and on the fixed one (F-027). "Only the difference counts" would hide exactly the result nobody had | settled | K2 |
| DEC-09 | Facts the design leans on are in a register with grades, each with evidence that fits its grade (a re-runnable command for what was read in a repository; a saved source for what others published; a pointer for what is only in the main project's records); a grade is raised by doing, never by agreement; the design is changed only through the registers | The review rounds kept finding errors of fact that several readers had agreed with. Agreement did not catch them; re-deriving did (writing the commands found a wrong count, F-066). A fact is worth what was done to establish it | settled | all |
| DEC-10 | A finding keeps apart the requirement violated, the mechanism once diagnosed, and how it was detected. The twelve properties are what the suite checks, not a list every defect must fit | The founding defect was a missing table entry, which no dynamic property detects, and one mechanism is often seen by several detectors. Filing by detector would misplace the first and split the second | settled | — |

## C. Contracts and scenarios

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| DEC-11 | Contracts in three layers: shared definitions and a status table; one row per command; a full contract only where a procedure has state of its own | The one full contract written so far is at its fifth draft, with errors found by reviewers in earlier ones, while most commands need only a form, a list of statuses and a probe. A document per command would cost more than the tests it serves | provisional: K2 writes the first row, K6 asks whether a full contract judges anything more | K2, K6 |
| DEC-12 | A clause of a full contract takes precedence over the general status table where the requested effect is in place | The general table would call "success after the controller refused" wrong. But when an inquiry has ended by itself and the cancel is refused, success is the truthful answer, and the kernel gives it (F-025) | settled | K6 |
| DEC-13 | A contract is identified by its exact revision; a corrected contract gives a new evaluation of the kept observation and does not rewrite the old result | A change of wording changes what an old result means. An upstream fix changed its own required outcome between its first and third posting (F-032); a contract of ours will do the same | settled | K2 |
| DEC-14 | A perturbation says where it acts (command lost; answer lost; and the two delayed forms); its meaning is read per command before a case relies on it | A command that is lost and an answer that is lost leave the controller in different states, and the host owes different things after each. What a hook withholds also differs from command to command (F-061) | settled | K3a |
| DEC-15 | A run is classed by the history that really happened (valid; a known deviation; hostile), not by how it was produced | A fault put in through a controller model can produce a history no real controller may produce, and then the normal guarantees do not apply. The discovery race stood under the wrong history until the reviewers of version 3.3 found it (F-068) | settled | K6 |
| DEC-16 | No deadline is asserted that no source establishes. Until one is, a wait is an observation budget, and a stuck state is judged by the recovery probe and by truthful state | Two seconds is a timer of the kernel's, not a promise of the interface (F-020). A deadline we invent turns correct code into failing tests, and failing tests on correct code teach everyone to ignore the suite | settled | K2, K6 |

## D. Construction

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| DEC-17 | The suite is small parts in the manner of a distribution's packages, each with a stated interface, its own tests, its own development cycle and few dependencies. The aim is that the cost of a change stays local and the whole does not grow toward "everything depends on everything". Bounded dependencies are a means to that, not a proof of it | The owner's experience of how a program grown as one piece ends: every part comes to depend on every other, so the relations to keep in mind can grow with the square of the number of parts; each fix then needs knowledge of the whole, and a later split fails because the dependencies were never explicit. A suite meant to live for years starts where that is still cheap to avoid | settled as an aim; how well it holds is measured (DEC-19) | all |
| DEC-18 | Enforced: no cycles; no import across streams; use only through the stated interface; own tests that run without a user; exact revisions recorded | A rule that nothing checks decays. These are the ones that keep a later cut possible; without them the parts are parts in name only | settled | from the first shared part |
| DEC-19 | Thresholds, not laws: a fourth direct dependency needs a written reason; reported at every iteration is who uses each shared part and how many users one change touched | A hard cap is met by a wrapper that hides the coupling instead of removing it, and a base part is properly used by many. What matters is how far one change travels, so that is what is counted | settled | — |
| DEC-20 | A part is cut out when it has an interface testable alone and a second user or an inherent reason (the testbed, which every stream runs in). No machinery (manifests, checker) before there are parts to check | An interface drawn before anything uses it is a guess, and a wrong guess is itself coupling. The map of parts in earlier versions was withdrawn as a list of things to build for this reason | settled | — |
| DEC-21 | Three tiers: private to a stream; shared by named streams; base, only what every stream needs | What two kernel streams share is not thereby something the audio stream needs. Without tiers, everything shared drifts into the base, and the base becomes the monolith | settled | — |
| DEC-22 | The record format is an envelope only (format version; source; local sequence number; clock domain and time; payload reference; evidence health), with payloads that belong to their boundary. It starts private to stream K, becomes a shared part of the streams that write traces when a second one does, and is base only if every stream needs it. After three different streams have each written a trace it may be made stable, and only through DEC-47: reviewed, with compatibility tests of its own | A socket cookie, a USB transfer and an audio sample have nothing in common except order, source and whether the capture was complete. A common format that knows more than that ties every stream to every other | provisional: K1, T1, A1 | K1 |
| DEC-23 | Checks live with the stream that needs them; in stream K inside the native tester, with the raw evidence kept. A check becomes shared when a second stream needs the same one | The rival of every tabulated check is a hand-written case in upstream's tester. If the check lived elsewhere, each would exist twice, and the comparison of cost would be unfair to both | provisional: K2, K4 | K2 |
| DEC-24 | The first adapter is tried inside upstream's existing management tester; a sibling tester only if that proves structurally wrong, and then the reason is evidence | Upstream's tester already has the event loop, the emulated controller and over five hundred cases, and it runs in upstream's own automation. A new runner would have to earn all of that again before it tested anything | provisional: K1 | K1 |
| DEC-45 | **Development locality** is a requirement: a part can be understood, changed and verified from its own source, interface and tests and the interfaces of what it declares, so that work can be given out in small, well-scoped tasks to several implementers at once, each doable with modest effort and little context, the quality secured by the card and its acceptance test. Measured by how many parts an ordinary change touches | The work is to be done by several implementers at once, each with a narrow task and little context. That is possible only if a part can be judged from what is next to it | settled | all |
| DEC-46 | A part is built and tested seeing only what it declares, in the testbed; an undeclared dependency fails | A list of declared dependencies is believed, not tested. In a clean environment an undeclared one is simply absent and the build fails; this is what makes a distribution's packages independent in fact and not only on paper | settled; applies from the first part cut out | — |
| DEC-47 | An interface is provisional (first user defines it; at most two build against it), then candidate (two different users have exercised it), then stable (reviewed, with compatibility tests); only a stable interface is built against by many at once | Work is cheap to give out in parallel, and a dozen implementations against an interface that is still moving are a dozen incompatible ones | settled | K4 on |
| DEC-48 | Three levels of checking: a part's own tests; its direct users' tests when its interface changes; runs across parts at intervals | A part's own tests cannot see a shared clock, a reset or a lifecycle that crosses parts, and running everything on every change would undo the locality. Three levels put each check where its cost belongs | settled | — |
| DEC-25 | What reaches upstream is small and stands alone: a fix, a native test, where wanted an emulator feature. Nothing upstream depends on this suite existing | Maintainers review small things that stand alone, and nothing of theirs may come to depend on a private suite. The main project's kernel fix and its eleven BlueZ commits reached upstream in that form | settled | all |

## E. Isolation

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| DEC-26 | The guarantee: outside an expressly authorised hardware experiment, a run makes no persistent change to the host's files, services or devices except in one declared result directory, and reaches no undeclared host resource, for reading either. Where this cannot be set up, nothing runs | The main project's own tests once closed a live trial, wrote a fabricated row of results and read the real system journal for weeks (F-117). A suite that drives a kernel can damage its machine, and can quietly test that machine in place of its fixture | settled | all that run |
| DEC-27 | Isolation is a tested capability: a versioned testbed profile with probes that do leak and must each be caught, checked from outside; every run records its profile | Those accidents happened because redirection was opt-in and nobody tested the boundary, and the instrument built afterwards needed tightening more than once. A boundary that is not probed is only assumed | settled | X1 |
| DEC-28 | Which mechanism makes the boundary (a virtual machine around the whole run; a container; unprivileged namespaces) is decided by X1 on the machine at hand. Preference, not yet decision: the heavier, proven boundary unless the lighter one passes every probe | Whether unprivileged namespaces can be used differs between distributions, a container shares the host's kernel, and a virtual machine can be handed the host's root (F-069). Reviewers differ on the choice, and only the probes on the machine at hand can settle it | **open** | X1 |
| DEC-29 | Outside an expressly authorised hardware experiment, the kernel under test is a guest's. The first profile is upstream's virtual-machine runner with coverage off, inside an outer confinement: the bare runner shares the host's root with its guest (F-069) | A defect in the kernel under test must not be a defect in the machine that runs the suite. Upstream's runner already provides a guest; with coverage on it shares one directory writable (F-069), hence coverage off | provisional: X1 | X1, K1 |

## F. Process

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| DEC-30 | Work runs as independent streams (what is known; management interface; USB transport; audio; sequences against a model; static search). Independent means: each builds, runs and checks against pinned versions without an unfinished part of another | One stream's delay or failure must not stop the others, and several implementers must be able to work at once. Streams that need each other's unfinished parts are one stream | settled | all |
| DEC-31 | Iterations: one question each; prediction, acceptance and stop condition written first; each ends with something that works; five possible endings, one of them "could not be made trustworthy within its allowance: approach suspended" | An experiment that can only succeed teaches nothing, and one without an allowance is repaired for ever. Writing the prediction and the stop condition first is what makes a negative result a result | settled | all |
| DEC-32 | Each stream starts from something that already works (a seed), which is history and not yet part of the suite; nothing shared is built ahead of its second use | The tools the main project built for single defects work (one emulation found four defects in two days, F-111), but they were occasional: no stated bound, no account of what they missed, never run again. Starting from them keeps something running at every step. Building shared machinery ahead of its use is how a framework that tests nothing gets built | settled | all |
| DEC-33 | An iteration is split into work packages small enough to be given out in parallel (`PLAN.md`): one goal, pinned inputs, the files it may touch, acceptance criteria that exist beforehand and are checked outside the implementer's reach (for a change of executable behaviour, a test seen to fail first; for reading, measuring, reproducing or qualifying, that the procedure was followed and the evidence supports the result, a negative result included), what is out of scope. Judgements about what is correct (clauses, authority, verdict rules) are not given out | A pass reported by whoever did the work is not a pass: the main project has a fabricated result in its history. And the costliest errors of these review rounds were in judgements of what is correct, which is why those are not given out | settled | all |
| DEC-34 | Controls: the project's own fixed defects calibrate; a claim beyond calibration needs a control chosen by someone else under a written protocol | The project's own fixed defects shaped the checks. Passing them shows that the suite recognises what it was built around, and nothing about defects it has not seen | settled | K4 on |
| DEC-35 | Cost comparisons record shared investigation apart, reverse the order of writing on the next procedure, and treat one pair as an observation | Of two things written one after the other, the second is always cheaper, because the investigation was done for the first. Unless the order is reversed, the comparison measures the order | settled | K4, K5 |
| DEC-36 | No stream has priority; the transport stream, whose seed has already found defects, does not wait behind the management stream | The transport emulation is the only seed that has already found defects. Making it wait behind the stream with the subtler questions would delay the most direct test of what systematic use adds | settled | T1 |

## G. The first iterations

| # | Decision | Because | Status | Needed by |
|---|---|---|---|---|
| DEC-37 | X1: qualify the launch profile the next run will use, with the probes of `COMPONENTS.md`, in this order: the probes shown to work in a disposable environment that shares nothing with the host; the profile shown to start, with a fixture program; the probes run inside it and judged from outside; only then a Bluetooth tester in it | Nothing may run before it is shown to run isolated (DEC-26), and the cheapest moment to learn that the boundary cannot be built as hoped is before anything depends on it | settled | — |
| DEC-38 | K1: on the existing silent-controller case for Set Device Class, a monitor-channel observer; one question (what does it establish: emitted, received, delivered, and for which socket); a base run of the unmodified tester first. A captured reply is evidence of an emission; that there was exactly one is not claimed from the monitor alone (F-013) | On paper, the place where a reply can be observed was wrong until the reviewers of version 3.3 found it. So the first step only observes, and asks what the observation establishes, before anything is judged by it | settled | — |
| DEC-39 | K2: three results reported apart on that case: a kernel timeout witnessed; the status against the proposed table; the reply's form against the documentation, expected to differ on both trees. The chosen mutant (Timeout changed to Failed) counts as detected only by the check whose own result changes, which here is the existing exact-status case | The existing hand-written case asserts one status. The same run holds three separate results, one of them not known to us before these reviews (F-027). Reporting them apart is the first test of whether the method says more than its rival | settled | — |
| DEC-40 | T1: the project's transport emulation made re-runnable with both ends of its link inside the testbed | The instrument that has found the most is the one to make repeatable first; there the question "what does systematic use add to occasional use?" can be asked most directly | settled | — |
| DEC-41 | A1: one existing audio test run four ways (muted; wrong device; unrelated nonzero signal; stale content) to find what its check establishes. Wrong device and stale content are judged from a fixture record of receiver and phase, not from a labelled file; what the sample check distinguishes and what the live fixture established are reported apart | The existing audio check passes on any nonzero byte (F-083). If it cannot tell the right signal from a stale or a foreign one, every later audio result is in doubt, so that is found out before anything is built on it | settled | — |
| DEC-42 | Q1: a set model with generated sequences for advertising instances, against hand-written sequence tests of the same commands | One known defect confused a count with an identifier (the hidden advertising instance). Errors of that kind live in sequences of add, remove and list, which a small model generates and hand-written cases rarely cover | settled | — |
| DEC-43 | S1: one written pattern over the management source (an internal error number where a protocol status is expected), with a known positive and named negatives | One defect of this kind was found by a reviewer reading the source. A written pattern can look for its siblings in an afternoon, with no testbed at all | settled | — |
| DEC-44 | H2: the table of known defects by what each needs and how it was found; bounds from it are provisional until checked against defects found by others | The bounds of every stream (how many faults, how many actors) should come from what the known defects needed, not from taste; and which instrument found what shows where effort pays | settled | — |

## Open, on purpose (not on the ballot)

| # | Question | Decided by |
|---|---|---|
| DEC-O1 | Which isolation mechanism (DEC-28) | X1 |
| DEC-O2 | Whether anything shared survives a second procedure of another form, and so whether there is a "row format" at all | K4, K5 |
| DEC-O3 | Whether a generated or tabulated case ever costs less than a hand-written one for the same obligations | K4, K5 |
| DEC-O4 | What the record envelope must hold | K1, T1, A1 |
| DEC-O5 | Which rows of the status table the maintainers accept | asked upstream; K2 supplies the observation |
| DEC-O6 | Whether the Set Device Class reply form is a defect of the code or of the documentation (`REGISTER.md`, DD-0001) | the maintainers |
| DEC-O7 | How faults are combined beyond single ones | after K4, from H2 |
| DEC-O8 | Whether an answer can be delayed without an emulator change | K3b |

## The ballot on version 3.4.3

All seven voted on version 3.4.3 on 2026-12-08. No reviewer asked for a redesign, a new part, a new property or another round on the whole text. Every block came with a counterexample and a small correction, and every one is taken; none is rejected. **Decisions whose text or application changed, and which come back for recheck:** DEC-06 (as applied in K1), DEC-09, DEC-21, DEC-22, DEC-23, DEC-26 and DEC-27 (as applied in X1), DEC-29, DEC-33, DEC-37, DEC-38, DEC-39, DEC-41. Votes on all other decisions stand.

| reviewer | answer on 3.4.3 | decisions blocked | dissents recorded |
|---|---|---|---|
| 1 | go, dissent recorded | none | the first cards: K1-b with K1-c; K1 with Q1 in one tester |
| 2 | go on the foundation and the component model; four blocks | DEC-33, DEC-37, DEC-38, DEC-39 | DEC-12, DEC-15, DEC-22, DEC-23, DEC-34, DEC-41 |
| 3 | go on all else; six blocks | DEC-26 with DEC-27 and DEC-37; DEC-33; DEC-21 with DEC-22; the cards K1-b and K1-d; DEC-23; DEC-09 | none |
| 6 | go on every decision | none | DEC-29, DEC-38; DEC-22 and DEC-23 as before |
| 7 | go on all else; three blocks | DEC-37, DEC-39, DEC-41 | the earlier reservation on DEC-22 and DEC-23 withdrawn as met by DEC-47 |
| 8 | go on all else; four blocks | DEC-06 with DEC-38; DEC-09; DEC-22; DEC-33 | DEC-13 with DEC-23 |
| 9 | go on all else; two blocks | DEC-27 with DEC-37; DEC-38 | none |

## The recheck of version 3.4.4

Six of the seven rechecked version 3.4.4 on 2026-12-08. Five answer go with no row held. Reviewer 3 holds four rows, each on a sentence elsewhere in the text that still said what the correction had removed; those sentences are changed (errata E1 to E4). Reviewers 2, 6, 7 and 8 listed further seams and inputs without holding anything; they are taken too (E5 to E16). No reviewer asks for another round on the whole text; several ask that the next thing they see be an iteration's record.

| reviewer | answer on 3.4.4 | rows held | dissents |
|---|---|---|---|
| 1 | go, dissent recorded | none | card K1-b beside the unmodified base |
| 2 | go; all four blocks withdrawn | none | DEC-06 (new). DEC-12, DEC-15, DEC-23, DEC-34 kept. DEC-22, DEC-41 withdrawn |
| 3 | go on C4, C5, C6, C8 | C1, C2, C3, C7, each on one or two sentences that had not caught up with the correction | none |
| 6 | go on all eight | none | DEC-29, DEC-38, and DEC-22 with DEC-23, all withdrawn |
| 7 | go; three blocks withdrawn | none | none |
| 8 | go; four blocks withdrawn | none | DEC-13 with DEC-23 kept, for K2 to settle |
| 9 | recheck of 3.4.4 not received; answered on 3.4.5 (next table) | | |

## The recheck of version 3.4.5: the sign-off

All seven answered on 2026-12-08. No row is held, and no reviewer asks for a further text
or a further round on the design; several say that the next thing they should see is an
iteration's record.

| reviewer | answer on 3.4.5 | blocks withdrawn | dissents |
|---|---|---|---|
| 1 | go | — | the dissent on card K1-b withdrawn |
| 2 | go | (withdrawn at 3.4.4) | DEC-06 withdrawn. Kept, none holding anything: DEC-12, DEC-15, DEC-23 with DEC-13, DEC-34 |
| 3 | go | the four held at 3.4.4 (C1, C2, C3, C7) | none |
| 6 | go | — | none |
| 7 | go | (withdrawn at 3.4.4) | none |
| 8 | go | (withdrawn at 3.4.4) | one new, on the adapter of Q1 (below). DEC-13 with DEC-23 kept, for K2 |
| 9 | go | both from the ballot on 3.4.3 (isolation qualification; the monitor's completeness) | none |

Three sentences of version 3.4.5 still use older wording, noted by reviewers 2, 7, 8 and 9
as not worth another text: the sentence before its contents ("the command behind each
fact"), the row of iteration H1 ("a command and its output for every row"), and the short
form of F-009, which omits that the monitor copy can be missing. The decisions (DEC-09; F-013)
govern. The living pages are corrected; 3.4.5 is not reissued.

## What reviewers agree on

As summarised by reviewers 1, 2, 3 and 6 before the ballot, each speaking of all seven. The ballot on version 3.4.3 bore it out: no reviewer blocked any of these nine as such. The blocks that fall under a row (the order of X1 under row 5, the acceptance rule under row 7) concern how it was applied, and are corrected.

| # | Agreed | Decisions |
|---|---|---|
| 1 | The owner's aims stand, and nobody blocks them: change that stays local; parts with their own tests and versions; work divisible into narrow tasks for several implementers; an isolated testbed; iterations that start from something working | DEC-17, DEC-45, DEC-33, DEC-26, DEC-31, DEC-32 |
| 2 | Three direct dependencies is a threshold that asks for a written reason, not a cap. The bound on edges is arithmetic; the cost of maintenance is measured, not claimed | DEC-19 |
| 3 | Three things are kept apart: a role named in the design; a part cut out when it has earned it; a task given to one implementer. Twelve implementers do not require twelve parts | DEC-20, DEC-33 |
| 4 | Streams are independent in building and running against pinned versions. A fact found in one may correct another, and a conclusion that compares two may wait for both | DEC-30 |
| 5 | Isolation is a property with tested profiles. The kernel under test is a guest's. The mechanism for host-side work is chosen by probes, the same for every candidate | DEC-26 to DEC-29 |
| 6 | Nothing shared is built before its second use. The first wave builds no generator, no shared monitor, no checker of parts and no frozen record format | DEC-20, DEC-32 |
| 7 | A task's pass is established by someone other than its implementer | DEC-33 |
| 8 | The corrections of fact from the 3.3 round, as listed in the register (where a reply can be observed; overlapping requests; the reply form of Set Device Class; the discovery race; two timeout sources; the status table as a proposal; what the audio check accepts) | DEC-09 |
| 9 | The answer to this text is one of three: go; go with a dissent recorded; block, with a concrete failure and the smallest correction. A preference for another way is not a block | — |

## Known disagreements, each with its control

Differences between reviewers that are known, are not blocks, and are not resolved by this page. Each has what was decided here and what would reopen it.

| # | Topic | Positions | Decided here | What keeps it under control |
|---|---|---|---|---|
| 1 | A further full text, or errata and a start | 1: errata and four tasks at once. 6: one more round, provided it adds nothing. 2, 3, 7, 8, 9: a self-contained text and a ballot | the owner asked for a self-contained text and a go from each reviewer | the stop rule (no further round on the whole design unless this one changes an experiment, a boundary, a rule of evidence or the isolation guarantee) and the rule against additions |
| 2 | The number of direct dependencies | from a firm cap to "only that undeclared use must fail" | DEC-19: a fourth needs a written reason; no wrapper is built to keep a count | measured each iteration: parts edited, as against only retested, after an interface change |
| 3 | When an interface is fixed | 1, 6: an interface drawn early becomes the coupling. 2, 9: a minimum must exist before implementers diverge | DEC-47: provisional, candidate, stable | a card that forces two implementers to invent one interface counts against the split (question 1 below) |
| 4 | A shared record format | 1: none yet. 2, 3, 8: a small envelope with payloads per boundary | DEC-22: an envelope only, provisional, written by K1 for what K1 needs | made stable only after three different streams have each written a trace, and through the gate of DEC-47 |
| 5 | Where a check runs | 6: inside the native tester. 2, 3, 8: so that it can also be re-evaluated later | DEC-23: inside the tester, with the raw evidence kept | a second stream that needs the same check |
| 6 | The isolation mechanism | 6: a proven tool for host-side work, the virtual machine first. 2, 8: the user-mode path too, once confined from outside. 8: a container is made of the same namespaces and is not stronger for its name | DEC-28 open; DEC-29 | the probes of X1, the same for every candidate |
| 7 | How wide the first wave is | 1: four tasks. 7: five. 8: eight. 2: nine. Here: X1, then the first iteration of each of six streams | each first iteration is on the ballot by itself (part G). Two of reviewer 1's four are already done by reading (H3; F-080 to F-085) | a go is per stream; the owner starts each iteration; a BLOCK holds only what it names |
| 8 | When defects fixed by others are sampled | 1: not in the first wave. 2, 8: a small draw early | DEC-34: before any claim beyond calibration, drawn by someone else | it gates no first iteration |
| 9 | The words of the third answer | 2, 8: "go with conditions". 3, 6, 7: "go, reservation recorded" | a condition that needs the text changed first is a BLOCK; any other is a dissent recorded | — |
| 10 | Whether upstream is shorter of findings or of review | open between reviewers | not decided | nothing in the first wave depends on it |
| 11 | How to split the first cards of K1 | 2: pin a minimal interface and run the cards in parallel. 3: drop the envelope card. 6: decide the envelope's minimum, then K1-b, then K1-c. 8: one implementer, or pinned interfaces | one example record pinned first, then K1-b, then K1-c; no envelope card | the first merge of K1's work. If the two cards prove separable, they are split at the next occasion |
| 12 | Whether the last edits need another text | 3: local edits, and only the changed passages back. 2, 6, 7, 8: errata without another ballot | the errata are applied in version 3.4.5 and listed on one page that holds only the changed passages; nobody is asked to read the text whole again | — |

## Recorded dissent

One row per dissent: the decision, the reviewer, the dissent in a sentence, the observation
that would settle it, and the iteration that could supply it. Three were given before the
ballot; the others are from the ballot on version 3.4.3 (2026-12-08). "Taken into the
correction" means the text was changed to meet the dissent; the row stays, with the
observation that would show whether the change was enough:

| Decision | Reviewer | Dissent or reservation | Settled by |
|---|---|---|---|
| DEC-22, DEC-23 | 7 | **withdrawn by reviewer 7 on 2026-12-08 as met by DEC-47.** It was: go, with a reservation on the boundary shared by observation and judging: approve a narrow experimental interface now, and require evidence from a second user before several implementers build against it as stable | DEC-47 states this; K1 and K2 supply the first user, T1 or A1 the second |
| DEC-22, DEC-23 | 6 | **withdrawn by reviewer 6 on 2026-12-08: stated by DEC-47 and by DEC-22 as reworded.** It was: the interface between observing and judging stays provisional until a second user has exercised it | DEC-47 states this; K1 and K2 supply the first user, T1 or A1 the second |
| the cards of K1; K1 and Q1 | 1 | the sketch let K1-c run beside K1-b, whose input it feeds; and Q1 and K1 both go through upstream's tester and could meet in one file | taken into the correction (K1-c after K1-b; Q1's adapter in a file of its own). The observation stays: a start of the first wave in which two implementers edit one file, or stop to agree an interface no card stated |
| DEC-12 | 2 | that the requested controller effect is in place is not always enough for success at the higher layer; other obligations of the procedure may remain | K6 meets a history in which the controller's state is right and the operation still rightly fails |
| DEC-15 | 2 | some histories have a legality the specification leaves unsettled; they should be neither "valid" nor "hostile" by default | a scenario whose legality cannot be established from the specification |
| DEC-22 | 2 | **withdrawn by reviewer 2 on 2026-12-08: met by DEC-22 as reworded, with DEC-47.** It was: three streams writing traces is a good minimum before the envelope is frozen, and not sufficient by itself | the traces read side by side, with compatibility tests (DEC-47). Taken into DEC-22's wording |
| DEC-23, DEC-13 | 2, 8 | keeping the raw evidence does not by itself make a later re-evaluation practical, and DEC-13 promises one | K2: whether its kept observations are enough to judge status, form and socket again after a contract revision. If not, the record is corrected before it is treated as stable |
| DEC-34 | 2 | a withheld control is needed for claims of generality or sensitivity, not to confirm one newly found defect | a new violation reproduced and diagnosed without such a control |
| DEC-41 | 2 | **withdrawn by reviewer 2 on 2026-12-08: met by the correction of card A1-a.** It was: files can show what the signal comparison does; they cannot show routing or freshness in a live stream | A1's live controls. Taken into the correction of card A1-a |
| DEC-29 | 6 | **withdrawn by reviewer 6 on 2026-12-08: met.** It was: the bare runner cannot pass the marker probe, because its guest's root is the host's; so the first profile is the runner inside an outer confinement, and the open question of mechanism is on K1's path | taken into the correction. The marker probe on the bare runner would confirm it |
| DEC-38 | 6 | **withdrawn by reviewer 6 on 2026-12-08: met.** It was: K1-b, K1-c and K1-d cannot run side by side; and "inside the tester" is one file of 16,801 lines | taken into the correction. The first merge of two of these cards |
| DEC-06 | 2 | **withdrawn by reviewer 2 on 2026-12-08: met by the wording on corroboration and completeness.** It was: agreement between two observation paths that can each lose a reply does not establish completeness: both can lose the same one | evidence that the boundary at which absence is claimed cannot lose the event silently under the conditions tested. Taken into the wording; it matters only when an iteration claims absence or uniqueness |
| the card of K1-b | 1 | **withdrawn by reviewer 1 on 2026-12-08: met.** It was: K1-b was allowed beside K1-a, which records the unmodified base; run together on one tree, the base is not unmodified | taken into the correction (K1-b is built into the tree only after the base is recorded). A base log that already contains the observer's call would show the correction was not enough |
| the adapter of Q1, with card K1-b | 8 | a new file for stream K's observer and a sibling program for stream Q may both need an edit to upstream's one build file for the testers (F-073), so the two can still meet there | two first cards that each claim that build file. Taken into `PLAN.md`: one integration owner edits it, or each stream builds privately until integration |
| the round itself | 1 | a further version of the whole document invites new commitments for the next round to take apart; the agreed corrections should have been issued as errata and the first tasks started | the test this row set was whether the sign-off round would change an experiment, a boundary, a rule of evidence or the isolation guarantee. It did (the order of X1, the cards of K1, what a monitor record shows), and reviewer 1 answered it with a go. From here only the changed decisions are rechecked; no further round on the whole text is held |

## Changes after the sign-off

One dated entry per change: the decision, its reason, what it replaces, who was asked. The
living pages are brought into line with it. Version 3.4.5 is not reissued.

| date | change | reason | replaces | asked |
|---|---|---|---|---|
| 2026-12-08 | **Agility is a constant consideration, not a requirement.** Prefer the arrangement that can be changed in one place; before adding something others will lean on, ask what would have to change if it were wrong. Nothing checks it and no extra work is done for it. It stands in `BRIEF.md`, so that it is in view whenever the work is picked up | the operator does not want every move restricted by it, and does not want a structure that falls over when one part changes | the proposal in `LATER.md` 1.1 to make it a numbered decision | the operator |
| 2026-12-08 | **A change to the design is one entry in this table.** The long text is the signed statement and is consulted; it is not reissued | the last three rounds found about thirty-five places where a sentence of the long text had not followed a corrected decision | new versions of the whole text | the operator |
| 2026-12-08 | **The survey of other people's fixes is kept for later,** until the technique and the tools exist | what is known to bear fruit is the approach that found this project's own defects; that is where to start | nothing; it was a proposal (`LATER.md` 1.2) | the operator |
| 2026-12-08 | **The pages of the design rounds are put away** in `archive/`, each name ending in the time it was put away. In reach are `BRIEF.md`, `TASKS.md`, this page, `PLAN.md`, `COMPONENTS.md`, `FACTS.md`, `REGISTER.md`, `LATER.md` and `contracts/` | few pages in reach, so that picking the work up again means reading little; the signed text holds everything the archived pages said | `design/part-1` to `part-4` | the operator |
| 2026-12-08 | **The first wave is cut into tasks by sprint** in `TASKS.md`, toward a first prototype: one command, one fault, end to end (iterations X1, K1, K2), with the other first iterations beside it. No dates | the sketch of cards in the signed text was not yet something that can be given out | the sketch of first cards in `PLAN.md`, which stays as the outline | the operator |
| 2026-12-08 | **The prototype runs by emulation inside the disposable environment the sub-project is written in, and the isolation of that first profile is sized for it.** The host that is protected is what lies outside the environment: the operator's machines, the repository the environment can push to, the network. The profile: upstream's runner started as a user without privilege, so that its guest reads only what that user can read; the guest without a network; the environment's files shared read-only. It is qualified by five probes (a marker the runner's user cannot read; a write through the share; a listener the guest must not reach; a result without the run's marker; a child left behind), each with a positive control, judged from outside the guest. The full table of routes in `COMPONENTS.md` applies when a profile is first run on a machine that holds something of the operator's: hardware virtualisation on a real machine, or real hardware. The probe convention, the judge and "a profile is a directory with a version" are built so that such a profile only adds to them | the operator: with emulation in an environment that is thrown away and holds no device, the heavy boundary is more than the first development needs, and the way to hardware must stay open without a rework. Six reviewers, reading the measurement: a disposable environment is not by that alone a qualified one, and this one holds a checkout and what lets it push. So the boundary is made small, and is still tested | for this profile: "inside an outer confinement" of DEC-29, the order of DEC-37 as far as it speaks of a separate disposable environment for the positive controls, and the routes of the full table marked in `TASKS.md` as owed by a later profile. DEC-26 and DEC-27 stand: nothing undeclared is reached, and isolation is shown by probes | the operator. Put to the reviewers with the second version of `TASKS.md` |
| 2026-12-08 | **The first profile is one launch for everything the suite runs, and it has a sixth probe, for the means to publish.** The launch: a user without privilege; an environment made afresh; no descriptor beyond the standard three; a network namespace of its own with no route to anything; one writable output directory. Two modes: with a guest, and direct for programs that need none. The sixth probe uses stand-ins delivered the way the real means are, and neither the launched process nor the guest may be able to use them. The programs that need no guest get no profile of their own and do not run before the direct mode is qualified | all seven reviewers, rechecking the entry above: a disposable environment can be thrown away, but the authority it holds outlives it. Read from the environment's configuration the same day: that authority is not a file but inherited variables and a proxy on the loopback address, so a file's permissions and a guest without a network do not keep it from a program running beside the guest | in the entry above: "qualified by five probes", and the runner alone as what is launched without privilege | the reviewers; the operator |
| 2026-12-08 | **Three properties are added to that launch:** it makes its three standard descriptors itself (input from the null device, output into its output directory); it has a process namespace and `/proc` of its own; it has temporary directories of its own. And one rule: whoever collects its output follows no link there and runs nothing from it | reviewers 1, 6 and 8, on the entry above: an inherited standard descriptor can be a connected socket, and upstream's runner hands its own input and output to the guest's console; the files shared with a guest include the environment's `/proc`, where the processes that hold the real variables can be read; a user without privilege can still write to shared temporary directories | in the entry above: "no descriptor beyond the standard three" as the whole of the descriptor rule | reviewers 1, 6, 8 |
| 2026-12-08 | **The task plan in its fourth version, with the launch `emu-1` and its six probes, is confirmed by all seven reviewers.** No further review of the plan; what they see next is the record of the qualification | each confirmed the points they had raised; four had answered go on the third version, three on the fourth | nothing | the reviewers. (One correction of theirs to a findings page, kept here since those pages are not edited: reviewer 6's own trial of the launch was not the first thing run to check the plan; the run of the seed case on the pinned kernel came earlier and settled a point) |
| 2026-12-09 | **This sub-project's identifiers take forms that nothing else in the repository uses:** decisions `DEC-nn` (were D1 to D48, a fifth "D" family beside four of the main project's); open items `DEC-On`; the plan's open questions `OQ-nn` (were Q1 to Q18, which also named stream Q's iterations); tasks `TK-` plus letter and two digits (were X-02 and so on, next to the main project's X-2 and T-1); test boundaries `BD1` to `BD4` (were D1 to D4). Iterations keep their names, which are the vocabulary of the signed text. One pass over the living pages; the signed text and the review pages keep their names, and `BRIEF.md` lists the equivalences | the main maintainer counted the collisions and has seen this kind of confusion three times; the operator wants no such mess, because cleaning it up later costs more than the work | the old forms in the living pages | the operator; proposed by the main maintainer |
| 2026-12-08 | **A measurement may be made ahead of the tasks, and this is all it may do:** run upstream's unmodified tools and cases the project already has on record, in the disposable environment, on the operator's word; judge nothing; state its limits; leave a record. It is not a run of the suite and qualifies nothing | one such measurement was made on 2026-12-08, and without a rule the next one would stretch what "not a run of the suite" covers | nothing | the operator; proposed by reviewer 6 |
| 2026-12-08 | **The outside sample of other people's fixes has been drawn by the main maintainer** (forty of the fix commits since v7.2, by a stated seed, in the main project's results). This sub-project does not read it: it is the source of the blind control of DEC-34, and a fix read here is spent as one | DEC-34: a control beyond calibration is chosen by someone else and stays unread until the cases are frozen | nothing | the main maintainer drew it; the operator passed it on |
| 2026-12-08 | **A kernel is an input of a run,** named in a file of pinned revisions and handed to a profile as a parameter; several kernel versions are several lines of that file | the suite will be run on more than one kernel version, and that must not change any part | nothing | the operator |

## Two questions to every reviewer, beside the ballot

1. Name any two pieces of work that the plan calls independent and that would, in
   practice, force their implementers to agree an unsettled interface or to edit the same
   part.
2. Does the design let many narrowly scoped, separately testable tasks be given to
   separate implementers without frequent coordinated changes across unrelated parts? If
   not, what is the smallest correction?
