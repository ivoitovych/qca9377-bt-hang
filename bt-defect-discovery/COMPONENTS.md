# Components: small, separately tested, loosely coupled

How the defect-discovery suite is put together: as components in the manner of a software
distribution's packages, not as one program; and where its code is allowed to run. This
page is the authority for the component rules, the component map and the isolation rule.
The plan that builds the components is `PLAN.md`. The same text, self-contained, is
sections 8.3 to 8.5 of the review document
`reviews/2026-12-07T0650Z-defect-discovery-architecture-v3.3-for-outside-review.md`.

Nothing here is built. No manifest, no check script and no testbed exists yet; the first
iteration of each stream that runs code creates what it needs.

## The model

The design's diagram (part 4) shows roles. It must not be built as one program in which every part
knows every other. In such a system each new part tends to acquire a connection to each
part already there, and the number of connections, which is what has to be understood,
tested and kept consistent, grows with the square of the number of parts. The suite is
built instead as **components in the manner of a software distribution's packages**: each
is small, has a stated interface, carries its own tests, has its own version, and depends
on few others.

**Why this keeps growth linear.** If every component may depend directly on at most *k*
others, *n* components have at most *k·n* dependencies, whatever *n* becomes. A binary tree
(*k* = 2, one user each) is the tidy extreme of this. What matters is not the tree shape
itself but three properties, and they are the rules below: a bound on direct dependencies,
no cycles, and no dependency between siblings. A component that many others use (the
record formats, below) does not break linearity; it concentrates risk, so it must be
small and must change rarely.

**The rules.**

1. **A component is one directory** with: a manifest (name, kind, version, what it
   provides, what it depends on and at which version, what it needs from outside the
   suite, which iteration it is at); a statement of its interface; its own tests; a
   change log.
2. **At most three direct dependencies** on other components of the suite. A fourth is a
   sign that an intermediate component is missing or that the component does two jobs. An
   exception is written into the manifest with its reason.
3. **No cycles.** Dependencies point one way, from cases toward the base.
4. **No dependency across streams** (`PLAN.md`). Streams meet only in the base. When two
   streams turn out to need the same thing, it moves into the base as a deliberate,
   versioned act, and only once both really use it (rule 7 of `PLAN.md`).
5. **A component is used only through its interface.** No component reads another's
   files or internal state.
6. **Each component has its own tests, and they run without any user of the component.**
   A test of a user is not a test of what it uses. Each test has been seen to fail once
   (part 4, section 8).
7. **Versions.** `major.minor`. The major number changes when the interface changes in a
   way a user can notice; a user's manifest names the major version it was tested with.
   Below 1.0 the interface may change at every iteration, and each change is logged. What
   is needed from outside (a revision of the upstream tester, a kernel configuration) is
   pinned in the manifest in the same way.
8. **One check enforces rules 2 to 4.** A small script reads the manifests and refuses a
   cycle, a fourth dependency without a stated exception, and an edge between streams. It
   is the first thing built, and it is tested with manifests that break each rule. Without
   it the rules would erode one convenient import at a time.

**Two things are called "contract", and they are kept apart.** A *procedure contract*
(`contracts/`) says what the Bluetooth stack owes its clients. A component's *interface* says
what one part of the suite offers another. Both are written with the first working version
and revised by later ones; both are versioned. A procedure contract is itself a component
(of kind "knowledge"), so that a set of cases names the version of the contract it judges
by, and a revision of the contract is visible as a version change, not as a silent edit.

**Kinds of component.**

| kind | what it is | examples |
|---|---|---|
| base | formats and vocabulary every stream shares | the record formats |
| knowledge | what is known or required, as data | the fact register; a procedure contract; the table of known defects |
| observer | reads one boundary and produces trace records with their health | the raw management socket; the kernel's timeout line; a signal check on received audio |
| perturber | applies named disturbances at one boundary and witnesses them | hooks of the emulated controller; an emulated USB device |
| rig | one observer set and one perturber joined behind a single interface: "run this scenario, return its trace" | the adapter of one boundary (the "D" of the diagram) |
| monitor | judges one property over a trace, given a contract as data | terminal outcome and shape; liveness; correlation |
| model | a small reference to compare against | a mathematical set for advertising instances |
| case set | scenarios for one family of procedures, with their expected verdicts | management commands under silence; discovery; audio stories |
| report | accounting over verdicts | the coverage cells |

**Where coupling hides, although no manifest shows it.** A shared fixture whose state one
case leaves for the next; the one upstream revision everything happens to be run on;
shared time; a format that one component writes "a little differently". The first is why
a failed reset invalidates the next case (part 4, section 8); the second and third are pinned per
component (rule 7); the fourth is why the record formats are a component with a validator
and not a convention.

**What this costs, said plainly.** Manifests, versions and a rule check are overhead, and
for the first few components they cost more than they save. They are kept light on
purpose: one short file per directory, no packaging software, no registry. The discipline
is borrowed from distributions; the machinery is not.

## The component map

Planned components, their dependencies inside the suite, and the thing each starts from.
"Seed" is something that **already exists and works**, in upstream or in this project;
most seeds were built for one defect at a time and are occasional, not systematic (`PLAN.md`, rules).
External requirements (the upstream tester, the emulator, a kernel) are not counted as
dependencies here; they are pinned in the manifest.

| component | kind | depends on | seed that exists today | stream |
|---|---|---|---|---|
| `records` | base | none | the definitions of part 4, sections 2 and 6 | base |
| `facts` | knowledge | none | `FACTS.md` with its evidence script | base |
| `defects` | knowledge | `facts` | the project's issue register; the fifteen rows of the review document's section 12 | base |
| `report` | report | `records` | none | base |
| `monitors` | monitor | `records` | none; the assertions inside existing hand-written tests show what to check | base |
| `obs-d1` | observer | `records` | the kernel monitor channel and log, read by hand today | K |
| `pert-d1` | perturber | `records` | the emulator's four hooks and its scan-state queries, used by a few upstream tests | K |
| `rig-d1` | rig | `obs-d1`, `pert-d1`, `records` | upstream's management tester as it is | K |
| `contract-mgmt-status` | knowledge | `facts` | the rows and the status table of the review document's section 5 | K |
| `contract-mgmt-discovery` | knowledge | `facts`, `contract-mgmt-status` | `contracts/mgmt.stop-discovery.md` | K |
| `cases-selftest-d1` | case set | `rig-d1`, `monitors` | none | K |
| `cases-mgmt-silence` | case set | `rig-d1`, `monitors`, `contract-mgmt-status` | the project's hand-written tester case for a silent controller (the timeout-status defect) | K |
| `cases-mgmt-ending` | case set | `rig-d1`, `monitors`, `contract-mgmt-status` | the fix and reproduction of the power-off defect | K |
| `cases-mgmt-discovery` | case set | `rig-d1`, `monitors`, `contract-mgmt-discovery` | the project's upstream tests for the discovery race | K |
| `rig-usb` | rig | `records` | the project's emulation of 2026-11-13: the real USB transport driver in a virtual machine, bound over usbip to an emulated controller that stops answering on request | T |
| `cases-usb-resume` | case set | `rig-usb`, `monitors` | the scenarios of that emulation | T |
| `obs-audio` | observer | `records` | the recorded-signal check in the sound server's tests | A |
| `cases-audio` | case set | `obs-audio`, `monitors` | the sound server's seven whole-stack tests | A |
| `model-advset` | model | none | none | Q |
| `cases-advset-seq` | case set | `model-advset`, `records` | upstream's single-advertising-set test; the project's test for the hidden-instance defect | Q |
| `static-siblings` | (static rules) | `defects` | the project's searches for missing device ids; a defect found by an outside reviewer reading source | S |

Twenty-one components, twenty-six dependencies; none has more than three; no edge joins
two streams. `records` is used by eight components directly: it is the one place where a
change is expensive, which is why its first version defines very little (a trace record, a
witness, the verdict words) and why it is validated by its own tests.

```
 cases-mgmt-silence ──┬── rig-d1 ──┬── obs-d1 ──── records
                      │            └── pert-d1 ─── records
                      ├── monitors ─────────────── records
                      └── contract-mgmt-status ─── facts
```

The map is a plan and will be wrong in places. A component is created at the iteration
that first needs it, not before; the map says where it will sit when it is.

## Isolation: nothing of the suite can write to the machine it runs on

A suite that drives a kernel, a daemon and devices can damage the machine it runs on, and
can also quietly test that machine in place of its fixture. The main project's own test
suite is the warning. It redirected its tools to fixtures one by one, by opt-in switches;
wherever a switch was missing, a test used the real machine. One run closed a live
two-hour trial and wrote a results row fabricated by stubs; for weeks tests read the real
system journal, and one wrote twenty fake lines into it. On a machine where the real
answers happened to look like empty fixtures, none of this was visible. An isolating
instrument was built afterwards, and has had to be tightened more than once.

The lesson taken: **isolation by construction, not by care.** A component is not trusted
to keep its hands off the host. It is run where the host cannot be reached.

1. **The kernel under test is never the host's kernel.** It is a guest: a virtual machine
   or a user-mode kernel. So no virtual controller, no Bluetooth socket, no radio switch,
   no attached USB device and no daemon of the suite ever exists on the host. (Upstream's
   own runner already boots a guest for its testers; how it shares the host's files with
   that guest is to be read before the first iteration relies on it.)
2. **What runs on the host side** (starting guests, generating cases, judging traces) runs
   without privilege, in fresh namespaces: the host's file system read-only under a
   throwaway overlay; private temporary directories; no host daemon's socket reachable; no
   network unless the manifest declares it. One output directory, named in advance, is
   writable.
3. **Writes are captured, not only forbidden.** Because every real directory sits under a
   throwaway overlay, an attempted write lands in the overlay's upper layer and nowhere
   else. After the run, anything there outside the declared output directory is reported,
   with its path, as a violation. The violation is thereby both harmless and visible.
4. **No root on the host.** A component that needs it is refused, not accommodated.
5. **The isolation is itself under test** (part 4, section 8): probes that *do* leak (a write to a
   system path; an attempt to open a host Bluetooth socket; a call to a host daemon) must
   each be caught, and a clean control must not trip.
6. **No fallback.** Where the isolation cannot be built (unprivileged namespaces are
   switched off on some systems), the run reports "nothing was measured" and stops. It
   does not run unisolated.
7. **The testbed is not a component.** As a distribution builds and tests each package in
   a throwaway environment that no package depends on, the testbed stands outside the
   dependency graph in the map below. A manifest declares which class it needs: *pure* (reads files,
   starts no kernel); *guest* (one guest kernel); *guests* (several); *device* (a real
   machine with real hardware). The last is the hardware regime, runs only on its owner's
   word, and no component of another class may depend on a component of that class.
8. **Light.** Kernel namespaces and an overlay; no container product, no images to build,
   nothing installed on the host. The main project's instrument is the seed; it is adopted
   as a starting point and probed with this suite's own leaks, not trusted because it
   exists.

What this does not cover: a defect in the guest's kernel that escapes the virtual machine
is outside what a test suite can promise; and the hardware regime, by its nature, acts on a
real machine.

