# Brief: the defect-discovery sub-project

**Read this first, every time work here is picked up after a break.** A note of what was
done last is not the state of the project. This page is short on purpose; it says where
things stand, what to keep in mind, and what to read next for the task in hand.

## Where things stand (2026-12-08)

- **What this is.** A suite to find, and where possible prevent, whole kinds of defects in
  the Linux Bluetooth stack. It grew out of the main project in this repository (one
  laptop, about sixty-five recorded problems, fixes accepted upstream) and now moves on its
  own: the main project's `BRIEF.md` is not this sub-project's brief.
- **The design is signed off.** All seven outside reviewers answered go on version 3.4.5 on
  2026-12-08 (`DECISIONS.md`). Rounds on the whole design are over; what reviewers see next
  is an iteration's record.
- **Nothing of the suite is built or run.** The next thing is the first prototype, cut into
  tasks in `TASKS.md` (fourth version, confirmed by all seven reviewers). A task starts on
  the operator's word. One measurement was made ahead
  of the tasks (`records/`, 2026-12-08): software emulation is practical in the environment
  the sub-project is written in, and the prototype will run there.
- **The first target is the kernel.** The layers above it (the daemon, the sound server,
  the user interface) hold nearly half of what the main project met; the first wave reaches
  them through one stream only. Widening is kept for later (`LATER.md`).

## What to keep in mind, always

These are considerations, not rules that anything checks. They are here so that they are in
view when a choice is made.

1. **A change should stay local.** Do not build something that falls over when one part of
   it changes. Before adding anything that others will lean on, ask what would have to
   change if it turned out wrong. If the answer is "many things", make it smaller, or keep
   it private to its stream until a second user needs it. No extra work is done for the
   sake of this; it is a way of choosing between two ways of doing the same work.
2. **Small tasks, well shaped.** Work is given out as tasks that a regular engineer can do
   without knowing the rest of the suite: one goal, named files, an acceptance that someone
   else checks. A task that needs knowledge of unrelated parts is a fault in the cut, not in
   the implementer.
3. **Start from what works.** Every stream starts from a tool that already runs, and every
   iteration ends with something that works. Nothing shared is built before a second use
   needs it.
4. **What the code does is not what is correct.** A clause carries the authority it really
   has; a result against our own reading is a disagreement, never a violation.
5. **A pass is witnessed, and checked by someone else.** An injection that never fired
   proves nothing. A pass reported by the one who did the work is not a pass.
6. **Nothing of the suite runs outside a qualified profile,** except what qualifies one: the
   probes and the fixture program of iteration X1. No probe is aimed at a real file,
   service or device. How much isolation a profile needs depends on where it runs; the
   first profile, emulation in a disposable environment, needs little, and that little is
   still tested (`TASKS.md`). A program of the suite that needs no guest runs through the
   same checked launch. What the environment can publish to outlives the environment: the
   means to push are kept out of reach of everything the suite runs.
7. **Every decision keeps its reason.** A case no rule covers is decided by the reason; a
   rule whose reason no longer holds is open again.

## What to read, and when

| for | read |
|---|---|
| any work at all | this page; then the task's row in `TASKS.md` and the sprint it is in |
| a choice that touches the design | the decisions concerned in `DECISIONS.md`, each with its reason; "Changes after the sign-off" at its end |
| the plan behind a task | the iteration in `PLAN.md`; `COMPONENTS.md` for parts and isolation |
| a statement of fact | its row in `FACTS.md`, at its grade. Nothing is relied on above its grade |
| the full statement of the design | version 3.4.5 in `reviews/` (named at the head of `DECISIONS.md`). It is the text that was signed. It is long; it is consulted, not reread |
| publishing a change | "Working here" in `README.md`: identity, the wording list, stage, scan, commit, scan the range, push |
| constraints shared with the main project | the main project's `BRIEF.md`, sections 5 and 7 (what was retracted; evidence, addresses, identifiers, sending) |
| how the work is staffed and run | the sub-project's private working notes, with the full texts of the reviews. Not in this repository |

**Not read without a reason:** `archive/` (the vision as first written, and the dated log of
the design rounds) and the earlier versions in `reviews/`. They are history.

## If the working environment was rebuilt

The environment in which this sub-project is written and run is rebuilt from nothing now
and then, and what was installed or built in it is then gone. Before any task that runs
something, check: is the emulator there (`qemu-system-x86_64 --version`), and are the built
kernel images and the built tester what `pins` and the recorded checksums say they are?
Finding the files is not enough, and a profile's qualification is run again in a rebuilt
environment. What is missing is installed and built again; `records/2026-12-08-emulation-in-the-cloud-environment.md` lists
the packages, the steps and the time each takes (about twenty-five minutes in all, most of
it two kernel builds). Nothing that matters may exist only there: a result is committed and
pushed before the work is put down.

## How a change to the design is made now

One dated entry under "Changes after the sign-off" in `DECISIONS.md`: the decision, its
reason, what it replaces, who was asked. The living pages are brought into line. Version
3.4.5 is not reissued.

## Names used here

Short identifiers are used across this repository by several hands, and a name that means
two things has already caused mistakes. These are this sub-project's own; since
2026-12-09 each has a form no other page of the repository uses.

| form | is | where it is kept |
|---|---|---|
| `DEC-01` to `DEC-48` | a decision of the signed design (`DEC-17` is "D17" of version 3.4.5 and of the review pages) | `DECISIONS.md` |
| `DEC-O1` to `DEC-O8` | a question the decisions leave open on purpose ("O1" to "O8" there) | `DECISIONS.md` |
| `OQ-01` to `OQ-18` | an open question of the plan ("Q1" to "Q18" of earlier pages) | `PLAN.md` |
| `TK-X02`, `TK-K03` | a task of the first prototype ("X-02", "K-03" in the reviews of 2026-12-08) | `TASKS.md` |
| `BD1` to `BD4` | a test boundary: controller to kernel; daemon and audio; USB transport; real hardware ("D1" to "D4" of section 9 of the signed text) | `PLAN.md` |
| `X1`, `K1`, `H2`, `K3a` | an iteration of the plan; a stream letter and a number. `X1` here is the testbed iteration, not the main project's off-topic issue X1 | `PLAN.md` |
| `X1-b` | a card of the sketch in the signed text, mapped to tasks in `TASKS.md` | `TASKS.md` |
| `F-001`, `L-01` | a fact and a lead of the fact register | `FACTS.md` |
| `DD-0001` | a candidate defect found by this sub-project | `REGISTER.md` |
| `P1` to `P12` | a property the suite checks | the signed text, section 4 |

The signed text and the review pages keep the names they were written with; the
equivalences above are how they are read.

## Limits that stand

- Nothing is sent to an upstream, and nothing touches the laptop or real hardware, without
  the operator's word for that thing.
- This sub-project's branch only; no change to the main project's pages.
- No real device addresses, no keys, no transcripts in any page.
