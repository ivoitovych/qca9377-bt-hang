# The defect-discovery vision: six outside reviews, findings checked (2026-12-06)

**What was reviewed.** `reviews/2026-12-05T1718Z-bluetooth-defect-classes-and-test-suite-vision-for-outside-review.md`,
sent as a self-contained text. Reviewers 1, 2, 3, 6, 8 and 9 answered on 2026-12-06;
reviewer 7 gave no review. Only findings are recorded here; the full texts are kept
privately. Each factual correction was checked against the upstream sources before being
accepted; what was not checked is marked. The reviewers' opinions are weighed, not taken as
orders. The resulting changes to the design are in
[`bt-defect-discovery/design/part-4-design-after-outside-review.md`](../bt-defect-discovery/design/part-4-design-after-outside-review.md).

## 1. The verdict, in one paragraph

All six say: pursue it. All six also say: not as written. The direction (generate adverse
sequences systematically, judge them by stated contracts, account for what is not covered)
is judged sound and, for this stack, new. The classification tree, the seven invariants,
the order of construction and several "to build" items are judged to need change, and the
reviewers agree with one another to an unusual degree on what the changes are.

## 2. Where the reviewers agree (five or six of six)

| # | finding | reviewers | accepted? |
|---|---|---|---|
| A1 | **The tree mixes several axes** (mechanism, trigger, place, consequence, origin). One defect belongs to several branches, so branch counts overlap. Keep the vocabulary, store independent facets. Orthogonal Defect Classification (IBM, 1992) is the established precedent; CWE is a useful cross-reference | all six | **yes** |
| A2 | **Security and scale are not branches** but properties or campaigns that apply to every scenario; "change" is origin, not mechanism | 1, 2, 3, 6, 8, 9 | **yes** |
| A3 | **The seven invariants are not sound as written.** "Exactly one reply", "every layer reports the same state", "nothing remains", "identical runs" each need a narrower form; **liveness** (every accepted procedure ends within a bound) and **conservation** (credits, references, pending counts return to baseline) are missing | all six | **yes** |
| A4 | **Static type separation does not find `BT-21`.** A timeout mapped to "authentication failed" returns a valid status of the right type; only a contract on the mapping finds it. Typing finds `BT-30`'s kind | 2, 3, 8, 9 (6 by implication) | **yes; the vision's sentence was wrong** (checked, section 4) |
| A5 | **Several things marked "to build" exist:** a scriptable peer (Bumble), a second virtual controller (RootCanal), USB device emulation in the kernel (Raw Gadget with the dummy host controller), per-call allocation failure (`fail-nth`), typed status codes in another subsystem (the block layer's), semantic patches run by the kernel's own tooling | all six | **yes, each to be tried before anything is written** |
| A6 | **A 2026 academic fuzzer (FuzzBT) already does state- and configuration-guided fuzzing of the Linux Bluetooth host stack** and reports 18 new bugs. Crash finding by fuzzing should be reused, not rebuilt; the suite's own ground is behaviour that is wrong without crashing, failure from below, endings, and cross-layer stories | 1, 2, 3, 6, 8 | **yes** (the paper was not read by us; reported numbers are the authors') |
| A7 | **Variant analysis first.** Searching the tree for siblings of the known defects is the cheapest source of findings; Coccinelle for shapes, Smatch for value flow, Sparse for types | all six | **yes** |
| A8 | **The order is wrong.** The coverage report should not come first and the random sequence generator should not come last. Start with what finds defects using what exists, then one narrow vertical slice with every layer of the design in small | 2, 3, 6, 8, 9 (1 keeps the report first) | **yes** |
| A9 | **Rediscovering known defects is a floor, not a gate.** Add: the fixed tree passes; held-out historical defects not used in the design; seeded mutations; false-positive rate | 2, 3, 6, 8, 9 | **yes** |
| A10 | **Fix history gives the distribution of defects found and fixed, not of defects present.** One record per root cause, read by a person, two raters on a sample; use the `Fixes:` graph for latency and for fixes of fixes | all six | **yes; the vision's "seventy-five a month" is patch throughput, nothing more** |
| A11 | **A pass must be witnessed.** A case counts only if the precondition was reached, the fault was injected, the target met it, and the assertion ran. More verdicts than pass and fail are needed | 2, 3, 9 (6, 8 in part) | **yes** |
| A12 | **Simulated time is not schedule control.** It makes protocol timing exact; it does not enumerate CPU interleavings. Data races need a separate multi-CPU lane and give up determinism | 2, 3, 6, 8, 9 | **yes** |
| A13 | **Report by root cause in small reviewable pieces; keep the class as internal organisation and as context.** Ship the detector or test with the fix | all six | **yes** |

## 3. New ideas worth taking (from one or two reviewers each)

- **One perturbation engine, not five walkers** (3, 6): a scenario is precondition,
  procedure, checkpoint, perturbation, permitted outcomes, cleanup; the "walkers" are
  policies over one engine with one trace format and one shrinker.
- **Prevention before enumeration** (6): for each class ask first whether an API or type
  change deletes it. Typed status, one ownership rule for deferred work, one teardown path.
- **Review time is the scarce resource** (6): reproducible fuzzer reports against Bluetooth
  wait for years; our own SCO series waited six weeks. So: small batches, and give review
  time back by running the suite on other people's patches. (The open-report counts were
  not re-read by us.)
- **Metamorphic relations** (2, 3, 6, 8, 9): add-then-remove equals nothing; power off and
  on equals a fresh start; an unrelated second adapter changes nothing. They give a verdict
  where no expected value is documented.
- **Field replay** (2, 6): turn a capture of a real failure into an emulator script. Each
  deviant headset becomes a regression case without hardware.
- **Data plane** (2, 8, 9): "connected" and "transport acquired" are not audio. Send a known
  signal and check that it arrives.
- **Correlation and generations** (2, 9): an old completion must not touch a new
  incarnation of a connection or request.
- **Debug-objects options** (6): the kernel can report an armed timer or queued work inside
  memory at the moment it is freed, which turns a race into a deterministic check.
- **A backport query without running anything** (6): per stable line, commits present whose
  mainline `Fixes:` follow-up is absent.
- **Runtime verification monitors** (3, 6, 9): the kernel can check a trace against a small
  automaton; a monitor accepted there also runs under the fuzzer.
- **Small formal models for the hardest procedures** (2, 6, 8, 9): model connection reuse
  or cancellation against completion, and turn counterexamples into tests.
- **An acceptance matrix on paper first** (6): each known defect against the generator and
  oracle that should find it, and whether emulation can reach it at all.

## 4. Factual corrections, each checked

| claim | checked how | result |
|---|---|---|
| `BT-21` cannot be found by type separation | bluetooth-next `cf357cfc02`, `net/bluetooth/mgmt.c`, `mgmt_errno_status()`: `case -ETIMEDOUT: return MGMT_STATUS_AUTH_FAILED;` | **confirmed.** Both sides of the mapping have the right type; the meaning is wrong |
| "No sound server in any test" is too broad (3, 8) | PipeWire `20128216d` (2026-11-22): its CI pins a BlueZ commit, `pytest-bluezenv` and a functional-test kernel image, and the tree has `test/bluezenv/test_streaming.py` | **confirmed in substance:** streaming tests with the real kernel, daemon and sound server exist, **in PipeWire's tree** |
| The same, as "BlueZ has `test/functional/test_pipewire.py` since March 2026" (8) | BlueZ master `1adfe662e` (2026-11-18): thirteen modules in `test/functional/`, none of that name, and nothing there names the sound server | **not confirmed** for the BlueZ tree; the reviewer's point stands through PipeWire's tree |
| The dummy USB host controller has no isochronous transfers (3, 6, 8, 9) | mainline `drivers/usb/gadget/udc/dummy_hcd.c`: "The emulation does not include isochronous transfers!" | **confirmed.** It matters: the voice path over USB is isochronous, so `CO-20`/`CO-21` cannot be reached that way |
| Helpers for status conversion already exist (6) | same tree: `bt_to_errno()`, `bt_status()` in `lib.c`; `mgmt_status()`, `mgmt_errno_status()` in `mgmt.c`; no `__bitwise` type in the Bluetooth headers | **confirmed** |
| `BT-17` should not found a "firmware" class unless isolation shows firmware (9) | not checked here | fair; the vision took the project's label. Marked provisional |
| `CO-38` is not identifier reuse; `BT-21` is not a late answer (9) | by reading the vision's own descriptions | **accepted:** both were placed loosely. `CO-38` is a set/count confusion; `BT-21` is a wrong mapping |
| "No generation of cases" and "no automated test of the USB driver" are too broad (9) | the vision itself lists the fuzzer, which generates; its USB descriptions were not inspected | **accepted as wording:** the claims hold for the inspected tester suites only |

**Not checked by us** (taken as the reviewers' statements): FuzzBT's and VirtFuzz's results;
the capabilities of Bumble, RootCanal, BSWorld, AutoPTS and the automata-learning tools;
the counts on the fuzzer's public Bluetooth page; the cited studies' figures. Each tool is
to be tried on one concrete need before the design depends on it.

## 5. Where the reviewers disagree with each other, or we with them

- **Coverage report first, or not.** Reviewer 1 keeps it as the first step; 2, 6, 8 and 9
  move it down ("a table of gaps finds nothing"; a whole-stack inventory may need a new
  shape after the first generator). *Taken:* a small coverage record per slice from the
  start, the whole-stack report when it comes with tests that fill rows.
- **How much to model.** Reviewers 2 and 8 make executable behavioural contracts the
  central abstraction; 3 and 9 warn against a second Bluetooth implementation and want
  contracts only at the boundary; 6 would learn state machines from the implementation
  instead of writing them. *Taken:* contracts per procedure, at the boundary, few; learned
  or mined state as a cross-check, never as the only oracle (a learned model contains the
  bugs).
- **Whether the walkers are the core.** Reviewer 6: build them, they exist nowhere.
  Reviewer 1: a narrower investment (fuzzing, two or three formal models, variant analysis)
  may capture most of the value. *Taken:* the one-week pilot decides, by a rule fixed in
  advance.
- **Type separation.** Reviewer 6 calls it the strongest item of the plan (it deletes a
  class); 2, 8 and 9 say: an out-of-tree checker experiment first, no broad annotation patch
  until its yield is shown. *Taken:* the data-flow query and a checker experiment first.
- **Where we do not follow.** Reviewer 2's eight-axis model and reviewer 8's eight
  dimensions are richer than a small project can keep filled; we take five facets
  (reviewer 6's cut) plus consequence. Reviewer 2's evidence bundle of a dozen files per
  finding is reduced to what a replay needs.

## 6. Corrections to the vision document

The vision stays as sent. These are its known errors, so that nobody builds on them:

1. Section 6, "this alone finds `BT-21` and `BT-30` and all their siblings": false for
   `BT-21` (A4).
2. Section 2, "a sound server in any test" under "does not exist": too broad (section 4).
3. Section 2, "any generation of cases": holds for the tester suites, not for the fuzzer.
4. Section 5.1, "about seventy-five fixes a month": tagged patch throughput in one
   interval, not a defect rate; keyword groups overlap and cannot be read as shares.
5. Section 4, leaves 1.3 and 2.4: `BT-21` and `CO-38` do not show what the leaves say.
6. Section 6, the seven invariants: superseded by part 4 of the design.
7. Section 7, the order of construction: superseded by part 4.
8. "Find every member of a class" as a general promise: withdrawn. What can be claimed is
   exhaustive exploration of a *declared bound* (for example every single perturbation at
   every checkpoint of a named procedure).

## 7. For the operator to decide

1. **The one-week pilot** (part 4, section 8): whether to run it, and on which machine.
2. **Whether the design may depend on tools from outside** (a scriptable peer, a second
   controller model), each after a trial.
3. **The check of the vision's section 3** against the issue register is still owed by the
   maintainer; reviewer 9's doubts about `BT-17` and reviewer 6's request for an acceptance
   matrix both need it.

## Limits

One pass over about forty thousand words of review. The agreement table counts a reviewer
as agreeing when the point is made in their own words; borderline cases were not counted.
Checks were made on the stored upstream trees of late November; no tool named by a reviewer was installed or run.

---

Complete as of 2026-12-06, not edited afterwards.
