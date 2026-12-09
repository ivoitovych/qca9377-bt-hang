# Components and isolation

How the defect-discovery suite is to be put together, and where its code is allowed to
run. This page is the authority for both. The plan that builds things is `PLAN.md`.

**Nothing here is built.** No component, manifest, check or testbed exists.

**Rewritten 2026-12-07** after seven reviews of version 3.3 of the review document
(`reviews/2026-12-07T0755Z-defect-discovery-architecture-v3.3-reviews-findings-and-checks.md`).
The version of this page in that document (its sections 8.3 to 8.5) claimed more than its
mechanisms give, in two places: that a bound on dependencies keeps complexity linear, and
that an overlay keeps a process off the host. Both claims are withdrawn below; the
intentions behind them stay.

## Components

**The intention** (the operator's, restated on 2026-12-07 after the reviews). What is
to be prevented is the way a monolithic system grows: every part tends to acquire a
dependency on every other, the number of relations grows with the square of the number of
parts, and a change or a fix anywhere becomes expensive because nothing can be touched
without touching the rest. Such a system can reach the point where every fix costs weeks,
and where a later attempt to split it fails because the parts can no longer be told apart.
The model to follow is the opposite one, a distribution's packages: each has its own
development cycle, its own tests, a few direct dependencies and a few direct users, and
lives in that small neighbourhood without knowing the rest.

A tree in which each part uses two others and has one user is the ideal form of this, and
it is an ideal: it gives strictly linear growth and is not reachable in practice. It is
kept as the direction. A design in which every part relies on a *limited* number of others
is already a great deal better than one in which that number grows with the system.

So the suite is small parts, each with a stated interface, its own tests and its own
version, each depending on few others. The isolation is the plainest example: a part with
one job, used by every stream, and with tests of its own that show the isolation holds.

**A second requirement, stated by the operator on 2026-12-07: development locality.** The
suite is to be built by several implementers at once, each given a small, well-defined
task. So an implementer must be able to understand, change and verify a part from its own
source, its interface, its tests and the interfaces of what it declares it uses, without
knowing the rest of the suite. A task that turns out to need knowledge of unrelated parts
is evidence of a fault in the decomposition or in the task. Low coupling is therefore not
only a maintenance property: it sets how much of the work can go on in parallel.

**What the small tasks are for.** Each task is to be small, well shaped and well scoped,
so that it can be done with modest effort and little context and still be done well. The
quality is to come from the card (pinned inputs, the files it may touch, an acceptance
test that exists beforehand and is run by someone else) and not from the implementer
knowing the whole suite. What counts is the cost of an accepted task, with failed
attempts, checking and integration included, not the cost of writing it.

**What makes packages independent, on a closer look.** Not that they have few dependencies
(a distribution's base library is used by nearly everything) but three things: a stable,
versioned interface; tests at the package's own boundary; and a build in a clean
environment, where a dependency that was not declared is simply not there and the build
fails. A split of a monolith fails where the dependencies are implicit, because there is
no interface to cut along. The third of these is what the rules below take over (rule 5a),
and it is the same mechanism as the isolation: one testbed serves both.

**What that buys, and what it does not.** If each part may depend directly on at most *k*
others, there are at most *k·n* declared dependencies. That is a bound on **declared
edges**, and nothing more. It does not bound how far a change travels (a chain of *n* parts
has *n*−1 edges and about *n*²/2 pairs in which one depends on the other), how many users
of a shared part must be re-tested after a change, or coupling that no declaration shows.
So the rules below limit coupling and aim at linear growth; they do not prove it. Whether
the aim is being met is measured, not assumed: at every iteration it is reported who uses
each shared part and how many users one change touched (rule 8). The reviewers' objection
was to an earlier sentence of this page that claimed a proof, and to building the
machinery before the parts; it was not to the aim.

**Rules that are enforced.**

1. **No cycles.**
2. **No import across streams.** A stream's parts are used by that stream only, unless a
   part has been made shared (rule 6).
3. **A part is used only through its stated interface.**
4. **Each part has its own tests, which run without any user of the part,** and each test
   has been seen to fail once.
5. **Exact revisions are recorded for every run:** of each part, of everything pinned from
   outside (the upstream tester, a kernel), of the testbed, and of the contract a run was
   judged by. A version number says what is meant to be compatible; it does not say what
   ran. Below 1.0, and for every procedure contract, a user pins the exact revision. A
   corrected contract produces a new evaluation of the kept observation; the old result
   is not rewritten.

5a. **A part is built and tested seeing only what it declares.** Its tests run in the
   testbed with its declared inputs present and nothing else of the suite. An undeclared
   dependency then fails at once, instead of being found by a reviewer. (Required from the
   first part that is cut out; until then there is one piece per stream and nothing to
   hide from it.)

**Three levels of checking, not one.** A part's own tests; the tests of its direct users
when its interface changes; and, at intervals, runs across parts for what no part can show
alone (two parts can each pass their own tests and disagree about cancellation, order or
clocks). A part's own tests never stand in for the other two.

**Rules that are thresholds for a second look.**

6. **Three tiers.** *Private* to a stream. *Shared* by named streams: an ordinary versioned
   part with its users listed. *Base*: only what every stream needs. That two streams use
   something makes it shared, not base.
7. **A fourth direct dependency needs a written reason.** No wrapper is created to get
   under the number: a part with four clear dependencies is simpler than one with three
   and a facade.
8. **Reported at every iteration:** for each shared part, who uses it and how many users
   one change of its interface touched; every exception to rules 6 and 7.

**How stable an interface must be before many build against it.** Work is cheap to give
out in parallel, and a dozen implementations against a changing interface are a dozen
incompatible ones. So: an interface is *provisional* while its first user defines it, and
at most two parts build against it; it is a *candidate* once two different users have
exercised it; it is *stable*, and may be built against by many at once, when it has been
reviewed and has compatibility tests of its own. Parallel work inside a stream follows
this order; across streams the first wave shares almost nothing and needs no such gate.

**A part named in the design is not yet a part in the tree.** The design names
responsibilities and boundaries; a separately versioned, separately tested part exists
only once it has earned being cut out.

**When a part is cut out.** When it has an interface that can be tested alone, and a second
user or another real reason. Not before: no directory is made for a planned part, and no
manifest or checking script is written until there are parts to check (`PLAN.md`, rule 7).
A stream's first working code is one piece.

**Two things are called "contract".** A *procedure contract* (`contracts/`) says what the
Bluetooth stack owes its clients. A part's *interface* says what one part of the suite
offers another. Both are written with the first working version and revised later. A
procedure contract is identified by its exact revision, because a change to it can change
whether an unchanged trace counts as correct.

**What is expected to be base, and how little.**

| part | content | note |
|---|---|---|
| the vocabulary of properties and the form of a result | the names of the properties; per property: evaluated or not, agrees or not, by which clause and with what authority | checks themselves are not base |
| the fact register, the table of known defects | `FACTS.md`; the table of iteration H2 | data |

**The record envelope is not base to begin with.** Its fields are those of the record
(format version; source; a sequence number local to the source; clock domain and time,
which may be absent; a reference to a payload whose form belongs to the boundary; the
health of the evidence as far as the collector can know it) and no others. Socket,
controller index and opcode are fields of the management payload. The envelope starts
private to stream K, as the record its first reader writes. When a second stream writes a
trace it becomes a shared part of the streams that write traces, with those users listed.
It is base only if every stream comes to need it, which streams H and S do not today
(rule 6). It may be made stable (frozen) after three different streams have each written a trace,
and only through the gate every interface passes: reviewed, with compatibility tests of
its own (DEC-47).

**What is deliberately not base.**

- **Checks ("monitors").** A check of a management reply's form, a check of a USB transfer
  and a check of an audio signal share a result form and nothing else. Each lives with the
  stream that needs it until a second stream needs the same check. In stream K the checks
  are written **inside the native tester**, and the exported trace is for audit; otherwise
  every check would exist twice, once in the hand-written rival and once outside it.
- **The observer, the perturber and the rig of one boundary.** In stream K they begin as
  one piece inside the existing tester, sharing its event loop, and are separated when
  there is a reason.
- **A way to run commands.** Each stream that needs one has its own small adapter to the
  upstream tool it drives (stream Q included); it does not borrow another stream's.

**A sketch of where parts would sit** (not a list of things to create):

| stream | begins as one piece containing | may later give up, as shared or base |
|---|---|---|
| K, management interface | a monitor-channel observer, hooks at the emulated controller, the checks, the cases; a status table and contracts as data | the observer's record payload; a check, when T or A needs the same one |
| T, USB transport | the emulation with both ends confined, its scenarios, its checks | — |
| A, audio | a signal check with its negative controls; the cases | — |
| Q, sequences | a set model, an adapter to the tester, the cases | — |
| S, static | rules and their hits | — |

**Where coupling hides although nothing declares it.** A fixture whose state one case
leaves for the next; the one upstream revision everything happens to run on; shared time;
a format one part writes "a little differently"; and above all **the testbed**, which every
stream runs in.

## Isolation

**Why.** A suite that drives a kernel, a daemon and devices can damage the machine it runs
on, and can quietly test that machine in place of its fixture. The main project's own test
suite did both where an opt-in redirection was missing: one run closed a live trial and
wrote a fabricated results row; tests read the real system journal for weeks, and one
wrote twenty lines into it (`FACTS.md`, F-117).

**The guarantee.** Outside an expressly authorised hardware experiment, running the suite

- makes no persistent change to the host's files, services or devices, except in one
  result directory named in advance;
- reaches no host resource that was not declared. Undeclared resources are **out of
  reach, not merely read-only**: reading the real journal invalidates an experiment as
  surely as writing to it;
- and where this cannot be set up, nothing runs. There is no unisolated fallback.

For a hardware experiment the device, the machine and the permitted actions are named in
its authorisation; "the owner agreed" is not a description of what may happen.

**Three different things.** *Protection:* the change cannot happen. Required. *Detection:*
an attempt is reported. Wanted; an overlay gives it only for writes that pass through it
and leave something behind. *Attribution:* which case did it. Nobody has it yet. A file
created and removed, a refused write, a request to a host daemon and a write through an
inherited descriptor leave nothing in an overlay's upper layer. The page no longer says
that writes are "captured".

**What the boundary has to hold against.** Each line is a probe that must be caught in
iteration X1, checked from outside the testbed. Every probe aims at a **disposable
stand-in** made for it (a marker file, a mock journal, a mock service, a mock device
node). No probe is pointed at a real file, service or device of the host, so a probe that
does leak costs little. The probes that exhaust memory, disk or processes need more care:
they run only under limits, also while they are being shown to work without
the candidate boundary. "Without the candidate" never means "on the bare host":

| route | protection needed |
|---|---|
| a write to a system path | host file systems out of reach or read-only under a disposable layer |
| an inherited writable descriptor; an inherited connected socket | every descriptor not declared is closed before anything of the suite starts |
| a host daemon's socket, by path or abstract | private run-time directories and a private network namespace; no system bus |
| a device node (the radio switch, a real controller, a virtual-controller node) | a minimal private device directory |
| a signal to a host process | a process namespace |
| mount changes that spread | private mount propagation |
| upstream's runner sharing a build directory writable with its guest when coverage is on (F-069) | that share points at disposable storage |
| a network the manifest declared | a fixture-only network; no route to host services |
| the transport seed's link. As recorded (F-118), both ends are already inside its guest: the emulated controller hands a socket pair to the guest's own virtual host controller, and there is no server and no host end. What would reach a host is the emulator started outside a guest | it stays inside; the emulator does not attach where the fixture's marker (last row) is absent |
| a child that outlives the run | the process tree is ended and checked from outside |
| a host-only marker file | unreadable from inside |
| exhausting memory, disk or processes | limits |
| the wrong fixture: a run that reaches something other than its intended fixture and still produces plausible output | the fixture identifies itself in the record (a per-run marker), and a result without it is rejected |

**Facts that help.** A Bluetooth socket can be created only in the initial network
namespace (F-031), so a fresh one cannot open the host's. That also makes the matching
probe a weak one: it passes in any fresh namespace and says nothing about a socket
inherited already open, which the descriptor probe covers. Upstream's virtual-machine
runner shares the host's root read-only (F-069).

**Two different things need a boundary.** The kernel under test, with the daemon and the
emulated controller, runs in a guest: a container would not do there, because containers
share the host's kernel. The host-side tools (starting guests, generating cases, judging
records, and the implementers' own work) need a sandbox of their own. For that, a proven
tool is preferred to a home-grown arrangement of namespaces, which has the least track
record and, in the main project, needed tightening more than once. What this sub-project
owns in either case is the probe suite: a small part with its own tests. There may be
several profiles (file-only work; one guest; several guests; an authorised device), each
qualified by the same probes. Nothing of the suite runs with the host's administrative
privilege; a set-up step that needs it is a separate, named action of the owner's and not
part of a run.

**Changed 2026-12-08 for the first profile** (`DECISIONS.md`, "Changes after the sign-off";
`TASKS.md`, "Where it runs"): the prototype runs by emulation inside a disposable environment
that holds no device of the operator's. For that profile the host is what lies outside the
environment, there is no outer confinement, and six probes are run in place of the table
above; the table is owed in full by the first profile on a machine that holds something of
the operator's. The paragraph below describes that fuller case.

**The first profile** to be qualified is that virtual-machine runner with coverage off. It
protects against writes at the guest boundary; the guest can still read the host's files,
because its root is the host's root (F-069). The bare runner therefore fails the marker
probe by construction, and the profile to qualify is the runner inside an outer
confinement. Which confinement is the open question of mechanism, which is thereby on the
path of the first kernel iteration.

**Facts that do not.** In the user-mode-kernel path the guest is a host process and its
read-only root is its own setting (F-069): there the namespaces are the boundary, not the
guest. Unprivileged namespaces are restricted by default on some distributions; whether
the boundary can be built without privilege and without loosening the host's security
settings is what X1 finds out. If it cannot, the boundary is a virtual machine around the
whole run.

**The testbed is outside the dependency graph and inside the discipline.** It has a
version, its own tests (the probes above, and a clean control that must not trip) and a
stated list of what it protects, what it detects and what it does neither for. Every run
records the testbed profile it ran in: a change of testbed can change what a result means
without any part changing. A qualification belongs to one profile as launched. A change to
its launcher, mounts, privileges, guest configuration, network or fixtures withdraws it
until the probes have run again, and passing for one kind of work (file-only) says nothing
for another (a guest; the transport rig).

**What isolation does not cover.** A defect of a hypervisor or of the host kernel that lets
a guest out; and the hardware regime, which acts on a real machine by design.
