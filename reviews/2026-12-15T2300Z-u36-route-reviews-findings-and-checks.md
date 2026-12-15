# U36: the reviewers on the route (finished work, not a question), their cross-review, and where the work stands

After the experiments of 2026-12-15 six reviewers (1, 2, 3, 6, 7, 8) had advised a question to the linux-bluetooth
list before any patch. The project's owner disagreed: the research, the experiments and the testing are the
contributor's homework, and a maintainer should receive finished work with its reasoning, not a task. The six
were asked again and then read each other's answers. Their texts are kept outside this repository. They are
opinions, weighed here. Nothing is sent upstream.

## 1. What they say now

All six withdraw "ask first". Agreement after a reversal is weak evidence by itself (three of them say so: the
first unanimity rested on one shared, unexamined aim, to spare the contributor wasted work; the second follows
the owner's own argument). What is worth keeping are the qualifications they add, which hold up without the vote:

| Qualification | From | Taken |
|---|---|---|
| **One solution goes upstream**, not a menu; the alternatives appear in the cover letter as results, a few lines each | 1, 2, 3, 6, 7, 8 | Yes. Comparing candidates is our work |
| **"Complete", not "final" or "inevitable".** A deliberate reconnect from the headset and an automatic one are the same page at the link level; which of the two wishes wins is a policy choice no experiment derives. And the maintainer may know a plan that is in no tree | 1, 3, 6, 7, 8 | Yes |
| **The homework stays in the repository; the mail is short.** Cover letter for a few minutes' reading, the series for the code, the evidence only for a disputed point | 6, 7, 8 | Yes |
| **A finished, tested patch can be marked RFC** when it changes what an existing call means: the policy is the maintainer's to take or refuse, the design work is not left to him. A small fix in an existing path would be an ordinary patch | 1, 2, 3, 6, 7, 8 | Yes; decided when the patch exists |
| **Make refusal cheap too:** the argument as a short chain of numbered steps, so that the maintainer can name the first one he does not accept | 7 | Yes, for the cover letter |
| **A stop rule:** do a further piece of work only if its result could change what is sent, or a safety property of it | 3, 6, 7, 8 | Yes, as the reasoning for what follows; not as a ban on anything |
| **Asking early can still be right** where the uncertainty cannot be resolved by us, or where a large change (a new kernel command, a new D-Bus method) would cost the maintainer more to review than a short question | 6, 7, 8 | Yes. Not the case here unless the small designs fail |
| **Fix the criteria before comparing candidates,** so that the comparison does not become a defence of the first one built | 2, 7 | Yes: section 3 |
| **A standard for "ready":** would we merge and maintain it ourselves if the subsystem were ours | 3 | A good test; adopted as a question to ask, not as a rule |

One reviewer (1) would send the page-refusal patch at once on the evidence of the first batch; one (7) lists five
implementations and eight experiments. The others sit between. With the stop rule, the middle is right, and most
of its list is already done.

## 2. What the reviewers still call open, against the evening's runs

Their answers were written before the second batch (`results/u36-laptop-probe-2026-12-15/`, second half).

| Called open | By | State |
|---|---|---|
| Suspend the stream, then disconnect | 1, 2, 3, 6, 7, 8 | **Done, nine runs.** Back at 0.04, 0.11 and 0.55 s after the suspend; away from 0.63 s on. Not a remedy by itself: it needs a wait, and the wait is this firmware's number |
| A refusal of exactly 10 s, then lifted | 2, 3, 6, 7, 8 | **Done, 3 of 3** stayed away for the two minutes watched after it |
| Three attempts, or a budget of about 8 s | 1, 7 | **Three attempts** in six runs; 2.5 s apart one evening, 1.3 s the next |
| Accept the returning link and drop it | 1, 2, 3, 6, 7, 8 | **Done, 3 of 3:** one or two returns, then nothing for the rest of the minute. No loop |
| A second headset | 6, 7 as a condition; 1, 3, 8 as a limitation to state | Not done. One run of the existing probe when the Shure is on; otherwise the letter says "one headset" |
| The emulator test must not have an unexplained outcome | 3 | The anomaly (BT-31) occurred 2 times in 80; both runs share one trace signature. The test for the fix must detect and set aside such a run, or avoid the timing that produces it |
| Ownership of a temporary reject entry against a real `Blocked`; restart; `Connect` during the hold | 2, 3, 7, 8 | In the prototype's test list (tests d, e, h), running in the emulator |

So the experiments that could change the design are run. What they changed: "suspend before close" is out as a
remedy; the number 10 s is tested, not predicted; and **both** ways of refusing stop this headset, so the choice
between them is made on other grounds.

## 3. The criteria for choosing between the two candidates, fixed before the comparison

Candidate A: bluetoothd keeps the device on the kernel's reject list for a fixed time after the link's end.
Candidate B: bluetoothd lets the link come back and ends it at once, for the same time.

| | Criterion | How it is checked |
|---|---|---|
| 1 | The device is not usable again after an explicit Disconnect, on 5.72's behaviour and on current master (whose policy timer connects profiles on a returned link) | emulator, both |
| 2 | What the desktop sees: does `Connected` become true in between | emulator; on the laptop it did, once or twice, with B's method |
| 3 | A `Connect` by the user during the hold works at once | emulator |
| 4 | A real `Blocked` set before or during the hold is still there after it | emulator |
| 5 | Nothing is left behind after a daemon restart, a device removal, an adapter reset | emulator |
| 6 | Other devices, and LE, are untouched | emulator; reading |
| 7 | It does not depend on an event that can be missing (BT-31) | reading; the emulator's anomalous runs |
| 8 | Size and what it adds to maintain; no new kernel or D-Bus interface | the patch |
| 9 | A deterministic test that fails without it | the test |

If neither passes, the next candidates are larger (an explicit option on Disconnect; a kernel-side temporary
rejection), and that would be the case where asking before building could be the cheaper thing for the maintainer.

## 4. Next

1. Prototype A in the emulator, with its tests (running). Then prototype B. Compare by section 3.
2. The chosen one, once, on the laptop with the headset: a patched daemon is a change to the machine and needs the
   owner's word.
3. The Shure, when it is on.
4. Review rounds on the patch and its cover letter; then the owner sends it.
