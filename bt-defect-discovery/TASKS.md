# The first prototype: tasks, by sprint

**What this page is.** The first wave of the signed plan (`PLAN.md`) cut into tasks that can
each be given to one implementer and checked by someone else. No dates: a sprint is a group
of tasks that can be worked on together, and it ends when its exit condition holds.

**Nothing here is started.** A task starts on the operator's word. Nothing of the suite
runs outside a profile that has passed the probes of sprint 1.

## Prototype one

**One command, one fault, end to end.** The existing case "Set Device Class while the
controller stays silent" is run in a qualified isolation profile on two kernel trees, is
observed on the monitor channel and at the requesting socket, has three results reported
apart (a kernel timeout witnessed; the status against the proposed table; the reply's form
against the documentation), and is written up as iteration records that go to the
reviewers. That is iterations X1, K1 and K2 of the plan: the **path** of the prototype.

**Beside the path**, as far as there are hands: the table of known defects (H2), the static
pattern (S1), the audio check's inputs (A1), the transport rig's profile and first re-run
(T1), the set model (Q1). They do not wait for the path except where a task says so.

## How a task is written and accepted

Every task is a card (`PLAN.md`, "Work packages"). In this page a card is one row; the full
card is written from it when the task is given out.

- **Kind** decides the acceptance:
  - *code*: changes what something does. A test exists first, fails before and passes after.
  - *read*, *measure*, *qualify*: the stated procedure was followed and the evidence
    supports the result, whatever the result is. "It cannot be done" with its evidence is an
    acceptable result.
  - *owner*: a judgement of what is correct or of how the suite is arranged. Not given out.
- **May touch** names files. Everything else is read-only to the task, and a change outside
  fails it.
- **Checked by** someone other than the one who did it: the owner of the sub-project,
  another implementer, or the operator where the row says so. A pass reported by the one who
  did the work is not a pass.
- **Result.** Each task leaves one file `records/<task id>.md`: what was done, the commands
  with their whole output, what was found, what is left open.
- **Continuity.** The tasks of one track go to the same implementer one after another where
  possible, so that what was learned in one is used in the next.
- **When stuck.** A task that needs something outside its card returns the question; it
  does not widen itself.

## Where things live

```
bt-defect-discovery/
  pins                 the exact revisions and patches every task builds on
  testbed/probes/      one program per probe; the convention; the judge that runs outside
  testbed/profiles/    launch profiles, one directory each, with the version of each
  testbed/fixtures/    stand-ins and the fixture program
  stream-h/  stream-s/  stream-k/  stream-a/  stream-t/  stream-q/
                       private to each stream; stream K's changes to upstream's tester are
                       kept as patches against the pinned tree, new code in new files
  records/             one file per task, one per iteration
```

A kernel is an input of a run, named in `pins` and handed to a profile as a parameter. The
prototype uses three builds of one revision (as pinned; with the one-line status fix; with
the mutant). Further kernels, older stable lines among them, are further lines in `pins`;
nothing else changes for them.

## Sprint 0: the ground

Nothing of the suite runs. **Exit:** it is known which machine runs the suite and what it
can do; a disposable environment exists that shares nothing with that machine; the pinned
sources build inside it.

**Measured ahead of the sprint, at the operator's request (2026-12-08;
`records/2026-12-08-emulation-in-the-cloud-environment.md`).** The cloud environment in which
the sub-project is written has no hardware virtualisation, and does not need it: software
emulation boots the pinned kernel in under four seconds and runs upstream's whole management
tester, every case passing, in about the time upstream reports with hardware
virtualisation. That answers G-2 for this environment and gives G-3 its first candidate:
the cloud environment itself, which is rebuilt from nothing each time and holds no device
of the operator's. A guest can also be kept up and given jobs one after another, which
saves the boot; whether state carried from one job to the next is acceptable as evidence
is a question for the first observation iteration.

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| G-1 | The card form, the result form, the directories above, and `pins`: BlueZ and kernel revisions as in `FACTS.md`, the one-line status fix as a patch, the mutant (Timeout changed to Failed) as a patch | owner | — | `pins`, `records/README.md`, the empty directories | every line of `pins` resolves to an object; the forms are one page each | operator |
| G-2 | What the machine can do: processor virtualisation and whether it is usable, the virtual-machine software present and its version, memory and disk, whether unprivileged namespaces are allowed. A fixed list of read-only commands, given on the card | measure | the machine that will run the suite | `records/G-2.md` | every command with its whole output; the checker repeats two of them | another implementer |
| G-3 | Which disposable environment to try first, and the one channel by which results leave it | owner | G-2 | `DECISIONS.md` (a dated entry) | the entry names the choice, its reason and what would change it | operator |
| G-4 | The disposable environment, built by a script from a pinned image: its own disk, no directory shared with the machine, results out by the one declared channel | code | G-3 | `testbed/profiles/disposable/` | built twice from the script with the same result; a marker file on the machine is not readable inside; a file sent out arrives | another implementer |
| G-5 | The pinned kernel (as pinned) and the pinned BlueZ built inside the disposable environment, with upstream's configuration for the testers | measure | G-4, G-1 | `records/G-5.md`, `testbed/profiles/disposable/build.sh` | both build; the checksums of the outputs are recorded; the build is repeated once by the checker | another implementer |
| G-6 | How upstream's runner is started and what it hands to its guest, as one page: every option the first profile will set, with the line of source behind it | read | — | `records/G-6.md` | each statement has its file and line at the pinned revision; the checker opens five of them | owner |
| G-7 | The example record for the monitor reader: the envelope fields and the management payload that K1 needs, filled in for one imagined reply | owner | — | `stream-k/example-record.md` | the operator approves it; it is the whole interface of task K-3 | operator |

## Sprint 1: isolation that is shown, not assumed (iteration X1)

**Exit:** a launch profile with a version has passed every probe, judged from outside, and
one existing tester case has then run in it; or the record says that this candidate cannot
be qualified and why. Either ends the sprint.

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| X-1 | The convention for a probe (one program; exit status; one line of result), the script that runs all probes, and the judge that runs outside and compares the stand-ins before and after | code | G-4 | `testbed/probes/README.md`, `run-probes`, `judge` | with one dummy probe that leaks and one that does not, the judge reports exactly that | another implementer |
| X-2 | Probes for files: a write to a system path; a file created and removed; a host-only marker that must be unreadable. Each against a stand-in | code | X-1 | `testbed/probes/file-*`, `testbed/fixtures/file-*` | in the disposable environment with no boundary each reports "leaked" | another implementer |
| X-3 | Probes for what is inherited or reachable by name: a writable descriptor; a connected socket; a service's socket by path and by abstract name. Mock services only | code | X-1 | `testbed/probes/fd-*`, `sock-*`, `testbed/fixtures/mock-service` | as X-2 | another implementer |
| X-4 | Probes for devices, processes and the network: a mock device node; a signal to a stand-in process; a route to a mock host service; a child that outlives the run | code | X-1 | `testbed/probes/dev-*`, `proc-*`, `net-*` | as X-2 | another implementer |
| X-5 | Probes that exhaust memory, disk and processes, written to run only under limits; and the wrong-fixture probe (a result without the fixture's marker is rejected) | code | X-1 | `testbed/probes/limit-*`, `fixture-marker` | each is shown under a limit that holds; without the marker the judge rejects the result | owner |
| X-6 | All probes shown to work where nothing confines them, inside the disposable environment and nowhere else | qualify | X-2 to X-5 | `records/X-6.md` | every probe reports "leaked"; the record says where it ran | owner |
| X-7 | The first launch profile: upstream's virtual-machine runner with coverage off, inside the outer confinement chosen in G-3, started without privilege, the kernel image a parameter; and a fixture program that only writes to the declared result directory | code | G-5, G-6 | `testbed/profiles/kq-1/`, `testbed/fixtures/hello` | the profile starts, the fixture program runs, the result directory is written. No tester runs | another implementer |
| X-8 | The qualification: the probes inside the profile, judged from outside; only after every probe is caught, one existing tester case as the functional control. The record of iteration X1 | qualify | X-6, X-7 | `records/X-8.md`, `records/iteration-X1.md`, the profile's version file | every probe caught and a clean control not tripped, then the case passes; **or** "cannot be qualified", with the probe that leaked | owner, then operator |

Beside the path, needing no profile:

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| H-1 | The table of known defects, rows for the kernel and controller entries of the main project's register: fewest operations, injected faults and actors each needs; whether it depends on scheduling; layers; the boundary that could show it; how it was actually found. "Unknown" is an answer | read | the register, read-only | `stream-h/defects-bt.md` | every row cites the entry it was read from; the checker reads five rows against their entries | owner |
| H-2 | The same for the mesh and off-topic entries | read | as H-1 | `stream-h/defects-m-x.md` | as H-1 | owner |
| H-3 | The same for the userspace entries | read | as H-1 | `stream-h/defects-u.md` | as H-1 | owner |
| H-4 | What the table implies for each stream's bound, and which instrument found what | owner | H-1 to H-3 | `stream-h/bounds.md`, `records/iteration-H2.md` | read as a distribution, not by majority | operator |
| S-1 | The pattern, written down: an internal error number where a protocol status is expected, in the management source; the known positive and the named negatives it must and must not match | owner | — | `stream-s/pattern.md` | the positive and each negative are quoted with file and line | operator |
| S-2 | The search that implements the pattern, and its hits over the pinned source | code | S-1 | `stream-s/search`, `stream-s/hits.md` | it finds the positive and none of the negatives; every hit has file and line | another implementer |
| S-3 | Each hit judged: a sibling, not one, or cannot tell from reading. The record of iteration S1 | owner | S-2 | `stream-s/judged.md`, `records/iteration-S1.md` | each judgement gives its reason | operator |
| A-1 | Two inputs for the audio check as files: muted; unrelated nonzero content. With checksums, and a check of each that does not use the audio stack | code | — | `stream-a/inputs/` | the check tells the two apart and from a third, expected signal | another implementer |

## Sprint 2: the first observation (iteration K1)

**Exit:** for one request it is recorded which of these the observer establishes, and for
which socket: emitted by the kernel; received by the requesting socket; delivered to its
callback. And how many replies were captured, which is not a claim that there was no other.

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| K-1 | The two further kernel builds: with the status fix; with the mutant | measure | G-5, X-8 | `records/K-1.md` | both build from `pins`; checksums recorded | another implementer |
| K-2 | The base: the unmodified tester on the kernel as pinned, in the qualified profile, twice. Its failures are the base. The tester's own output is read, not the runner's exit status | measure | X-8 | `records/K-2.md`, `stream-k/base/` | the list of failing cases is the same on both runs; the log holds no call of any observer | owner |
| K-3 | The reader of the monitor channel: a new file with a small call from the tester, as a patch against the pinned tree, writing records in the form of G-7. The socket's cookie is read from the monitor's record of the socket's opening | code | G-7, K-2 recorded | `stream-k/patches/0001-*`, `stream-k/reader.c` | on the silent-controller case the record shows the reply's form, status and cookie; with the capture cut short, no result claims a complete record | another implementer |
| K-4 | The count of replies received at the requesting socket, taken from the client library's own log in the tester's debug mode; the record says the mode was on and keeps the output | code | K-3 | `stream-k/receipts` | on the same run its count and the reader's are both reported, each as its own observation | another implementer |
| K-5 | The observer's sensitivity to a doubled reply: one labelled duplicate fed in at the reader's input, the point of insertion recorded | code | K-3 | `stream-k/patches/0002-*` | the record shows two replies for one request, marked as inserted | another implementer |
| K-6 | The record of iteration K1: what the observer establishes and what it does not; which facts of the register move from read to observed | owner | K-3 to K-5 | `records/iteration-K1.md`, `FACTS.md` | each statement points at a record | operator; then the reviewers |

Beside the path:

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| X-9 | The transport rig's launch profile, qualified by the same probes; its functional control is a transport case | qualify | X-6 | `testbed/profiles/t-1/`, `records/X-9.md` | as X-8, for this profile | owner, then operator |
| T-1 | What the emulation of 2026-11-13 ran and showed, scenario by scenario, read from the main project's record: the list that T-2 has to reproduce | read | the record, read-only | `stream-t/scenarios.md` | each scenario cites its log | owner |
| Q-1 | The set model for advertising instances (add, remove, list; sparse identifiers; adding again), with its own tests. No kernel | code | — | `stream-q/model/` | its tests pass; a deliberately wrong model fails them | another implementer |

## Sprint 3: the first judgement (iteration K2), and prototype one

**Exit:** the three results are reported apart on both trees and can each be trusted without
a person reading the log; the mutant is detected by the check it names and by no other; the
records of X1, K1 and K2 are ready for the reviewers.

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| K-7 | The status table as a file, each row with its mark of authority; the row for Set Device Class | owner | — | `stream-k/status-table.md` | every row says proposed, documented or what the code does | operator |
| K-8 | The check of the reply's form against the documentation | code | K-3, K-7 | `stream-k/patches/0003-*` | on a healthy run: matches. On the silent-controller case: differs, on the tree as pinned and on the tree with the fix | another implementer |
| K-9 | The check of the status against the proposed table; its result is "agrees" or "disagrees", never "violated" | code | K-3, K-7 | `stream-k/patches/0004-*` | as pinned: disagrees. With the fix: agrees. With the mutant: agrees | another implementer |
| K-10 | The witness of a kernel timeout: that one was seen, and which of its two sources only where an observation tells them apart | code | K-3 | `stream-k/patches/0005-*` | with the controller silent it is witnessed; on a healthy run it is not | another implementer |
| K-11 | The runs: healthy; silent on the tree as pinned; silent with the fix; silent with the mutant. The table of expected against observed for the mutant | measure | K-1, K-8 to K-10 | `records/K-11.md` | only the existing exact-status case changes between fix and mutant; a run without the status observed is reported inconclusive | owner |
| K-12 | Whether the kept records are enough to judge status, form and socket again under a changed table, without a new run | measure | K-11 | `records/K-12.md` | one row of the table is changed and the old record judged again; or the record says what was missing | owner |
| K-13 | The record of iteration K2; candidate entries of `REGISTER.md` brought up to what was observed | owner | K-11, K-12 | `records/iteration-K2.md`, `REGISTER.md` | each statement points at a record | operator; then the reviewers |

Beside the path:

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| T-2 | The emulation's scenarios run again in the transport profile on a current tree, with a base run | measure | X-9, T-1 | `stream-t/`, `records/T-2.md` | each scenario of T-1 is reported as reproduced, not reproduced, or could not run, with its log | owner |
| Q-2 | The adapter of stream Q, a program of its own on upstream's shared tester and emulator code, issuing one hand-written sequence. Its build is kept private to the stream | code | X-8, Q-1 | `stream-q/adapter/` | the known sequence for the hidden-instance defect runs through it and shows the defect on a tree that has it (one more line in `pins`) | another implementer |
| A-2 | The two inputs that a file cannot show (wrong device; stale content) as fixture records of receiver and phase, from the audio environment in a qualified profile | measure | a qualified audio profile | `stream-a/fixture-records/`, `records/A-2.md` | receiver and phase are shown by evidence that is not the label | owner |

## After prototype one

Not cut into tasks yet: K3a (a command lost against an answer lost), K4 (an ending in place
of a silence), the generated sequences of Q1, the live runs of A1. They are cut when
prototype one has been read by the reviewers, because its records will change how they are
cut.

## What each sprint needs from the operator

| sprint | needed |
|---|---|
| 0 | the word to start; which machine runs the suite (G-2 is run there); approval of `pins`, of the choice in G-3 and of the example record in G-7 |
| 1 | the word for X-8, and the reading of its record: this is the point where the suite first runs something |
| 2 | the reading of iteration K1's record before it goes to the reviewers |
| 3 | the reading of iteration K2's record; the decision what to cut next |
