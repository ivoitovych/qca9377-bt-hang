# Plan: independent streams, built in iterations

The defect-discovery suite is not built in one piece. It is built as several independent
streams, each a small tree of components (`COMPONENTS.md`), each advanced by iterations
that start from something that already works. This page is the plan. It replaces the
one-piece pilot of the architecture documents and, since 2026-12-07, the single sequence
of steps this page held before; the architecture itself
(now in `archive/`) is otherwise unchanged. The self-contained
statement of design and plan together is version 3.4.5 in `reviews/`
(`2026-12-08T0051Z-defect-discovery-architecture-v3.4.5-final-with-errata.md`), signed off
by all seven reviewers on 2026-12-08. The first wave is cut into tasks in `TASKS.md`.

Why: `reviews/2026-12-06T1734Z-defect-discovery-outside-research-and-incremental-process-findings-and-checks.md`.

Nothing below has been run by the suite, because no part of the suite exists. The seeds named in each stream exist. Those the project built have run, as its records say; the sound server's tests are read and not run here, and a seed that has only been read counts as working after its first run in a qualified profile, not before; iterations H0 and H1 (reading, and the evidence script) are done.

**Corrected 2026-12-07** after seven reviews of version 3.3 of the review document
(`reviews/2026-12-07T0755Z-defect-discovery-architecture-v3.3-reviews-findings-and-checks.md`): where replies are observed (K1); what is judged by a proposed table (K2);
the discovery race is not a Stop Discovery history (H3, K6); a testbed iteration before
anything runs (X1); what "independent" and "works" mean; a fifth ending.

**What the design is.** A developed proposal that has been reviewed as text and can be
revised. No part of it is empirically established: the iterations below are where that would
begin. "No further structural objection from reviewers" is a statement about review, not
about the stack.

## Rules

**Of an iteration.**

1. **A stream starts from working behaviour.** For most streams a seed exists today: an
   upstream tester, a hand-written case of this project, an emulation built for one
   defect. A seed is typically *occasional*: built for one purpose, with no stated
   interface, no account of what it did not test, and not re-run on new trees. **Seeds are
   history, not iterations of the suite:** nothing is run by this sub-project before
   the profile it runs in has passed the probes of iteration X1. (X1's own probes run
   earlier, against stand-ins, in a disposable environment that shares nothing with the
   host: see the cards below.)
2. **Each iteration adds one strengthening and ends with something that works.** "Works"
   is required at the accepted end of an iteration, with the previous working revision
   kept; work in between may be broken. A new component starts with its smallest
   executable form and one test.
3. **What "systematic" adds to a seed, in the order it is usually added:** a stated
   interface and its own tests; witnesses, so that a pass means something; a declared
   domain that is enumerated within a bound; an account of what was reached, exposed and
   evaluated; re-runs on new revisions. A seed with none of these can still find a defect,
   and several did. It cannot say what it did not look at.
4. **One open question per iteration:** the one whose answer would change the most of what
   follows in that stream. An iteration found to hold two is split.
5. **Written and dated before the run:** the prediction, what counts as acceptance, and the
   condition under which something is dropped or narrowed. A prediction that cannot fail
   is not one.
6. **Five possible endings:** advance; repair the experiment; narrow the abstraction; prefer
   the simpler method; or *could not be made trustworthy within the declared allowance: no
   conclusion about the target, and this approach is suspended or replaced.* A broken
   fixture or a dead observer is "repair"; repair that outruns its allowance is the fifth
   ending, and counts as evidence about the practicality of the approach.
7. **No general machinery ahead of its second use; the minimum interface for independent
   work when it is needed.** The first case of anything is hand-written inside its own
   stream. What two pieces of work need to agree on in order to proceed apart is agreed
   first and kept as small as it can be; general implementation behind it is extracted
   when repeated use justifies it. That includes the component machinery itself
   (`COMPONENTS.md`): no checker, manifest or directory is made before something needs it.
8. **Something stands alone at the end:** a native test in upstream's form, a static rule,
   an emulator hook, a corrected contract clause, a reproducer, or a negative result
   written down.
9. **The design changes only through the registers.** A new fact enters `FACTS.md` at its
   grade; an answered question is closed under "Open questions" with the iteration that
   answered it; only then is the design, a contract or an interface edited, and the edit
   names the entry.
10. **What the code does today is never the judge.** And a table that is only our reading
    is not one either: a result against it is "agrees" or "disagrees with the proposed
    mapping", not "passed" or "violated".
11. **A violation present on the base and on the changed tree is still a result.** The
    difference between them identifies a regression or a fix; it does not erase what both
    show.
12. **Review follows results.** A finished iteration's record and data go to two outside
    reviewers.

**Of streams.**

13. **Streams are independent in this sense:** each can build, run and check its parts
    against pinned versions without an unfinished part of another stream. Two things do
    need coordination and say so where they occur: a conclusion that compares streams or
    attributes a result to a historical defect, and a change to something shared.
14. **Streams share little, and say what.** The vocabulary of properties, the fact register
    and the table of known defects. The record envelope is not among them to begin with:
    it is private to stream K, and becomes shared when a second stream writes a trace. Checks ("monitors") are
    *not* shared until a second stream needs the same check (`COMPONENTS.md`).
15. **A stream may stop** without breaking another stream's working parts. It may leave a
    comparative question unanswered.
16. **Every run names the testbed it ran in** and the exact revisions of everything it
    used, including the contract it was judged by.

**Cost comparisons** record shared investigation time once and each method's time apart.
Whichever of two methods is written second has learned from the first, so the order is
reversed on the next comparable procedure before any general claim; one pair is an
observation.

**The record of an iteration** is one page: the question, and which open question it
closes; what is known (rows of the fact register); the rival answers; the experiment
(component versions, fixture, revisions, what is injected and where, what is observed and
by what); prediction, acceptance and stop condition; then the result (data, which ending,
what was left standing, hours), and what the result does not show.

## Work packages: how an iteration is split so that several can work at once

An iteration answers one question. The work in it is cut into **work packages**, each small
enough to hand to one implementer and to check without discussion. This is what makes the
streams, and the work inside a stream, parallel in practice.

**One package is one card:**

| field | content |
|---|---|
| id, iteration | for example K1-b |
| goal | one sentence, naming the one thing that exists afterwards |
| inputs | exact revisions of everything it builds on; the facts it may rely on, by id |
| may touch | the files it may change, **by name**; everything else is read-only to it, and a change found outside it fails the package. New code goes into new files with a small call from the existing one. "Inside the tester" is not a file list: upstream's management tester is one source file of 16,801 lines (F-072), and every card that names it whole overlaps every other |
| interface | what it must offer, or which existing interface it must meet |
| acceptance | criteria that **exist before the work starts** and are **checked by someone other than the implementer, outside the implementer's reach**: a pass reported by the one who did the work is not a pass. *For a package that creates or changes executable behaviour:* a test that fails before and passes after, runs inside the testbed and is read whole. *For a package that reads, measures, reproduces or qualifies* (K1-a, H2, X1-c, T1): that the stated procedure was followed and the evidence supports the conclusion, whatever the conclusion is. "It cannot be qualified" and "it does not reproduce" are acceptable results, and nobody is to manufacture a failure in order to turn it green |
| out of scope | what it must not do, however convenient |
| stop | the condition under which it returns the question instead of an answer |
| size | about a day; a card that grows past that is split |

**What is never handed out as a package:** what a clause requires, with what authority, and
how a result is judged. Those are the suite's judgements; they are decided by its owner
with outside review, and a package receives them as inputs. A package builds an observer;
it does not decide what the observation means.

**An implementer's own edits are not a run.** The isolation guarantee is about what a run
of the suite may reach. An implementer changes source in a workspace given for the task,
sees only what the card declares (DEC-46), and hands the change over. Outside the
qualification payloads of X1 (its probes and a fixture program, against stand-ins),
nothing an implementer starts runs outside a qualified profile.

**Two packages may run at once** when neither's "may touch" overlaps the other's and neither
needs the other's unfinished output. A build file that several streams would have to edit
counts as such an overlap: upstream declares the management tester's sources and the tester
programs in one file (F-073), so a new file for stream K's observer and a sibling program
for stream Q would both touch it. One integration owner makes those edits, or each stream
builds privately until integration. Where two packages would each have to invent the same
interface, that interface gets one decision and one owner first: the minimum needed for
them to work apart, no more (`COMPONENTS.md`, on how stable an interface must be). The
first wave is parallel across streams, where almost nothing is shared: X1, then K1, T1,
A1, H2, S1 and Q1 side by side. Work that only reads (H2, the pattern of S1, the cards
marked "any") does not wait for X1; nothing that runs starts before the profile it runs in
has passed. A package that needs something not yet built takes it as a pinned stub, with
the stub's limits written on the card.

**No card for the record envelope.** In the sketch as first written a card K1-d defined the
envelope beside K1-b, and each needed the other's unfinished output; K1-c was listed beside
K1-b although it feeds K1-b's input. Now K1-b defines the smallest record it needs from one
pinned example, K1-c follows it, and an envelope is cut out when a second stream writes a
trace. Stream Q's adapter is a file or program of its own, so that K1 and Q1 do not meet in
the tester's source.

**The first cards, as a sketch** (none is started; X1 and K1 need the operator's word):

| card | goal | acceptance | may run beside |
|---|---|---|---|
| X1-a | the probes as programs, one per route of the isolation table, each trying a real leak against a disposable stand-in. One convention for all of them, fixed on this card: exit status and one line of result. The probes that exhaust memory, disk or processes are written to run only under limits | each probe is shown to report "leaked" where the candidate boundary is absent, **in a disposable environment that shares nothing with the host** (for example a virtual machine with its own disk image and no shared directory), never on the host itself | X1-b |
| X1-b | a launch profile: upstream's virtual-machine runner with coverage off, **inside an outer confinement**, started without privilege. The bare runner shares the host's root with its guest (F-069), so it is known in advance to fail the marker probe; which outer confinement is the open question of mechanism (DEC-28) | the profile starts, runs a fixture program that does nothing but write to the declared result directory, and that directory is written. No Bluetooth tester runs yet | X1-a |
| X1-c | the probes run inside the profile and judged from outside. Only after every probe is caught: one existing tester case in it, as the functional control | every probe caught; a clean control does not trip; then the tester case passes. "This candidate cannot be qualified" and "nothing was measured" are acceptable results of the card | after X1-a, X1-b |
| X1-d | the transport rig's launch profile (its guest, with the emulator inside it, F-118), qualified by the probes of X1-a in the same order as X1-b and X1-c. A card of its own, so that stream T does not wait behind the profile of streams K and Q (DEC-36) | as X1-b and X1-c, for this profile; the functional control is a transport case, named when the card is written out | X1-b, X1-c; after X1-a |
| K1-a | the unmodified management tester run in the profile on the pinned kernel; its failures recorded as the base | the tester's own output is kept whole; the list of failing cases is reproducible on a second run | A1-a, and the first cards of the other streams |
| K1-b | a reader of the monitor channel, in a new file with a small call from the tester, recording each management reply with its socket cookie in a record of its own. Before it starts, the operator pins **one example record** (the envelope fields and the management payload this iteration needs), which is the whole interface. An input for this card: a socket cannot ask for its cookie; it is read from the monitor's record of the socket's opening, which is replayed to a monitor when it opens (F-014). A second input: the client library's debug output already logs each reply it receives, with its form and status, before matching it to a request (F-015), which gives a count of receipts at the requesting socket with no new code. The tester passes that log on only in its debug mode, so the iteration's record says that the mode was on and keeps the output; it is one more observation path, not a lossless one | on the existing silent-controller case the record shows the reply's form, status and cookie; with the reader's capture cut short, no result claims a complete record | after K1-a has recorded the base on the unmodified tree. Its code may be written meanwhile, in its own file; it is not built into the tree that gives the base |
| K1-c | the observer's sensitivity to a doubled reply: one labelled duplicate record fed in at the observer's input, with the point of insertion recorded. This shows that the observer notices a duplicate at that input and claims nothing about the kernel. A kernel that really emits two (a test hook or a mutant) is built only by an iteration that claims to detect that; a doubled controller answer is not one | the record shows two replies for one request, marked as inserted | **after K1-b:** it feeds the reader's input, which does not exist before |
| T1-a | **done by reading, 2026-12-07 (F-118):** both ends of the transport emulation's link run inside its guest, and there is no host end. What remains is the guard of the isolation table: the emulator does not attach where the fixture's marker is absent | — | — |
| A1-a | the inputs for the audio check. Muted, and unrelated nonzero content: files with their checksums. Wrong device, and stale content, cannot be shown by a file (two copies of one recording have one checksum, whatever their labels say): each is a **fixture record** that holds which receiver recorded it, established apart from the label, and an expected signal specific to the run or phase, together with the recorded samples | for the two files: each is what it says, by a check that does not use the audio stack. For the two fixture records: receiver and phase are shown by evidence that is not the label | the files: any. The fixture records need a qualified audio profile |

## The streams and their iterations

Identifiers of the earlier step plan are given in brackets where an iteration continues one.

**Iteration X1: the testbed** (before any stream runs code; see `COMPONENTS.md`, isolation)

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| X1 | the main project's isolating instrument, and upstream's runner as read (F-069: root shared read-only, a coverage directory shared writable, the user-mode guest a host process) | a set of probes that *do* leak, each aimed at a disposable stand-in, each of which must be caught, checked from outside the testbed: a write to a system path; a file created and removed; an inherited writable descriptor; an inherited connected socket; a host daemon's socket, by path and abstract; a device node; a signal to a host process; the runner's writable share; a declared network; a child that outlives the run; a host-only marker that must be unreadable. Only after every probe is caught: one existing small tester run inside the profile | can an existing test run correctly while undeclared host resources stay out of reach, without privilege and without loosening the host's security settings? | a versioned testbed profile with its own tests; the list of what it protects, what it detects and what it does neither for | it cannot be built on the machine at hand (unprivileged namespaces are restricted on some distributions): the boundary becomes a virtual machine around the whole run. Never an unisolated run |

**Changed 2026-12-08** (`DECISIONS.md`, "Changes after the sign-off"): the first profile is
emulation inside a disposable environment, with six probes and no outer confinement;
`TASKS.md` has it. What follows describes the fuller case, which a profile on a real machine
still owes.

X1 does not build a general sandbox. It qualifies **the launch profile the next running
iteration will use**, and each further profile when a stream first needs it. The first
profile is upstream's virtual-machine runner with coverage off: there the guest boundary
already protects the host's files against writes (F-069). It does not stop the guest
*reading* the host's files: the guest's root is the host's root. So the bare runner is
known in advance to fail the host-only marker probe, and the first profile to qualify is
that runner inside an outer confinement; the open question of mechanism (DEC-28) is therefore
on K1's path. (The disposable environment in which the probes are first shown to work is
itself a candidate for that confinement.) **The order inside X1:** the probes are shown to work in a disposable
environment that shares nothing with the host; the profile is shown to start, with a
fixture program; the probes run inside the profile and are judged from outside; only then
does a Bluetooth tester run in it. The qualification never runs a workload in a profile
that has not passed. The user-mode runner is not used until it
is confined from outside, because there the guest is a host process.

**No stream has priority over another.** Most discussion has been about stream K, because
its questions are the subtle ones. Stream T is the only one whose seed has already found
defects, so it is where "what does systematic use add to occasional use?" can be asked
most directly; it is not to wait behind K.

**Stream H: what is known** (base; no code beyond scripts)

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| H0 | the facts read at pinned revisions (**done**) [0a] | — | — | `FACTS.md` | — |
| H1 | H0 | evidence that fits each row's grade: a command and its output for every row read in a repository, a saved source for what others published, a pointer for what is only in the main project's records (**done** in the working copy; writing the commands found one wrong count) | are the facts re-derivable by someone else? | the evidence script | — |
| H2 | the project's issue register | the table of known defects: for each, the fewest operations, injected faults and actors it needs, whether it depends on scheduling, which layers; the boundary that could show it, with its qualification (emulated controller; several machines; transport emulation; the real device only); **how it was actually found** (in use; by an emulation; by reading) [0b] | what do the known defects imply for each stream's bound, and which instrument found what? | the defect table; provisional bounds, to be checked against defects found by others | read as a distribution, not by majority: a third of the defects needing one interruption is a reason to do single interruptions; many needing scheduling is a reason for the several-processor work, not for stream Q |
| H3 | — | **closed by reading, 2026-12-07** (F-068): the discovery race is not a history of the Stop Discovery contract; it arises when a discovery ends on its own through the kernel's scan timeout. Its contract ("a discovery that ends on its own") is to be written when stream K reaches discovery [0c] | — | the contract's draft 5 | — |
| H4 | the academic fuzzer's published artefact | a bounded look, hours not days: what it can already do at the management interface, if anything | would any planned part duplicate it? | a row or two in `FACTS.md` | — |

**Stream K: the management interface on an emulated controller**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| K0 | (history) upstream's management tester, with the project's hand-written cases in it: a controller that never answers a class-of-device write (fails on the base with "Authentication Failed", passes with the one-line fix; the other 526 cases unchanged), and the discovery-race tests | — | — | — | — |
| K1 | X1; K0's silent-controller case | first the **unmodified** tester on the same kernel in the testbed, its failures recorded as the base (the tester's output is read, not the runner's exit status). Then an observer on the **monitor channel** (F-009) around that one case, and the observer shown one **management** reply twice [1]: a labelled duplicate fed in at its input, which tests the observer and claims nothing about the kernel. (A controller answer sent twice is not a doubled management reply. A kernel that really emits two, by a test hook or a mutant, is built only when an iteration claims to detect that) | for one request, which of these does the observer establish, and for which socket (the cookie): *emitted by the kernel*; *received by the requesting socket*; *delivered to its callback*? Recorded on the way, not as further questions: the reply's form and its status; how many matching replies were captured, which is evidence of each emission and not of there having been no other (F-013); that the monitor's copy does not show receipt (F-012) and that a Timeout seen only in a callback may be the library's own (F-011); which of the two kernel timeout paths ran, **only where an observation tells them apart** (F-028), and otherwise just "the kernel reported this status while the controller was silent" | the observer, inside the existing tester; `FACTS.md` rows raised from read to observed; the first record in the envelope format | the monitor channel cannot be read in the guest beside the tester: the observer moves to the requesting socket's receive, and "emitted" is no longer claimed |
| K2 | K1 | around the same case, **three results reported apart**: (a) a kernel timeout is witnessed; (b) the status *agrees or disagrees with the proposed mapping* (the table is ours until the maintainers agree to a row; `contracts/README.md`); (c) the reply's form against the documented one, which is expected to differ on the base **and** on the tree with the status fix (F-027, `REGISTER.md` DD-0001). One healthy run. One mutant chosen on purpose: Timeout changed to Failed, which the table accepts and the existing exact-status case rejects [2] | does reporting the three apart say anything the existing hand-written case does not, and can each be trusted without a person reading the log? | the status table as a file with its marks; the three checks, inside the tester | a person is still needed to tell a target failure from a failed injection: the witnesses are repaired before any second procedure |
| K3a | K2 | "command lost" against "answer lost" on the same fixture: the class-of-device write dropped before execution, then executed with its answer withheld; the controller's class read back from the emulator, through a small accessor added in the private copy, since the emulator has no query for it (F-071) [3] | the hooks' behaviour is known (F-061), so the question is the host's: after an answer is lost and the controller *has* changed, does what the host reports stay true? | the clause for "answer lost" observed or corrected, on the simplest command that has one | — |
| K3b | K3a, and only if a later case needs it | an answer kept and sent later | can that be done without stalling the emulator (F-062)? | a small proposal to upstream's emulator, or the finding that none is needed | it needs an emulator change: proposed upstream on its own; nothing else waits for it |
| K4 | K3a | an ending in place of a silence: power-off with a request pending (a broken and a fixed tree exist). The rival exists already as a data field of the tester (`force_power_off`, F-008), so this is a row against a row plus what K1 and K2 added [4] | does the shape of K2 hold for an ending, and what does each further situation cost? | the checks reused or not; a paired cost observation | the richer case verifies nothing the existing data field does not, at higher cost: extraction stops; K2 to K4 remain ordinary tests |
| K5 | K4 | a procedure of another completion form, **chosen by someone other than the author of the suite** from a written catalogue of the completion forms the management interface really has (not a form borrowed from the controller's protocol) [5] | does anything shared survive? Counted: new shared lines, new per-procedure lines, new *control flow* inside data (a declarative condition such as "only if powered" is not control flow; a callback, a loop or a branch on hidden state is) | the count, recorded first for the unchanged mechanism and then after any adaptation | the procedure needs its own control flow in the data: the row format is frozen and further procedures get hand-written tests on the shared observer |
| K6 | K5 | Stop Discovery with its contract; control: another author's fix of 2026-11-02 (F-024). The discovery race is **not** a control here (H3) | does the full contract judge anything that the shared checks and the row do not? | the contract at a pinned revision; cases | it judges nothing more: the full contract is kept as documentation and no further full contract is written without a case that needs one |

**Stream T: the USB transport**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| T0 | (history) the project's emulation of 2026-11-13: the real transport driver in a virtual machine, bound over usbip to an emulated controller that stops answering at a chosen resume. In two days it found four defects (three in the transport driver, one in the management interface) and reproduced a fifth with a deliberately widened window. It was built to explain one failure of one laptop, and was not run again as a suite | — | — | — | — |
| T1 | X1; T0 | the same scenarios made re-runnable on a current tree, **with both ends of the usbip link inside the testbed** (F-118: as recorded they already are, inside the guest; the guard is that the emulator does not attach outside its fixture), a base run, and a statement of what the emulated device can and cannot do | does it still reproduce what it reproduced, on which trees, without touching the host's USB stack? | the rig at its first version, with its own tests | both ends cannot be confined: the stream waits; it does not run with an end on the host. It cannot be made to run unattended: a reproducible assisted run is kept as it is |
| T2 | T1 | witnesses of exposure (the transfer really was pending; the resume really failed) and the named perturbations it supports | which of the transport defects were reached at their causal condition, and which only at their symptom? | the transport cases with their witnesses | — |
| T3 | T2 | enumeration within a bound: each perturbation at each recorded transfer of suspend and resume | what does systematic enumeration verify that the occasional scenarios did not, and at what cost? | situations verified, by kind; any violation | nothing further is *verified* (not: nothing new is *found*) at a cost above the hand-written scenarios: the bound and the result are published as they are |

**Stream A: audio through the whole stack**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| A0 | (history, read not run) the sound server's seven tests in its streaming test file: six assert that something nonzero was recorded at the receiving machine (F-083); the daemon-restart test checks that the sound server and session manager end cleanly and nothing about audio (F-081); the LE Audio switch test makes one switch because the switch back "does not complete" (F-084) [A1] | — | — | — | — |
| A1 | X1; A0 | one existing streaming test run four ways: muted; routed to the wrong device; with an unrelated nonzero signal at the receiver; with stale content. The last two are expected to pass the existing check (F-083). A healthy run with the expected signal is the positive control. What the sample check distinguishes (which files can show) and what the live fixture established (which receiver; which phase) are reported apart [A2] | what does the existing check establish, and can a check that knows its signal tell the four apart? | a signal check with its negative controls | the existing check passes where it should not: first judged against what that test claims to check; reported to its project only if it claims more than it does |
| A2 | A1 | a stream running *before* the daemon restart, and a stated rule for what may be done to reconnect; then a signal check after it [A3] | does audio return after a daemon restart, under that rule? | a change to an existing test, or a new one beside it | whether return is owed at all is not documented: the result is recorded against the stated rule, as an observation |
| A3 | A1 (not A2) | the ordinary story with nothing injected: music; an application opens the microphone and the headset changes to its voice profile; the application closes it; music must return. Automatic switching left **on** (the existing switch test turns it off). The policy's switch and restore delays pinned (F-082) and counted in the budget; a different tone per phase [A4] | does the story pass undisturbed? | one new functional test | the receiving side cannot be observed without a new peer: recorded as missing infrastructure; the story waits |
| — | A3 | (a first disturbance of the story is designed only when A3 stands) | — | — | — |

**Stream Q: sequences against a reference model**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| Q0 | (history) upstream's single-advertising-set test and the project's test for the hidden-instance defect: two fixed sequences, hand-written | — | — | — | — |
| Q1 | X1; Q0 | a mathematical set as the model; generated sequences of add, remove and list with sparse identifiers and re-adding; an existing property-testing tool; **a small adapter of this stream's own, in a file or program of its own** (it does not edit the tester's source, where stream K works). The tester registers its cases inside its own `main()` (F-072), so the adapter is more likely a sibling program built on upstream's shared tester and emulator code than a driver of the existing executable; which form works is part of Q1; the known defect and two mutants as controls [6] | does the model detect its controls and reduce them to sequences short enough to keep as native tests, compared with hand-written sequence tests of the same commands? | the model; reduced sequences exported as native tests | it detects neither the control nor a mutant: recorded, and not repeated for other families without a reason |

**Stream S: static search for siblings**

| it. | starts from | adds | question | leaves | narrow or stop if |
|---|---|---|---|---|---|
| S0 | two occasional finds: the project's search for device ids missing from the transport driver's table (the kind of omission behind the founding hang), and an outside reviewer's reading that found a negative error number passed as a status byte | — | — | — | — |
| S1 | S0 | one written pattern, run over the whole management source: an internal error number reaching a place that expects a protocol status. Its positive control is the known reversed-domain defect; legitimate uses are named beforehand as negatives | how many siblings has one known defect, and how many of the hits are deliberate? | the rule, the hits, each read | the rule misses its own positive control: the rule is wrong, not the code clean |

A stream that runs code starts when the profile it runs in is qualified. X1 qualifies the first one (one guest, for streams K and Q); the transport rig and the audio environment each have theirs qualified when first used. None needs an unfinished part of another. H2 informs
the bounds of K, T and Q; a stream may run against a provisional bound, and needs H2 only
to claim that its bound fits the known defects. Perturbations within K2 to K6 are finite:
none (the healthy control); refusal with each status the command may carry; command lost;
answer lost; power-off at each recorded checkpoint; one spontaneous legal event at each
recorded checkpoint. Properties checked there: safety reports; terminal outcome including
shape; truthful success against the emulator; liveness only where a deadline is
established, otherwise an observation budget and the recovery probe; correlation with two
sockets, by cookie; recovery with its probe. Not in these iterations: rollback, the
consistency relation, containment, authorisation, the data plane; a finding that belongs
to none of the checked properties is recorded as such, not forced into one.

**Each self-test of the suite is required before the capability it guards is relied on,**
not all of them in K1. Added to the list by the reviewers of version 3.3: a reply attributed
to the wrong socket is noticed; a truncated or overflowed capture is not taken for a
complete one; a record lost without notice does not yield a claim of absence; a run is
never silently judged against another revision of its contract (a deliberate
re-evaluation is allowed, and recorded as a new one); a detector that was not active earns
no claim; a result from the wrong fixture that looks plausible is rejected; the time at
which a held answer was released is not taken for the time at which the target decided.

## Controls, the rival, and what a control may claim

| control | used in | why |
|---|---|---|
| `BT-21` (a kernel timeout error reported as "Authentication Failed"; on the synchronous path the controller's own timeout statuses too, F-029) | K1, K2 | the status table, which is *proposed*: a control for the observer and for telling results apart, not yet for a verdict of "violated". A hand-written tester case exists and is the rival. Its fix is the project's own candidate, not upstream |
| `BT-8` (commands pending at power-off answered "success" with an empty payload): broken and fixed revision | K4 | P2 shape, P3. Its fix is the project's own patch, in mainline |
| `BT-9` (a discovery that ends on its own stays marked as running when an "inquiry complete" arrives between the scan-disable of the kernel's scan timeout and its answer; F-068) | not in K6; with the contract for a discovery that ends on its own, when written | truthful state and the recovery probe; no deadline is established, so not liveness. **Its fix is another author's; the native upstream test for it is the project's**, and is the comparator for any generated case of that kind |
| an upstream fix by another author (2026-11-02: discovery stuck after a failed Stop Discovery), and the 2020 fix for a disallowed inquiry cancel | K6 | **external calibration controls**, the first being the main control of the Stop Discovery contract. Both were read while the contract was written, so neither is blind |
| two further upstream fixes by other authors (2026: pending state of advertising instances added without controller traffic; pending mesh work on cancel) | Q1 and later | candidates, noted and **not studied**, so that they can still serve |
| the transport defects found by the project's emulation, on trees before and after their fix candidates | T1 to T3 | the project's own; calibration only |
| **a blind control:** an upstream fix in these procedures | before any claim of sensitivity | **required for any claim beyond calibration.** Protocol: eligibility is written down before selection (the boundary, broken and fixed revisions obtainable, enough public information to run it, not used in designing a contract or case); someone other than the author of the suite draws by a stated rule; it is revealed after the cases are frozen; every change after the reveal is recorded; a draw that cannot be supported is recorded, not silently replaced. One such control shows transfer for one example, not a rate. Not yet chosen |
| a healthy case and, where the iteration is about ordering, a permitted awkward one | every iteration that judges a procedure | the checks under test come out as predicted for a healthy run. This is a control of the checks, not a verdict of conformance on the stack |
| seeded mutations, each naming the one check it should change, the predicted result of that check, and what proves the mutated path ran. K2: Timeout changed to Failed (table below). K4: a dropped terminal reply; the check it names is the count of replies seen by both observers (the monitor and the requesting socket), predicted to go from one to zero. That count is an observation that changes, whatever verdict a missing reply gets while no deadline is established. With later iterations: a doubled terminal reply emitted by the kernel; success while this discovery's scan still runs (K6) | K2, K4, K6 | a mutation counts as detected only by **the check it names**, when that check's own result changes as predicted with the mutated path witnessed. A failure of another check, an inconclusive result or a failed set-up does not count. A mutation that prevents the set-up rightly gives *not reached*: that is a passed self-test of the harness, not a caught mutant. No mutation score is computed |

**What K2's mutant is expected to show** (predicted from reading the source; not observed):

| check | tree with the status fix | the same with Timeout changed to Failed |
|---|---|---|
| status as observed | Timeout | Failed |
| the existing exact-status case | passes | **fails** |
| the proposed table B | agrees | agrees |
| the reply's form against the documentation | differs | differs |

The displayed verdict of the run is *fail* on both trees, because of the form. That says
nothing about the mutant. Only the exact-status check changes, and only that counts as
detecting it; a run in which the status was not observed leaves the comparison
inconclusive. What the comparison is for is to show where the hand-written case is
stronger than the proposed table.

**The rival** is a native test written by hand, not a detector sweep: a sweep cannot catch
a wrong status or a missing event. In K2 and in K4 the rival already exists. It is given the **same observation capability** (replies as emitted, the timeout's
source), or an apparent advantage of the row would be the observer's. The cost of building
that capability is counted apart from the cost of adding cases.

**What a control may claim.** Three claims are kept apart: the scenario detected a real
violation; it reproduced the old symptom; it reached the old **causal condition**. Only the
third is "rediscovered". Testing how the host handles an emulated effect (silence) is valid
robustness testing and is not a reproduction of a fault in a real controller.

## What is decided, and by what

**Four gates.** They are not passed by one experiment; the iterations reach them in turn,
and each stream reaches them for itself.

| gate | question | reached by |
|---|---|---|
| A, validity | are execution, injection, evidence, monitors, isolation and replay trustworthy? | K1 and K2; T1; A1 |
| B, generalisation | does a shared mechanism carry to a procedure of another kind? | K5. Passing allows **one further family of procedures**, not all |
| C, value | does it give verified reach or prevention at lower human cost than the practical alternative? | K4, Q1, S1 and T3 give numbers toward it, no answer |
| D, sustainability | do maintenance, upstream integration and triage stay acceptable across several families, and does the component discipline of `COMPONENTS.md` hold? | none of these iterations. First touched when a contract or an interface has to be carried across an upstream release |

**Three numbers, fixed before K4:**
1. for the same declared set of situations, how many each method verifies (the existing
   tester; the hand-written rival; the rows), and the marginal cost of one more. (Until
   2026-12-07 this was "mutants the rows catch and the rival misses", which is near zero by
   construction once the rival has the same observations.)
2. hours to add the procedure of K5, against hours to hand-write its asserted cases, with
   shared investigation time recorded apart and the order reversed on a later procedure;
3. **situations newly verified:** a property checked under an ordering or failure that no
   existing test checks. Kernel branches reached by no existing test are recorded as
   support only.

**A finding keeps three things apart:** the requirement that was violated, the mechanism
once diagnosed, and how it was detected. The twelve properties name what the suite checks;
they are not a list every defect must fit.

**Stored for each run** are the results per property with their evidence and the authority
of the clause each was judged by; a single verdict is computed from them for display and
is never the primary record.

**Also recorded at every iteration:** new shared code against code special to one
procedure; the size and nesting of the data per procedure (the sign of a hidden
programming language); cases generated, reached, stimulus realised (a normal run, an injected fault, a legal event, an active mutation), exposed, evaluated;
inconclusive and not-reached shares by reason; hours per true finding and per dismissed
alarm, with the denominator; emulator lines changed; **for anything shared: who uses it,
and how many users one change of its interface touched.**

A new defect is a bonus, not a criterion. A new crash that cannot be replayed is recorded
as a finding and does not count as success of the mechanism. Thirty replays of a failure
show repeatability in that environment and nothing about other schedules.

## Not started until an iteration shows the need

Each has a named trigger; none is designed further until it fires.

| item | trigger |
|---|---|
| a second fault, placed on the recovery path that a first fault opened (found by recording the single-fault case again) | K4 ends in "advance", and at least one single-fault case reached code that the healthy run never did |
| constrained combinations of controller capabilities and quirks | a fixture can show that a combination was really in force. **A device flag is a bundle, not a factor** (part 4, section 4) |
| an instrumentation sweep of the tests that exist (leak detector, debug objects, undefined-behaviour and uninitialised-memory checkers, allocation failure, sanitizers on daemon and testers), two days at most | may start at any time, as a stream of its own; dropped from later rounds if the first shows nothing |
| a sample of thirty to fifty defects fixed upstream by others, drawn by a written rule over a time window | someone other than the author of the suite draws it; the blind control comes from it |
| several processors with the race detector | H2 shows defects that no order of controller events can reach |
| simulated time shared between the machines of the audio environment | A3 stands and a disturbance is to be added to it |
| isochronous traffic in the transport rig | T2 stands and a voice-path defect is to be reached |
| real hardware | H2, and a defect that needs it. Only on its owner's word (`COMPONENTS.md`, isolation) |
| a survey of what others fixed, for classes this project never met (a proposed iteration H5; `LATER.md`, 1.2) | **kept for later by the operator, 2026-12-08:** after the technique and the tools exist, since what is known to bear fruit is this project's own defects. When it comes: the withheld controls are drawn first, by someone else, so that the survey does not spend them |
| a stream for the daemon at its D-Bus interface, and after it one for the user interface (`LATER.md`, 1.3). Nearly half of the main project's recorded problems are above the kernel, and the first wave reaches that half only through stream A | the operator's word; for the daemon, a qualified profile of the several-machine environment; for the user interface, the daemon stream, whose state it is compared with |
| a scenario language; a separate runner; a formal model of a procedure; packaging software for the components | not planned |

**What is worked on first, in general,** is weighed by four things and not multiplied into
a number: how likely defects of the kind are; whether an existing detector reaches them
(having one is not the same as it running, reaching and asserting); the effect on a user;
whether a strong oracle can be built. A share of effort is kept for domains nobody yet
knows how to test, or the suite will keep testing what it already tests well.

## Evidence from the main project that bears on the plan (read 2026-12-06 and 12-07)

Recorded for the pending review and for the iterations. None of it changes the architecture.

- **The founding defect, and what is and is not shown about it** (BRIEF, foundation and
  sections 3 and 4). Demonstrated: with the device's id missing from the USB transport
  driver's table, the first command after a wideband voice stream started got no answer,
  twelve times; with the upstream table entry in place, 74 links (50 wideband) had no
  timeout. So the missing entry is the demonstrated practical defect. The leading
  explanation, that the vendor firmware the entry loads is what cures it, was **not
  isolated** from the other things the same driver flag sets; what the ROM firmware does
  wrong is unknown. A suite on emulated controllers does not reach this defect, and a
  claim that it "covers the hang" would be false.
- **A recovery observed in use** (BRIEF section 5, last row; `docs/STATUS.md`, `BT-9`): the
  discovery stuck since 2026-10-04 on the laptop was ended by a power cycle of the adapter
  on 2026-10-10; the next Start Discovery succeeded 24 ms later. One event, one machine,
  one kernel. It is a data point for the recovery dimensions (which action restored
  function), not a rule.
- **The transport driver has been exercised here already** by an emulated USB device bound
  to the real driver over usbip (`docs/upstream-practice.md`, T-5). The design names
  another arrangement for the transport boundary BD3; when BD3 is reached, this one is the first to look at.
- **Retractions as a catalogue of how a test system deceives** (BRIEF section 5): a
  deployment that silently reverted the baseline read as a treatment effect; a search's own
  filter read as silence; one boot's count read as "never". The suite's witnesses, base run
  and self-tests exist for these; iteration records should say which of them a result is
  protected against.

## Open questions

Closed only by an iteration, with its identifier.

| id | question | iteration |
|---|---|---|
| OQ-01 | what does a monitor-channel observer establish about a reply: emitted, received by the requester, delivered to its callback? (Reworded 2026-12-07: a second control socket does not see another socket's replies, F-009) | K1 |
| OQ-02 | can a tester timeout be told from the kernel's without a person reading the log? | K1, K2 |
| OQ-03 | can two requests be made to overlap at the kernel from one tester? **Answered by reading, 2026-12-07: yes, with the no-wait send, which the tester already uses (F-008).** To be witnessed by the first iteration that puts two requests in flight; K1 as narrowed has one | K4 or later |
| OQ-04 | for the same declared situations, how many does each method verify, and at what marginal cost? (Reworded 2026-12-07) | K4 |
| OQ-05 | what does a row cost against a hand-written test, in hours, for the same obligations? | K4 |
| OQ-06 | how much is shared between two procedures of different completion form? | K5 |
| OQ-07 | can an answer be delayed without stalling the emulator? | K3b |
| OQ-08 | what bounds do the known defects imply, and which instrument found which defect? | H2 |
| OQ-09 | is delivered audio checked in a way that fails when it should? | A1 |
| OQ-10 | for identity and set defects, does a reference model with generated sequences verify more than hand-written sequence tests of the same commands, at what cost? (Reworded 2026-12-07: it was a comparison with interruption, which has no common measure) | Q1 |
| OQ-11 | how large do the per-procedure clauses become beyond the shared block? | K2 to K5, counted |
| OQ-12 | do checkpoints recorded from controller traffic miss state changes that matter (F-026)? | Q1, and the second-fault item |
| OQ-13 | does systematic enumeration on the transport rig find anything its occasional use did not? | T3 |
| OQ-14 | once real components exist: how far does one change of a shared interface travel, and do exceptions accumulate? | counted at every iteration; judged after K5 and T2 |
| OQ-15 | can the isolation be built where the work is done, and does it catch every probe? | X1 |
| OQ-16 | is the record envelope small enough to stay stable, or does every stream want its own fields in it? | K2, T2, A1: each time one of them first writes a trace |

| OQ-17 | which of the two timeout paths produces the status a client sees (F-028), and does it matter to a client? | K1 |
| OQ-18 | is the Command Complete that Set Device Class sends on a failed operation a defect of the code or of the documentation (DD-0001)? | the maintainers; K2 records it on both trees |

## What is owed by others

- The maintainer: the check of the forty one-line defect descriptions against the issue
  register (`L-07`).
- Someone other than the author of the suite: the procedure of iteration K5; the outside
  sample and the blind control.
- Two outside reviewers per finished iteration.
- The operator: whether a sample of thirty to fifty defects fixed upstream by others is to be
  drawn now, and by whom. Reviewers ask that it start beside the first iterations, not after.
