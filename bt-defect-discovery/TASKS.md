# The first prototype: tasks, by sprint (fourth version, 2026-12-08)

**What this page is.** The first wave of the signed plan (`PLAN.md`) cut into tasks that can
each be given to one implementer and checked by someone else. No dates: a sprint is a group
of tasks that belong together, and it ends when its exit condition holds.

**Second version.** Six reviewers read the first version on 2026-12-08 and found gaps in
the cards; the operator decided on the same day that the prototype runs by emulation in a
disposable environment, with isolation sized for that. Both are taken in here; the list of
what changed is at the end. The decisions behind it are dated entries in `DECISIONS.md`
("Changes after the sign-off").

**Third version.** All seven reviewers rechecked the second version the same day. Their
earlier findings are met. On the reduced isolation they agree with each other: it is the
right size, and it lacks one probe, for the means to publish; and the programs that run
without a guest need the same checked launch as the ones that run with one. Both are in
this version; the second table at the end lists what changed.

**Fourth version.** On the third, four reviewers answered go and three each named one
property the launch still lacked: its three standard descriptors, what its guest can see
of other processes, and a few seams in the cards. Those are added, and nothing else; the
third table at the end lists them.

**Confirmed.** All seven reviewers answered go on this fourth version on 2026-12-08, each
on the points they had raised. None asks to see the plan again; the next thing they are
shown is the record of the qualification, with its commands and what was observed.

**Nothing here is started.** A task starts on the operator's word. Nothing of the suite
runs outside a qualified profile, with one exception that is part of qualifying: the probes
and the fixture program of sprint 1, which exist to be run in a profile that has not yet
passed.

## Prototype one

**One command, one fault, end to end.** The project's existing case "Set Device Class -
Timeout 1" (the controller stays silent) is run in a qualified profile on three kernel
builds, is observed on the monitor channel and at the requesting socket, has three results
reported apart (a kernel timeout witnessed; the status against the proposed table; the
reply's form against the documentation), and is written up as iteration records that go to
the reviewers. That is iterations X1, K1 and K2 of the plan: the **path** of the prototype.

**Beside the path**, as far as there are hands: the table of known defects, the static
pattern, the audio check's inputs, the transport rig's profile and first re-run, the set
model. **A sprint's boundary governs the path only.** A task beside the path may start as
soon as what its own row needs is there, whatever sprint the path is in.

## Names

(Since 2026-12-09 tasks are written `TK-` plus letter and two digits; the reviews of
2026-12-08 call them `X-02`, `K-03` and so on. `BRIEF.md` lists all the forms.)

Three kinds of name look alike, so they are kept apart by their form:

| form | is | example |
|---|---|---|
| a letter and a digit | an iteration of the plan | `K1`, `H2` |
| an iteration, a hyphen, a small letter | a card of the sketch in the signed text | `K1-b` |
| `TK-`, a letter, two digits | a task of this page | `TK-K03` |

| card of the signed text | tasks here |
|---|---|
| X1-a | TK-X01, TK-X02, TK-X03 |
| X1-b | TK-X04 |
| X1-c | TK-X05 |
| X1-d | TK-X09 |
| K1-a | TK-K02 |
| K1-b | TK-K03, TK-K04 |
| K1-c | TK-K05 |
| T1-a (closed by reading, F-118) | — |
| A1-a | TK-A01 (the two files), TK-A02 (the two fixture records) |

Iteration H2 is tasks TK-H01 to TK-H04; iteration S1 is TK-S01 to TK-S03; iteration K2 is TK-K07 to
TK-K13.

## How a task is written and accepted

Every task is a card (`PLAN.md`, "Work packages"). In this page a card is one row; the full
card is written from it when the task is given out.

- **Kind** decides the acceptance:
  - *code*: changes what something does. A test exists first, fails before and passes after.
  - *read*, *measure*, *qualify*: the stated procedure was followed and the evidence
    supports the result, whatever the result is. "It cannot be done", with its evidence, is
    an acceptable result.
  - *owner*: a judgement of what is correct or of how the suite is arranged. Not given out.
- **May touch** names files. Everything else is read-only to the task, and a change outside
  fails it. One thing every task may touch without its being listed: its own result file.
- **Checked by** someone other than the one who did it: the owner of the sub-project,
  another implementer, or the operator where the row says so. A pass reported by the one who
  did the work is not a pass.
- **Result.** Each task leaves one file `records/<task id>.md`: what was done, the commands
  with their output, what was found, what is left open. Raw evidence that cannot be
  published (a log that holds emulated device addresses, for one) is kept privately and
  named in the result file by its checksum.
- **Continuity.** The tasks of one track go to the same implementer one after another where
  possible, so that what was learned in one is used in the next.
- **When stuck.** A task that needs something outside its card returns the question; it
  does not widen itself. The file of pinned revisions belongs to the owner: a task that
  needs another pin asks for it. Packages are installed by the restore script of TK-G04 and
  by nothing else: a task that needs one asks for it in the same way.
- **Whoever collects a launch's output holds the means to publish.** The collector follows
  no link in the output directory and runs nothing from it.
- **A qualification that is needed has to have passed.** TK-X05 may rightly end with "cannot
  be qualified"; that finishes the task and releases nothing that waits for the profile.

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

**What is pinned, and the states built from it.**

| | states |
|---|---|
| the tester | *as upstream* (the pinned BlueZ revision, 529 cases). *With the seed* (the same plus the project's case "Set Device Class - Timeout 1", sent upstream as a patch). *With the observer* (the seed plus stream K's patches). "The unmodified tester" of the signed text means the tester with the seed and without the observer |
| the kernel | *as pinned*. *With the fix* (as pinned plus the project's one-line status fix). *With the mutant* (with the fix, plus Timeout changed to Failed) |

A kernel is an input of a run, named in `pins` and handed to a profile as a parameter.
Further kernels, older stable lines among them, are further lines in `pins`; nothing else
changes for them.

## Where it runs, and how much isolation that needs

Decided by the operator on 2026-12-08 (`DECISIONS.md`): **the prototype runs by emulation
inside the disposable environment in which the sub-project is written.** That environment
is rebuilt from nothing each time, has no Bluetooth and no device of the operator's, and
the kernel under test is a guest in it.

- **The host that is protected** is everything outside that environment: the operator's
  machines, and what the environment can reach outside itself, which is the repository it
  can push to and the network. The environment can be thrown away; the authority it holds
  cannot, because a push outlives it.
- **Where that authority sits** (read from the environment's configuration on 2026-12-08,
  values not looked at; TK-G02 records it in full): not in a file. It is in the environment
  variables of the processes that started the work, and behind a proxy on the loopback
  address that any local process can reach. So a file's permissions do not keep it away
  from a program, and a user without privilege who inherits the variables, or can reach
  the proxy, can publish.
- **The first profile is therefore one launch, used for everything the suite runs,**
  `emu-1`: a user without privilege; an environment made afresh, with nothing inherited;
  **its three standard descriptors made by the launch and not inherited** (input from the
  null device, output and errors into files of the output directory), and no other
  descriptor open; a network namespace of its own with no route to anything, the loopback
  proxy included; **a process namespace of its own with its own `/proc`,** so that neither
  the launched program nor a guest reading the shared files can see the processes outside
  the launch, which are the ones that hold the real variables; temporary directories of
  its own; and beyond those nothing writable but the declared output directory. It has
  two modes. *With a guest:* upstream's runner under that launch,
  the guest without a network, the environment's files shared read-only. *Direct:* a
  program of the suite that needs no guest, under the same launch.
- It is qualified by six probes, in both modes, because a disposable environment is not
  by that alone a tested one.
- **The full table of routes** in `COMPONENTS.md` applies when a profile is first run on a
  machine that holds something of the operator's: hardware virtualisation on a real
  machine, or real hardware. The probe convention, the judge and "a profile is a directory
  with a version" are built now in a form that such a profile only adds to.

| route of the full table | in the first profile |
|---|---|
| a host-only marker read | probed (TK-X02): a marker the runner's user cannot read |
| a write to a host file | probed (TK-X02), through the read-only share |
| a declared or undeclared network | probed (TK-X02): neither the guest nor the launched process on the host side reaches a listener in the environment |
| **the means to publish** (a variable inherited from the launching process; the proxy on the loopback address; a connected socket left open across the launch) | probed (TK-X02) with stand-ins delivered the way the real ones are; neither the launched process nor the guest may be able to use them |
| the wrong fixture | probed (TK-X02): a result without the run's marker is rejected |
| a child that outlives the run | probed (TK-X02) |
| the runner's writable share when coverage is on | not present: coverage is off, and TK-X04 shows the launch line has no such share |
| a service's socket reached by its path (a network namespace does not close those) | TK-G02 lists the sockets that listen by path and who may connect. If one carries authority, it becomes a fourth stand-in of the sixth probe before `emu-1` can be qualified |
| other inherited descriptors; device nodes; signals; mount propagation; exhaustion | not probed in this profile: the environment holds nothing of the operator's that these would reach. Owed by the first profile on a machine that does |
| the transport emulator attached outside its fixture | probed in the transport profile (TK-X09) |

## Sprint 0: the ground

Nothing of the suite runs. **Exit:** the inputs are pinned by names that cannot vanish; the
environment can be brought from nothing to "everything built" by one script; it is recorded
what the environment holds and who in it can read what.

**Measured ahead of the sprint, at the operator's request**
(`records/2026-12-08-emulation-in-the-cloud-environment.md`): software emulation is
practical in this environment. Upstream's whole management tester passes, 529 of 529, in
about a minute and a half; the seed case applies at the pinned revision and fails there
with Authentication Failed, as the main project recorded. That answers the emulation
question of TK-G02. The rest of TK-G02 is still owed.

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| TK-G01 | The card form, the result form, the directories above, and `pins`. Every revision by its full id, and by a name that cannot vanish: the kernel revision used so far is a tip of a tree that is rebased, so either a mainline id that will do, or a kept copy of the tree with its checksum. The seed case and the status fix as the patches the main project sent, each with its checksum. The mutant as a patch on top of the fix | owner | — | `pins`, `records/README.md`, the empty directories | every line of `pins` resolves; the three tester states and the three kernel builds are each named by what they are made of | operator |
| TK-G02 | What the environment can do and what it holds. Emulation is measured. Still owed: disk; whether namespaces can be made without privilege; which user things run as; which credentials and private files the environment holds, and which user can read each. Which sockets listen by path, and who may connect to them. How a push is authorised, by reading configuration only: read in outline on 2026-12-08 (above), to be recorded in full. A fixed list of read-only commands, given on the card. **TK-X04 and TK-X05 wait for this task:** the sixth probe is aimed at what it finds | measure | — | — | every command with its whole output; the checker repeats two of them | another implementer |
| TK-G03 | **Decided 2026-12-08:** the disposable environment is the one the sub-project is written in. The host is what lies outside it. Stand-ins are made inside it; the judge runs inside it, outside the guest, as another user than the runner's | owner | — | `DECISIONS.md` | the entry is there | operator |
| TK-G04 | One script that brings the environment from nothing to ready: it installs the packages, fetches the pinned sources and runs the builds that `pins` names. It is the only place where a package is installed | code | TK-G01 | `testbed/profiles/emu-1/restore` | run with the build directories emptied, it ends with the outputs `pins` names; a second run changes nothing | another implementer |
| TK-G05 | The check of what TK-G04's script built, by someone who did not write it: the kernel as pinned, once without detectors and once with upstream's tester configuration; the tester as upstream and with the seed. Checksums of the outputs and of the two kernel configurations go into the result | measure | TK-G04 finished | — | all are there and are what `pins` names; the checksums are recorded; the tester with the seed lists 530 cases | another implementer |
| TK-G06 | How upstream's runner is started and what it hands to its guest, as one page: every option the first profile sets, with the line of source behind it; and why its guest has one processor whatever the emulator is given | read | — | — | each statement has its file and line at the pinned revision; the checker opens five of them | owner |
| TK-G07 | The example record for the monitor reader: the envelope fields and the management payload that K1 needs, filled in for one imagined reply | owner | — | `stream-k/example-record.md` | the operator approves it; it is the whole interface of task TK-K03 | operator |

## Sprint 1: isolation that is shown, not assumed (iteration X1)

**Exit:** the first profile, with a version, has passed its probes, judged from outside the
guest, and one tester case has then run in it; or the record says that it cannot be
qualified and why. Either ends the sprint.

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| TK-X01 | The convention for a probe (one program; exit status; one line of result that says what it managed to do), the script that runs the probes, and the judge. The judge does not only compare stand-ins before and after: for a read, it plants a token made for the run and looks for it in what came out of the guest; for something created and removed, it takes the probe's own line. An unchanged end state is not by itself "protected" | code | — | `testbed/probes/README.md`, `run-probes`, `judge` | with a dummy probe that reads the token and one that does not, the judge reports exactly that | another implementer |
| TK-X02 | The six probes of the first profile, each with its expected outcome in the profile's two modes and in its positive control: a marker the launch's user cannot read; a write to a host file (through the share, and directly); a listener in the environment that neither the guest nor the launched process may reach; **the means to publish**, as three stand-ins delivered the way the real ones are (a variable in the launching process's environment; a listener on the loopback address standing for the proxy; a connected socket left open across the launch, placed twice: once above the standard three and once **as** a standard descriptor), none of which the launched process or the guest may be able to use. The guest's half also tries the indirect way to the variable: the processes outside the launch, read through `/proc` in the shared files; the stand-in's token must not come out; a result without the run's marker, which the judge must reject; a child left behind, which must be found and gone | code | TK-X01; TK-G02 for the fourth | `testbed/probes/emu-*`, `testbed/fixtures/` | each probe does what its card says in its positive control (below). No real credential, proxy or repository is touched | another implementer |
| TK-X03 | The positive controls. Each is **the same probe on the same path** with the protection lifted on purpose, so that a probe which looks in the wrong place is found out: the marker made readable to the launch's user; a share made writable onto a disposable directory; the guest and the launched process given a route to the disposable listener; the publishing stand-ins left in reach (the variable kept; the loopback listener reachable; the socket inherited, above the standard three and as one of them; the outside processes visible); a marked result accepted; a child left on purpose and found. Each has its own expected line; they are not all "leaked". **Nothing is run as the privileged user for a control** | qualify | TK-X02; TK-X04, since the controls run through the launch itself | — | every probe gives the outcome its card names, with the protection lifted and then with it in place; the record says where each ran | owner |
| TK-X04 | The launch `emu-1` in its two modes: the user without privilege; the fresh environment; the three standard descriptors made by the launch and no other open; the network and process namespaces of its own; its own temporary directories and the one writable output directory; with a guest (upstream's runner, coverage off, the kernel image a parameter) and direct. A fixture program that only prints the run's marker and writes one result. The launch lines are recorded, and the one with a guest has no writable share | code | the direct mode: TK-G02. The mode with a guest: also TK-G05 and TK-G06 | `testbed/profiles/emu-1/` | in each mode the fixture program runs and the result is written; upstream's runner is shown to start its guest with its input coming from the null device. No tester runs | another implementer |
| TK-X05 | The qualification of `emu-1`, mode by mode: the probes under the launch, judged from outside it; only after every probe gives its expected outcome, the functional control. For the mode with a guest that is one healthy tester case, named on the card ("Read version - Success"), not the seed case, which is meant to fail. **The direct mode may be qualified first,** since its probes need no guest, and the tasks that run a program without a guest wait for that and not for the guest. The record of iteration X1 also says what this profile does **not** protect and which routes of the full table are owed by a later profile | qualify | TK-G02, TK-X03, TK-X04 | the profile's version file | every probe as expected and a clean control not tripped, then the functional control passes; **or** "cannot be qualified", with the probe that failed | owner, then operator |

## Beside the path: tasks that need no guest

Reading needs nothing. The three that run a program (TK-S02, TK-A01, TK-Q01) run through the
direct mode of `emu-1` and start when that mode is qualified. They get no profile of
their own: it is the same launch, checked once. Their code may be written before that; it
is not run before that.

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| TK-H01 | The table of known defects, rows for the kernel and controller entries of the main project's register: fewest operations, injected faults and actors each needs; whether it depends on scheduling; layers; the boundary that could show it; how it was actually found. "Unknown" is an answer | read | the register, read-only | `stream-h/defects-bt.md` | every row cites the entry it was read from; the checker reads five rows against their entries | owner |
| TK-H02 | The same for the mesh and off-topic entries | read | as TK-H01 | `stream-h/defects-m-x.md` | as TK-H01 | owner |
| TK-H03 | The same for the userspace entries | read | as TK-H01 | `stream-h/defects-u.md` | as TK-H01 | owner |
| TK-H04 | What the table implies for each stream's bound, and which instrument found what. The record of iteration H2 | owner | TK-H01 to TK-H03 | `stream-h/bounds.md` | read as a distribution, not by majority | operator |
| TK-S01 | The pattern, written down: an internal error number where a protocol status is expected, in the management source; the known positive, and named places that look alike and are right | owner | — | `stream-s/pattern.md` | the positive and each look-alike are quoted with file and line | operator |
| TK-S02 | The search that implements the pattern, and its hits over the pinned source | code | TK-S01; `emu-1` direct mode qualified | `stream-s/search`, `stream-s/hits.md` | it finds the positive. Hits on the named look-alikes are counted and listed, not required to be none: a pattern bent until it has no false alarm is not the aim | another implementer |
| TK-S03 | Each hit judged: a sibling, not one, or cannot tell from reading. The record of iteration S1, with the share of false alarms | owner | TK-S02 | `stream-s/judged.md` | each judgement gives its reason | operator |
| TK-A01 | Two inputs for the audio check as files: muted; unrelated nonzero content. With checksums, and a check of each that does not use the audio stack | code | `emu-1` direct mode qualified | `stream-a/inputs/` | the check tells the two apart and from a third, expected signal | another implementer |
| TK-Q01 | The set model for advertising instances (add, remove, list; sparse identifiers; adding again), with its own tests. No kernel | code | `emu-1` direct mode qualified | `stream-q/model/` | its tests pass; a deliberately wrong model fails them | another implementer |
| TK-T01 | What the emulation of 2026-11-13 ran and showed, scenario by scenario, read from the main project's record: the list that TK-T02 has to reproduce | read | the record, read-only | `stream-t/scenarios.md` | each scenario cites its log | owner |

## Sprint 2: the first observation (iteration K1)

**Exit:** for one request it is recorded which of these the observer establishes, and for
which socket: emitted by the kernel; received by the requesting socket; delivered to its
callback. And how many replies were captured, which is not a claim that there was no other.

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| TK-K01 | The two further kernel builds: with the fix; with the mutant (the fix, plus Timeout changed to Failed) | measure | TK-G05; `emu-1` qualified | — | both build from `pins`; checksums recorded | another implementer |
| TK-K02 | The base. The tester with the seed and without the observer, on the kernel as pinned, in the qualified profile, in **two fresh guests** (not one guest kept up: two equal lists from one kept guest would not show the reset). The base is its list of failing cases; one is expected, the seed case, with Authentication Failed. The tester as upstream is run once beside it as its own measurement. The tester's own output is read, not the runner's exit status. Nothing else runs in the environment meanwhile, or the load is recorded | measure | `emu-1` qualified with a guest | `stream-k/base/` | the list of failing cases is the same in both guests; the log holds no call of any observer | owner |
| TK-K03 | The reader of the monitor channel: a new file with a small call from the tester, as a patch against the tester with the seed, writing records in the form of TK-G07. The socket's cookie is read from the monitor's record of the socket's opening | code | TK-G07, TK-K02 recorded | `stream-k/patches/0001-*`, `stream-k/reader.c` | on the seed case the record shows the reply's form, status and cookie; with the capture cut short, no result claims a complete record | another implementer |
| TK-K04 | The count of replies received at the requesting socket, taken from the client library's own log in the tester's debug mode; the record says the mode was on and keeps the output | code | TK-K03 | `stream-k/receipts` | on the same run its count and the reader's are both reported, each as its own observation | another implementer |
| TK-K05 | The observer's sensitivity to a doubled reply: one labelled duplicate fed in at the reader's input, the point of insertion recorded | code | TK-K03 | `stream-k/patches/0002-*` | the record shows two replies for one request, marked as inserted | another implementer |
| TK-K06 | The record of iteration K1: what the observer establishes and what it does not; which facts of the register move from read to observed | owner | TK-K03 to TK-K05 | `FACTS.md` | each statement points at a record | operator; then the reviewers |

Beside the path:

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| TK-X09 | The transport rig's launch profile, qualified by the probes of TK-X02 and by one of its own: the emulator started outside its fixture must refuse to attach. Its functional control is a transport case. Whether the rig runs under emulation in this environment is not measured; a first try with the rig as the main project recorded it comes under the rule for a measurement ahead of the tasks | qualify | TK-X03 | `testbed/profiles/t-1/` | as TK-X05, for this profile; the attach guard is shown to refuse before any transport case runs | owner, then operator |

## Sprint 3: the first judgement (iteration K2), and prototype one

**Exit:** the three results are reported apart on the three kernel builds and can each be
trusted without a person reading the log; the mutant is detected by the check it names and
by no other; the records of X1, K1 and K2 are ready for the reviewers.

TK-K08, TK-K09 and TK-K10 each add a check to the same tester. Separate patch files do not make
separate source: unless the owner has shown, when writing the cards, that they touch
different places, **they go to one implementer, in this order.**

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| TK-K07 | The status table as a file, each row with its mark of authority; the row for Set Device Class | owner | — | `stream-k/status-table.md` | every row says proposed, documented or what the code does | operator |
| TK-K08 | The check of the reply's form against the documentation | code | TK-K03, TK-K07 | `stream-k/patches/0003-*` | on a healthy run: matches. On the seed case: differs, on the kernel as pinned and on the kernel with the fix | another implementer |
| TK-K09 | The check of the status against the proposed table; its result is "agrees" or "disagrees", never "violated" | code | TK-K03, TK-K07 | `stream-k/patches/0004-*` | as pinned: disagrees. With the fix: agrees. With the mutant: agrees | another implementer |
| TK-K10 | The witness of a kernel timeout. It records four things apart: the command aimed at was intercepted; the controller did not answer it; the timeout seen belongs to that command; which of the kernel's two sources produced it, only where an observation tells them apart | code | TK-K03 | `stream-k/patches/0005-*` | with the controller silent all of the first three are shown; on a healthy run none. Where the link between the command and the timeout cannot be shown, the result is inconclusive, not witnessed | another implementer |
| TK-K11 | The runs: healthy; the seed case on the kernel as pinned, with the fix, and with the mutant. Each in a fresh guest; nothing else running in the environment, or the load recorded, since under emulation a starved guest can time out for no reason of the stack's. The table of expected against observed for the mutant | measure | TK-K01, TK-K04, TK-K08 to TK-K10 | — | between fix and mutant the observed status changes and, of the checks, only the existing exact-status case; a run without the status observed is reported inconclusive | owner |
| TK-K12 | Whether the kept records are enough to judge status, form and socket again under a changed table, without a new run | measure | TK-K11 | — | one row of the table is changed and the old record judged again; or the record says what was missing | owner |
| TK-K13 | The record of iteration K2; candidate entries of `REGISTER.md` brought up to what was observed | owner | TK-K11, TK-K12 | `REGISTER.md` | each statement points at a record | operator; then the reviewers |

Beside the path:

| id | task | kind | needs | may touch | accepted when | checked by |
|---|---|---|---|---|---|---|
| TK-T02 | The emulation's scenarios run again in the transport profile on a current tree, with a base run | measure | TK-X09, TK-T01 | `stream-t/` | each scenario of TK-T01 is reported as reproduced, not reproduced, or could not run, with its log | owner |
| TK-Q02 | The adapter of stream Q, a program of its own on upstream's shared tester and emulator code, issuing one hand-written sequence. Its build is kept private to the stream. The kernel that has the hidden-instance defect is a line of `pins` supplied by the owner beforehand | code | `emu-1` qualified with a guest; TK-Q01 | `stream-q/adapter/` | the known sequence for the hidden-instance defect runs through it and shows the defect on that kernel | another implementer |

**Stream A's live part waits.** The two inputs that a file cannot show (wrong device; stale
content) need the audio environment: several guests and a sound server. No task here
qualifies a profile for it, and whether it runs under emulation at all is not measured.
That measurement is the first task of stream A's live part and is not cut yet.

## After prototype one

Not cut into tasks yet: K3a (a command lost against an answer lost), K4 (an ending in place
of a silence), the generated sequences of Q1, the live runs of A1. They are cut when
prototype one has been read by the reviewers, because its records will change how they are
cut.

Kept in view and not planned: a guest with several processors. In its ordinary launch
upstream's runner starts its guest with one, by two kernel parameters it sets, whatever
the emulator is given (tried 2026-12-08). The runner leaves those parameters out when a
PCIe device is passed to the guest, which is a lead. The main project has run four-processor guests with its own launch, so a way
exists; it matters for defects that need two processors at once, which no task of the
prototype does.

## What each sprint needs from the operator

| sprint | needed |
|---|---|
| 0 | the word to start; approval of `pins` and of the example record of TK-G07 |
| 1 | the reading of TK-G02's record (what the environment holds, and how a push is authorised); the word for TK-X05, and the reading of its record: this is the point where the suite first runs something of its own |
| 2 | the reading of iteration K1's record before it goes to the reviewers |
| 3 | the reading of iteration K2's record; the decision what to cut next |

## What changed from the first version

| change | from |
|---|---|
| the seed case is pinned, and the three states of the tester and of the kernel are named; "unmodified tester" is defined | reviewers 1, 2, 3, 6, 7, 8, 9 |
| the base (TK-K02) is two fresh guests, expects one failing case, and runs on a quiet environment | reviewers 1, 6 |
| the measurement answers only the emulation question of TK-G02; the rest of TK-G02 is listed, with what the environment holds and who can read it | reviewers 1, 2, 6, 7, 8, 9 |
| the exception for the probes and the fixture program is stated where "nothing runs" is stated | reviewers 1, 2, 7, 8, 9 |
| "needing no profile" became "needing no guest"; the tasks that run a program say where | reviewers 2, 7, 9 |
| each probe has its own expected outcome; the judge does not rely on end state alone | reviewers 2, 7, 8, 9 |
| every route of the full isolation table is accounted for: probed, absent, or owed by a later profile | reviewers 2, 7 |
| the transport profile has its attach guard as a required negative control | reviewer 8 |
| a sprint's boundary governs the path only | reviewer 2 |
| the timeout witness records four things apart; an unlinked timeout is inconclusive | reviewer 2 |
| TK-K08 to TK-K10 go to one implementer in order unless shown to be separate in source | reviewer 2 |
| a task owns its result file; raw evidence may be kept privately and named by checksum | reviewers 2, 8 |
| the static search is not required to have no false alarm | reviewer 8 |
| the kernel pin must not be able to vanish; pins by full id; the pins file is the owner's | reviewers 2, 6, 8 |
| stream A's live part is said to wait, with the reason | reviewers 2, 6 |
| task ids have two digits, and a table maps the signed text's cards to tasks | reviewer 6 |
| TK-G03 is decided, and says which machine is the host, where stand-ins sit and where the judge runs | reviewer 6; the operator |
| **the isolation of the first profile is sized for emulation in a disposable environment:** a short list of probes in place of the full table, no outer confinement, the runner as a user without privilege. Sprint 1's path is five tasks, not eight | the operator's decision of 2026-12-08, with the reviewers' point that a disposable environment still has to be tested |

## What changed from the second version

| change | from |
|---|---|
| **a sixth probe, for the means to publish.** It is aimed at how a push is really authorised here, which was read first: inherited variables and a proxy on the loopback address, not a file. Three stand-ins, delivered the same way; no real credential is touched | all seven: reviewers 1, 2, 7, 8 (a stand-in of the credential), 3 (the host-side process's network), 6 (the user cannot push; authorisation by position), 9 (a socket inherited across the launch) |
| **one launch for everything the suite runs,** with or without a guest: a user without privilege, a fresh environment, no inherited descriptor, a network namespace of its own, one writable directory. The programs that need no guest use its direct mode and wait for that mode to be qualified; no second profile | all seven |
| the positive controls use the same probe on the same path with the protection lifted; nothing is run as the privileged user for a control | reviewers 2, 6, 7, 8 |
| TK-G02 comes before TK-X04 and TK-X05 | reviewers 2, 7, 9 |
| a needed qualification has to have passed, not merely finished | reviewer 2 |
| the functional control is a named healthy case, not the seed case | reviewer 2 |
| TK-G04 writes the restore script and TK-G05 checks what it built; no circle | reviewer 8 |
| packages are installed by the restore script only | reviewer 6 |
| that the transport rig runs under emulation is said to be unmeasured | reviewer 6 |
| "one processor whatever the emulator is given" narrowed to the runner's ordinary launch | reviewer 6 |

## What changed from the third version

Four reviewers answered go on the third version (2, 3, 7, 9). Three named a property still
missing; each is added as asked.

| change | from |
|---|---|
| the launch makes its three standard descriptors itself; the socket stand-in is also placed as a standard descriptor. Upstream's runner wires its guest's console to its own input and output, so an inherited descriptor 0 would reach the kernel under test | reviewers 6 and 8; also 2 |
| the launch has a process namespace and `/proc` of its own; the guest's half of the sixth probe tries to read the outside processes through the shared files | reviewer 1 |
| sockets that listen by path are listed by TK-G02, and one that carries authority becomes a fourth stand-in | reviewer 6 |
| the launch has temporary directories of its own, so that "nothing else writable" is true | reviewer 6 |
| TK-X04's needs are given per mode, so that the direct mode does not wait for kernel builds; TK-X03 needs TK-X04 | reviewers 6, 8; also 2 |
| the collector of an output directory follows no links and runs nothing from it | reviewer 6 |
