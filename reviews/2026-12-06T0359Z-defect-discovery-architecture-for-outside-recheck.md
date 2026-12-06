# The defect-discovery suite for the Linux Bluetooth stack: architecture after your reviews, for a recheck (2026-12-06)

**To the reviewer.** On 5 December you received a vision document, "Finding whole classes
of defects in the Linux Bluetooth stack", and six of you answered (referred to below as
reviewers 1, 2, 3, 6, 8 and 9). This document is the architecture that results. It is
self-contained: you need neither the vision nor any repository to read it.

We ask three things:
1. **Did we take your points correctly?** Section 2 lists each point, who made it, and what
   we did with it, including the ones we did not take and why.
2. **Does the architecture conflict with itself or with something you know?** Sections 4
   to 9.
3. **Is the pilot a fair test of the idea?** Section 10.

The specific questions are in section 13. Nothing described here has been built or run.
Labels such as `BT-9` are the project's own names for defects it found; each is explained
where it is used.

## Contents

1. What changed since the vision, in one page
2. Your points and what we did with them
3. What is claimed and what is not
4. The fault model
5. The architecture: components and what each reuses
6. The data: contract, scenario, trace, verdict, coverage cell (with a worked example)
7. The perturbation engine: checkpoints, perturbations, bounds, campaigns
8. Oracles
9. Execution lanes
10. The pilot, and the rule that decides what follows
11. What is deliberately left out for now
12. Where you disagreed with each other, and risks we accept
13. Questions for the recheck

## 1. What changed since the vision, in one page

| the vision said | this architecture says |
|---|---|
| a classification **tree** by "which assumption failed" | a **fault model in six independent facets**; the tree's leaves survive only as labels |
| "find **every member** of each class" | **exhaustive only within a declared bound** (for example every single perturbation at every checkpoint of one named procedure); no general promise |
| five separate "walkers" | **one perturbation engine**; the walkers are policies over it |
| seven common invariants | **twelve properties**, among them liveness, conservation and correlation; plain equality between layers is gone |
| pass or fail | **seven verdicts**, and a pass counts only with four witnesses |
| build order starting with a whole-stack coverage report and ending with random sequences | **cheap finders first** (instrumentation sweep, variant analysis), then **a one-week pilot** that decides whether the engine is built at all |
| a new USB device emulator, a new scripted peer, new allocation-failure machinery | **existing tools tried first**, each on one concrete need |
| static typing "finds `BT-21` and `BT-30`" | **wrong for `BT-21`**: a timeout mapped to "authentication failed" is a valid value of the right type. Typing is kept for the `BT-30` kind only; mappings need a contract |
| "no sound server in any test" | **wrong as written**: the sound server's own tree runs streaming tests on the Bluetooth daemon's test environment. The gap is generated faults and stronger oracles there |
| "about seventy-five fixes a month" as a base rate | **patch throughput only**; history gives the distribution of defects found and fixed, not of defects present |
| the suite as a finder of defects | two goals rank above the count: **prevention** (a change that deletes a class) and **not costing reviewers more time than is given back** |

## 2. Your points and what we did with them

"Taken" means it is in this architecture; the section is given. "In part" and "not taken"
carry the reason. Where a point was a factual correction, we checked it in the sources.

### 2.1 Points made by most of you

| # | point | made by | status | where |
|---|---|---|---|---|
| 1 | The tree mixes mechanism, trigger, place, consequence and origin; use independent facets (Orthogonal Defect Classification as precedent, CWE as cross-reference) | all six | taken | 4 |
| 2 | Security and scale are properties or campaigns, not branches | all six | taken | 4, 7.4 |
| 3 | The seven invariants are unsound as written; add liveness and conservation; replace "all layers equal" by a stated relation | all six | taken | 8 |
| 4 | Type separation cannot find a wrong but well-typed mapping | 2, 3, 8, 9 | taken; checked in the kernel source | 1, 8 |
| 5 | Reuse what exists: scriptable peer, second controller model, kernel USB gadget emulation, per-task allocation failure, the kernel's static tools | all six | taken, each as a trial first | 5.3 |
| 6 | A 2026 state-guided fuzzer already covers crash finding in this host stack; do not rebuild it | 1, 2, 3, 6, 8 | taken | 3, 5.3 |
| 7 | Variant analysis of the known defects first | all six | taken | 10.1 |
| 8 | Reorder: coverage report not first, sequence generation not last, one thin vertical slice | 2, 3, 6, 8, 9 | taken | 10 |
| 9 | Rediscovering known defects is a floor; add fixed-tree controls, held-out cases, seeded mutations, false-positive rate | 2, 3, 6, 8, 9 | taken | 10.3 |
| 10 | Fix history is observed-and-fixed, not prevalence; one record per root cause, read by a person | all six | taken | 10.1 |
| 11 | A pass must be witnessed; more verdicts than two | 2, 3, 9 | taken | 6.4 |
| 12 | Simulated time is not schedule control; data races need a separate multi-CPU lane | 2, 3, 6, 8, 9 | taken | 9 |
| 13 | Report by root cause in small pieces, with the detector or test | all six | taken | 5.2 (register), 11 |
| 14 | The dummy USB host controller has no isochronous transfers, so the voice path cannot be reached that way | 3, 6, 8, 9 | taken; checked in the kernel source | 5.3, 11 |

### 2.2 Points made by one or two of you

| # | point | made by | status | where, or why not |
|---|---|---|---|---|
| 15 | One engine, one trace format, one reducer | 3, 6 | taken | 5, 7 |
| 16 | Prevention first: ask whether an API or type change deletes the class | 6 | taken as a rule of triage | 3 |
| 17 | Review time is the constraint; small batches; test other people's patches | 6 | taken as a goal; the second half is for after the pilot | 3, 11 |
| 18 | Metamorphic relations where no expected value exists | 2, 3, 6, 8, 9 | taken | 8 |
| 19 | Field replay: a capture of a real failure becomes an emulator script | 2, 6 | taken, after the pilot | 11 |
| 20 | Data plane: a known signal sent must arrive | 2, 8, 9 | taken as a property; first use after the pilot | 8, 11 |
| 21 | Correlation and generations: an old completion must not touch a new incarnation | 2, 9 | taken | 4, 8 |
| 22 | Debug-objects options turn a timer-against-free race into a deterministic report | 6 | taken | 9, 10.1 |
| 23 | A git query for backports whose follow-up fix is missing | 6 | taken | 10.1 |
| 24 | Runtime-verification monitors in the kernel | 3, 6, 9 | in part | offline trace monitors first; in-kernel monitors only if an oracle proves stable |
| 25 | Small formal models (connection reuse, cancellation against completion) | 2, 6, 8, 9 | in part | one model, after the pilot, for the procedure the pilot finds hardest |
| 26 | Learn state machines from the implementation instead of writing them | 6 | in part | as a cross-check only: a learned model contains the bugs |
| 27 | An acceptance matrix on paper before anything is built | 6 | taken | 10.1; a first draft is in 10.4 |
| 28 | Executable behavioural contracts as the central abstraction | 2, 8 | taken, narrowed | 6.1: per procedure, at the boundary only, few |
| 29 | Do not build a second Bluetooth implementation | 3, 8, 9 | taken | 6.1, 8 |
| 30 | Three campaigns with different oracles: valid-but-awkward, known deviations, hostile | 9 | taken | 7.4 |
| 31 | A per-command applicability table instead of "every command times every code" | 3, 8, 9 | taken | 7.2 |
| 32 | Store the materialised action list, not only the seed | 2 | taken | 6.2 |
| 33 | Separate research framework from small native upstream tests | 2, 9 | taken | 5.1 |
| 34 | Cross-fidelity runs: the same scenario on emulated HCI, emulated USB, hardware | 2 | taken in the data model, not built | 6.2, 11 |
| 35 | An eight-axis defect model; a dozen-file evidence bundle per finding | 2, 8 | **not taken** | too much for a small project to keep filled; six facets, and a bundle of what a replay needs |
| 36 | Capture-recapture to estimate how many defects remain | 6 | **not taken yet** | interesting; needs an independent finder to compare with |
| 37 | Mutation of the peer (swallow the event a test depends on) to find tests that cannot fail | 6 | taken | 10.3 |
| 38 | Constrained covering arrays for quirk combinations | 2, 3, 8, 9 | taken, after the pilot | 11 |
| 39 | Suspend is not an ending; allocation failure and edge values are triggers | 9, 6 | taken | 4 |
| 40 | Negative claims must be scoped to the trees inspected | 9 | taken | 3 |

If a point of yours is missing from these tables, we missed it; please say so.

## 3. What is claimed and what is not

**Claimed.** For declared procedures, configurations, perturbations and bounds, the suite
generates adverse histories, checks stated contracts on them, and produces replayable
evidence of what was covered and of each violation.

**Not claimed.** That every member of a class is found; that the stack is covered; that a
clean run shows absence of defects.

**Its own ground.** Behaviour that is wrong without a crash (wrong status, lost error,
stale state, no progress); failure from the layer below; endings and recovery; stories
across layers. Crash finding from malformed input is the existing fuzzers' ground.

**Two rules of conduct.** For each class, ask first whether a change of interface or type
would make it impossible. And measure what the suite costs reviewers: confirmed findings,
false alarms, hours of triage per finding.

**Scope of our statements about what exists.** We inspected the Bluetooth daemon's tree and
the kernel's Bluetooth tree of late November 2026, and the sound server's tree for one
question. Statements of absence hold for those trees only.

