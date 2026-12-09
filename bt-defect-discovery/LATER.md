# Kept for later: the operator's considerations after the sign-off, and the reviewers' closing remarks

**What this page is.** Notes, not decisions. Nothing here changes the design that was
signed off on 2026-12-08 (`DECISIONS.md`; version 3.4.5 in `reviews/`). Each item says
what was said, how it stands against the signed design, and what it would take to act on
it. An item leaves this page when it becomes a dated decision in `DECISIONS.md` or an
iteration in `PLAN.md`, on the operator's word.

**Nothing of the suite is built or run.**

## 1. The operator's considerations of 2026-12-08

### 1.1 The architecture should be agile: a change must stay local

**Said:** if something is found that should change the architecture, the change should
have a local effect and not bring the rest down like a house of cards. This was meant
from the start and not stated.

**How the signed design stands.** Most kinds of change are local by construction:

| a change of this kind | touches | because |
|---|---|---|
| a new stream (another layer, another technique) | its own seed, its own private parts, one more profile to qualify | streams build and run on pinned versions and share almost nothing (DEC-30, DEC-32, DEC-21) |
| a clause of a contract, or a row of the status table | that contract's next revision; old results are judged again, not rewritten | DEC-13 |
| the isolation mechanism | the testbed profile and its probes; no part depends on which mechanism it is | DEC-27, DEC-28 |
| the record's fields | stream K only, until a second stream writes a trace | DEC-22 |
| a check | the stream it lives in | DEC-23 |
| a seed replaced by a better one | that stream's first iterations | DEC-32 |
| an interface between parts | its users, counted at each iteration | DEC-19, DEC-47 |

Two kinds of change are not local, and should not be made to look so:

- **A rule of evidence** (DEC-04 to DEC-09: the code is not the judge; marks of authority; a pass
  is witnessed; results per property; the fact register). These are few on purpose, and
  every result ever recorded leans on them.
- **The one long text.** The design itself is modular; its 43,000-word statement is not.
  The ballot on 3.4.3 and the two rechecks found about thirty-five places where one
  sentence had not caught up with a corrected decision elsewhere. That is the house of
  cards the operator means, and it is in the document, not in the design.

**Decided by the operator, 2026-12-08:** not a requirement. A constant consideration, kept
in view in `BRIEF.md`; and changes are made as dated entries in `DECISIONS.md` ("Changes
after the sign-off"). What was proposed:

1. Record agility as a requirement beside development locality (a candidate decision DEC-49):
   *a change to the design is made in one place, with its reason, and what it touches is
   named before it is made.*
2. From now on a change is one dated entry in `DECISIONS.md` (the decision, the reason,
   what it replaces, who was asked), with the living pages brought into line. Version
   3.4.5 stays what it is, the text that was signed; it is not reissued for each change.
   Reviewers are shown the entry and an iteration's record, not a new whole text.

### 1.2 Classes of defects from other people's fixes

**Said:** the classes so far come from the defects this project found. Others contribute
to the same stack all the time; a few dozen or a few hundred of their recent fixes may
show classes this project never met.

**How it stands.** The idea is in the signed plan in a narrower form: "a sample of thirty
to fifty defects fixed upstream by others, drawn by a written rule" (`PLAN.md`, not
started), and decision DEC-34 asks for a control chosen by someone else before any claim
beyond calibration. The main maintainer has offered to draw that sample. What the operator
adds is a second use of the same material: not only as controls, but as a survey of
classes.

**What is at hand** (counted by pattern matching in the trees stored for the fact
register; a lead, not a register row):

- kernel, Bluetooth tree: 174 commits carrying a `Fixes:` tag in `net/bluetooth` between
  2026-08-05 and 2026-11-20 (the stored history starts there);
- BlueZ: 322 commits of 2026, up to 2026-11-18, whose message mentions a fix, out of
  1,007.

**The one constraint is the order.** A fix that has been read in order to design a class
or a check is spent as a blind control: the suite would be recognising what it was built
around (DEC-34). So:

1. someone other than the author of the suite draws the withheld controls first, by a
   written rule, and they stay unread;
2. only then is the rest surveyed.

**Decided by the operator, 2026-12-08: kept for later,** until the technique and the tools
exist; what is known to bear fruit is this project's own defects, and that is where to
start. What was proposed: **an iteration H5, "what others fixed".** Reading only;
it needs no testbed and can run beside X1.

| | |
|---|---|
| starts from | the fixes above, minus the withheld draw |
| adds | for each fix, the same facets as the table of known defects (H2): the requirement violated; the trigger; the boundary and layer; how it was found, as far as the commit says (a fuzzer; a user's report; review; a test); whether an order of events or a scheduling window is needed |
| question | which classes appear there that are absent from this project's corpus, and which of the planned streams could reach each |
| leaves | the table; a short list of classes new to us, each with one commit as its example; candidate seeds and controls |
| stop | after the first fifty: if they add no class, the next fifty are not read |

It splits into small cards of one form (a batch of commits, one row each), which is the
kind of work that can be given out cheaply. What a class *is* stays a judgement of the
sub-project's owner and is not given out (DEC-33).

**Cautions.** A commit message describes the fix, and often not the trigger. `Fixes:` tags
favour regressions. Fixes found by the kernel fuzzer are mostly crashes, which is the
fuzzers' ground (DEC-01) and will be over-represented.

### 1.3 The whole stack: kernel, userland, user interface

**Said:** the suite was imagined in parts, one for the kernel, one for userland (daemons,
services, tools), one for the user interface. The design seems to be about the kernel
only. The kernel is the first target of contribution, so the scope is not to be widened
now; but the thought should not be lost, and nothing in the design should stand in the way.

**The impression is right, and the numbers support it.** The main project's issue register
(`docs/issues.md`) counts about sixty-five problems: twenty-five `BT` (kernel and
controller), five `M` (mesh), thirty-one `U` (userspace and desktop audio), four off-topic.
So nearly half of what was met was above the kernel, and the eleven BlueZ commits accepted
upstream are userland too. By their one-line descriptions (a reading by title, not checked
against each entry):

| layer | entries | examples |
|---|---|---|
| the Bluetooth daemon | about nine (`U9`, `U18`, `U22` to `U27`, `U29`) | "Connected" shown after a Connect that connected no profile (`U18`); a codec switch arriving while a Close is pending frees memory twice (`U22`); use of freed objects at exit (`U23`, `U24`) |
| the sound server and its session policy | about nine (`U3`, `U7`, `U11`, `U12`, `U14`, `U15`, `U17`, `U20`, `U30`) | a microphone opened while music starts loses the music profile (`U12`); gains sent outside their range (`U30`) |
| the desktop's panels and session services | about eight (`U1`, `U4`, `U6`, `U13`, `U16`, `U19`, `U21`, `U31`) | the device search stops for good after one failed Connect (`U16`); a level meter that stays dead (`U19`) |
| a command-line tool | one (`U28`) | a trace tool writing past a buffer |
| devices, or not placed | the rest | |

**What the signed first wave covers of this:** streams K, T, Q and S are kernel; stream H
is knowledge; stream A reaches the sound server through the whole stack. The daemon's own
defects appear in the design only as rows of the acceptance matrix with a boundary and no
stream, and as the "sanitizers on daemon and testers" item of the instrumentation sweep.
The user interface does not appear at all.

**Why this does not break the design.** The unit of extension is the stream. A stream has
its own seed, its own private parts and its own qualified profile, and shares only the
vocabulary of properties, the fact register and the probes. The rules of evidence apply as
they are: the daemon's documented D-Bus interface is a `[doc]` authority exactly as the
management protocol is. The properties already include the ones these layers need:
truthful success (P3: "Connected" with nothing connected), consistency across layers (P8),
recovery (P10), a signal that really arrives (P12).

**Two candidate streams, for later.**

| | stream D: the daemon at its D-Bus interface | stream U: the user interface |
|---|---|---|
| ground | wrong answers, stuck state and lifetime errors of the daemon, between the kernel's management interface below and its clients above | what a panel, a session service or the command-line client shows and does, against what the daemon and the sound server report |
| seed | upstream's functional suite (thirteen modules, F-066); the main project's own test for the lost music profile; sanitizer runs of the daemon, if the main project's records show that this is how `U22` to `U27` were found (not read for this page) | none known yet. Candidates: the command-line client driven by script; a panel driven through the desktop's accessibility interface |
| typical check | P3 and P10 at the D-Bus boundary; a sanitizer silent on endings (close, removal, exit) | P8: the interface's state against the stack's (most of the eight entries above are of this form) |
| upstream | BlueZ, where the project already contributes | the desktop's projects, with their own rules for reports |
| could start when | the audio environment's profile is qualified (the same several-machine environment), or on the operator's word | a trustworthy view of the daemon's and the sound server's state exists to compare with. Stream D would give one; existing interfaces and tools may already do, in which case stream U need not wait for stream D (reviewer 2) |

Neither is started or designed further. The operator's decision of 2026-12-08: go through
what is planned first.

### 1.4 A project of its own, one day

**Said:** the sub-project may one day be split off, because it may have a value of its own.
Not now.

**What a split would take:** everything under `bt-defect-discovery/`; the pages in
`reviews/` whose names contain `defect-discovery` (twenty-five today); and the facts read
from the main project's records (F-110 to F-118), which would become references to another
repository. To keep that cheap, the sub-project takes nothing from the main tree except by
a named pointer, which is already how it is written.

### 1.5 An archive inside the sub-project

**Said:** earlier versions and intermediate material could go into an archive directory in
the sub-project, so that they are out of sight when working.

**Opinion.** Yes for the sub-project's own superseded pages; no for the pages in
`reviews/`.

- `design/part-1` to `part-3` are the vision as first written. They are superseded by the
  living pages and by version 3.4.5, and can move to `archive/` with a short page saying
  what each was and what replaced it.
- `design/part-4` is the dated log of what changed when. It is not superseded; it is the
  sub-project's history and stays (it could be renamed to say so).
- The pages in `reviews/` belong to the main project's directory and follow its rule: dated,
  written once, never edited, linked by name from many pages. Moving them would break links
  in pages the sub-project does not own. What helps there is an index: which three pages to
  read, and that the rest is history.

**Done 2026-12-08, as the operator decided:** all four design pages are in `archive/`, each
name ending in `-backup-` and the time it was put away; the dated log continues as
"Changes after the sign-off" in `DECISIONS.md`. What was proposed:

```
bt-defect-discovery/
  README.md      what this is; what to read; how to publish
  PLAN.md  COMPONENTS.md  DECISIONS.md  FACTS.md  REGISTER.md  LATER.md
  contracts/  tools/
  HISTORY.md     (today design/part-4: the dated log)
  archive/       the vision, parts 1 to 3, with a page saying what replaced each
```

### 1.6 Other ways to run, kept open (2026-12-08)

**Said:** for the first development emulation is enough, and under emulation the isolation
problem is largely solved; it comes back when the suite is run with hardware virtualisation
on a real machine, or on real hardware. That way must stay open without a costly rework.
A guest with several processors is also wanted one day, not now.

**How it stands.** Decided and recorded (`DECISIONS.md`, "Changes after the sign-off";
`TASKS.md`, "Where it runs"). What keeps the way open: a kernel is a parameter of a
profile; a profile is a directory with a version and its own probes; the probe convention
and the judge do not know which profile they serve. A profile on a real machine adds its
probes from the full table and changes nothing else. A guest with several processors needs
a launch that differs from upstream's runner (F-124); the main project has such a launch.

**Two cautions from the reviewers, for when the time comes.** That a change of mechanism is
local holds only while the profile's interface and what it promises stay the same; how far
it really travels is to be counted (reviewer 2). And a split into a project of its own
needs the things that run, not only the pages: reproducers, patches, fixtures (reviewer 2).

## 2. The reviewers' closing remarks that bear on the work

The full texts of every round are kept privately. These are the remarks from the last
rechecks that an iteration will need, with where each applies.

| from | remark | applies to |
|---|---|---|
| 1 | a base log that already contains the observer's call shows that the base was not recorded on the unmodified tree | the acceptance of card K1-a |
| 2 | three claims are different: an event was observed; two paths corroborated it; a boundary was complete enough to establish absence. The third does not follow from the first two | any iteration that claims absence or uniqueness (K4 on) |
| 2 | whether the split into small tasks is economical is now a matter of measurement on completed packages | the record of every iteration: parts edited, changes outside a card, cost of an accepted package |
| 3 | the real points of sequence in the first wave are three, and all explicit: X1-a before any qualification; K1-a's base before K1-b is built in; the pinned example record before K1-b | the first cards |
| 3, 8 | the client library's log of received replies exists only in the tester's debug mode; the record says the mode was on and keeps the output | card K1-b |
| 6 | the disposable machine that X1-a needs is itself a candidate boundary; inside it even the user-mode runner is confined from outside | X1, decision DEC-28 |
| 6 | two sockets opened by one process are told apart in the monitor's records by the order of their opening | card K1-b |
| 6 | K4's mutant counts by a change of an observation (replies seen by both observers, one to zero), and the witnessed mutated path carries the causal claim | K4 |
| 7 | the first accepted cards and the cost of merging them will show how well the split holds | after the first wave |
| 8 | the functional control of the transport profile must be a transport case | card X1-d, when written out |
| 8 | a new file for stream K and a sibling program for stream Q can still meet in upstream's one build file for the testers (F-073) | the first cards of K1 and Q1 |
| 2, 3, 6, 7, 8 | the next thing to review is an iteration's record with its evidence, not a text | from now on |

## 3. What reviewers are shown next

The record of an iteration, in the form `PLAN.md` gives it: the question, the prediction
and the stop condition as written beforehand; what was run, in which qualified profile;
the results per property with their evidence; which ending it reached; what it leaves.
