# Contract: `mgmt.stop-discovery` (draft 5, 2026-12-07)

**Status: draft.** A *full* contract, which is the exception: most commands get only a row
(see `README.md` in this directory). This one is full because its state handling is where
general rules give false alarms. The first contract of the sub-project, written after three reviewers
found the illustrative version wrong. It states less than that version on purpose: what
is established is separated from what is open. No scenario generated from an *open* clause
counts as a correctness test until the clause is settled.

**2026-12-08, after the ballot on version 3.4.3 of the architecture:** F6 no longer makes
an answer "within the observation budget" an invariant, and F4 no longer inherits F3's
proposed expectation as one; absence of a reply is claimed only where completeness is
supported.

**2026-12-07, no clause changed:** the mark of a clause that is our proposed reading is now
written `[prop]`. It was `[read]`, which `FACTS.md` uses as a grade for something else (a
statement read in source).

**Changed in draft 5** (after seven reviews of the architecture document, version 3.3;
`reviews/` has the findings page of 2026-12-07):
- the discovery-race defect (`BT-9`) is **not** a history of this procedure and is removed
  as its control (F-068 of `FACTS.md`); clause F5 is now a hostile history;
- N2, N3 and N6 were marked as documentation and are not in it;
- a procedure clause takes precedence over the general status table where the requested
  effect is in place;
- replies are observed on the monitor channel, not on a second control socket (F-009);
- requests can overlap through the library's no-wait call (F-008).

**Sources read.** BlueZ `1adfe662e`, `doc/mgmt-protocol.rst` (Stop Discovery, Start
Discovery, the Discovering event). Kernel bluetooth-next `cf357cfc02`,
`net/bluetooth/mgmt.c` (`stop_discovery`, `stop_discovery_sync`,
`stop_discovery_complete`, `mgmt_status`, `mgmt_errno_status`, `mgmt_cleanup`),
`hci_core.c` (`hci_discovery_active`). A later kernel may differ; the contract is
re-read against the revision under test.

**Provenance marks.** `[doc]` the documented interface. `[inv]` a structural invariant.
`[prop]` our reading, to be confirmed by the maintainers. `[char]` what the code does
today: characterisation only, **never used to judge it**; listed so that a difference
between the code and a `[doc]` or `[inv]` clause is visible.

## 1. The operation

| | |
|---|---|
| boundary | management interface (a client's control socket) |
| command | Stop Discovery, code `0x0024`; parameter and return parameter: address type, one octet `[doc]` |
| purpose | "stop the discovery process started using the Start Discovery command" `[doc]` |
| answer | "generates a Command Complete event on success or failure" `[doc]` |
| documented errors | Rejected; Invalid Parameters; Invalid Index `[doc]`. *Not* Busy or Not Powered, which belong to Start Discovery |
| the requester | owns the **request** (its reply). It does not own the discovery: the kernel checks the adapter's discovery state and type, not who started it `[char]` |
| the Discovering event | reports the state to control sockets; "can come and go multiple times between a Start Discovery and a Stop Discovery" `[doc]`. So one "off" is not by itself the end of anything |

## 2. Normal contract (the controller behaves as the specification allows)

| # | clause | mark |
|---|---|---|
| N1 | With a discovery of the given type running, the requester alive and the adapter present throughout, the command is accepted and later answered by exactly one Command Complete carrying the address type | `[doc]` `[inv]` |
| N2 | With no discovery running: Command Complete, Rejected | that Rejected is one of the three documented errors: `[doc]`. That *this* condition gives *this* error is not in the document: the code does so `[char]`; as a requirement, `[prop]` |
| N3 | With a discovery of another type running: Command Complete, Invalid Parameters | as N2: the error is documented, its condition is not; `[char]`, and `[prop]` as a requirement |
| N4 | On Success, the inquiry and the scan *belonging to this discovery* are no longer running on the controller, and a Discovering "off" for this type has been or is delivered. Not "the controller is not scanning": stopping a discovery makes the kernel re-evaluate passive scanning `[char]`, which may legitimately continue | `[prop]` |
| N5 | After Success, with the adapter still powered, no other discovery started meanwhile and no radio switch or removal, Start Discovery of the same type is accepted | `[prop]` |
| N6 | (not a clause) The document says nothing about the order of the Command Complete and the Discovering event. Silence is not permission: this contract imposes no order and makes none a requirement; see O6. The code changes state before replying and says why `[char]` | none |

## 3. Fault contract (a declared deviation of the environment)

What must still hold. None of these demands that discovery actually stops.

| # | deviation | must hold | mark |
|---|---|---|---|
| F1 | the controller refuses the stop command with a status | exactly one Command Complete; its status agrees with what the **status table** (`mgmt.status-mapping.md`, an independent and so far *proposed* table) gives for that refusal; not Success, **unless the requested effect is in fact in place** (precedence, below). Proposed, and open as O3: afterwards discovery is in a named state, still findable-and-stoppable or stopped | `[inv]` for the single reply; `[prop]` for the rest |
| F2a | the stop command is lost: the controller never executes it and never answers | a kernel timeout is witnessed in the trace (2 s at this revision `[char]`; which of the two timeout paths produced the status is recorded, F-028); then as F1, with the status the table proposes for a timeout. Unless something else ended it meanwhile, the controller still scans, so discovery should remain stoppable (proposed, O3) | `[inv]` for the single reply; `[prop]` for the rest; **the present mapping is the defect `BT-21`** |
| F2b | the controller executes the stop and its answer is lost | as F2a for the reply; but the controller has stopped, so the state reported afterwards must not claim a discovery that can never be stopped | `[inv]` `[prop]` |
| F3 | the answer arrives after the timeout | no second Command Complete; nothing is delivered to another request or socket; the controller state it reports is reconciled, so that discovery is not left "stopping" for ever | `[inv]` `[prop]` |
| F4 | the answer is duplicated | as F3: no second Command Complete and no delivery elsewhere are invariants; what F3 expects of the state afterwards is proposed | `[inv]` `[prop]` |
| F5 | (**hostile**, since draft 5) an "inquiry complete" arrives while the stop's scan-disable is outstanding. In a Stop the Inquiry Cancel goes out before the scan-disable whenever an inquiry runs (F-030), so this event follows a successful cancel, which the specification excludes (F-040). **This is not `BT-9`**: that defect arises when a discovery ends on its own through the kernel's scan timeout, with no Stop sent (F-068), and belongs to a contract not yet written | only the fault baseline: no detector report; at most one Command Complete; a bounded ending; the recovery probe afterwards | `[spec]` for the illegality; `[inv]` |
| F5b | the inquiry ends on its own while an **Inquiry Cancel** is outstanding, and the controller answers the cancel with "command disallowed" | the stop is achieved as far as the inquiry is concerned: the host must not report the disallowed cancel as a failure of the Stop; whether the whole Stop succeeds still depends on the scan-disable that follows | legality: a real controller did this and the kernel has accepted it since a fix of 2020 `[char]`; the specification's sentence tells the *host* when to send a cancel and prescribes no answer to a late one, so that a controller *must* answer so is `[prop]`, not `[spec]`. An external control |
| F6 | power-off while the stop is pending | requester alive: at most one Command Complete, with a payload of the documented length `[inv]`. That one arrives is a liveness obligation without an established bound (O5): a budget that runs out leaves the result inconclusive and is not a violation (proposed). Requester gone: no reply owed. In both: nothing left pending, as far as that shows from outside (section 5) | `[inv]`, `[prop]`; **`BT-8`'s kind** |
| F7 | the requester closes its socket while the stop is pending | no reply is owed; no other socket receives its reply `[inv]`. That the request does not stay pending for ever is a liveness obligation without an established bound and without an outside observation today: proposed | `[inv]`, `[prop]` |
| all | every deviation | no detector report; bounded ending; after the controller behaves again, N5 holds | `[inv]` |

**Precedence.** Where a clause of this contract and the general status table disagree, the
clause holds. The table says a controller's "command disallowed" is not reported as
Success; F5b says that here it is not a failure, because what the command was to achieve
is already the case. In general: a lower-layer refusal is not a higher-layer failure when
the requested effect is in place.

## 4. Open (not yet a contract)

| # | question | what the code does today `[char]` |
|---|---|---|
| O1 | A second Stop Discovery while the first is pending: which answer? | discovery in the "stopping" state does not count as active, so the second gets Rejected |
| O2 | Does closing the requester's socket stop the discovery? | no: socket release cleans up only mesh sends; a pending Stop still runs and its reply goes nowhere |
| O3 | After a failed stop (F1, F2), must discovery be reported as running again? | yes if the inquiry or the active scan is still running, else stopped; changed by the upstream fix of 2026-11-02. **That fix required the opposite when first posted** ("stopped" also after a failed stop) and changed during review (F-032): the reason a clause here carries its date and why this one stays open |
| O4 | Which management status should a controller timeout give? | "authentication failed" (`BT-21`); a status named Timeout exists |
| O5 | What bounds the whole procedure, as opposed to one command? | several commands may be sent in turn, each with its own timeout |
| O6 | Is any order required between the Command Complete and the Discovering event? | state is changed before the reply is sent |
| O7 | Must a controller answer "command disallowed" to a cancel that arrives after its inquiry has ended, or may it answer "success"? | the kernel accepts the first as success when no inquiry is flagged; the second needs no special handling |

## 5. Checkpoints and what can be observed

Checkpoints are labels, not an order. They are **recorded, not specified**: the healthy
case is run once on the revision under test, the commands that reach the emulated
controller are recorded with their opcode and occurrence, and each recorded point becomes
a place to interrupt. The table shows the kinds.

| checkpoint | observed by | controllable? |
|---|---|---|
| request written | the tester | yes |
| stop command(s) arrive at the emulated controller (inquiry cancel, scan disable; which ones depends on the discovery type and the controller) | emulator hook before the command | yes: refuse, drop (a hook returning false: the command is neither executed nor answered, F-061). Hold: not without stalling the emulator (F-062) |
| the controller has executed the command, answer not yet sent | emulator hook after the command | yes: this is where "answer lost" (F2b) differs from "command lost" (F2a) |
| the controller's answer leaves | emulator hook before or after the event | drop: yes (F-061). Delay and duplicate: need the answer kept and sent later, which no hook does today (F-062); iteration K3b of `PLAN.md` |
| Command Complete emitted by the kernel | the **monitor channel**: the kernel copies each reply there with the requesting socket's cookie (F-009), whether or not queueing it to the requester succeeded (F-012): it shows emission and the intended socket, not receipt, and the cookie names a socket, not a request. A second control socket does **not** receive another socket's reply | no |
| Command Complete received by the requester | the requesting socket's own receive, before the client library matches it: the library can hand a reply that matches no pending request to another pending request (F-005) | no |
| Command Complete delivered to the test | the library's callback; the weakest of the three, and the only one the existing tester has. A Timeout seen here may be the library's own, with no reply from the kernel at all (F-011) | no |
| Discovering event received | every control socket | no |
| kernel command timeout | the kernel log or a tracepoint; **not** the tester's own timer | no; must be witnessed for F2 |

**Overlap must be witnessed at the kernel.** An ordinary send on one handle of the client
library waits while a request is pending (F-004); its no-wait send does not, and the
existing tester already overlaps requests with it (F-008). Whichever is used, the trace
must show both requests at the kernel before either answer, and, where the case is about
two *obligations* being outstanding at once, that both were accepted and not merely
queued.

**Holds never block.** A held command or answer is queued and released later; a hook that
sleeps can manufacture the hang it is meant to find.

**Absence is a finding only where completeness is supported.** That the observer was alive
is necessary and not enough: the kernel's monitor copy of a reply can be missing
(`FACTS.md`, F-013). The trace
keeps raw lengths and bytes, per-source sequence numbers and the clock used.

**Command credits are not a balance.** The controller announces how many commands the host
may send, and a silent controller legitimately holds one. After its command timeout the
kernel itself sets the count back to one (F-020), so the check is that command flow
resumes, and which path restored it. They are compared with the
emulator's own ledger, or not claimed.

**Controller truth** for P3 is read from the emulator: its inquiry-scan and LE-scan state
(F-063). No kernel instrumentation is needed for it.

**Not observable by a tester today:** the kernel's list of pending management commands and
its command credits. Until a tracepoint or test hook exists, "nothing left pending" is
claimed only as far as it shows from outside: no further reply, the leak detector clean,
and N5.

## 6. Recovery probe, quiescence, reset

- **Probe:** Start Discovery of the same type, then Stop Discovery, both Success. Run
  before any reset.
- **Deadlines, three kinds:** the *contractual* one (here only the kernel's command
  timeout per command, `[char]`; the whole procedure has none documented, see O5); the
  *observation budget* of the experiment (the sum of the recorded commands' timeouts plus
  one more); the *harness watchdog* in wall-clock time. Only the first can show a liveness
  violation; exceeding the second calls for investigation. A watchdog expiry makes the run
  non-passing; it is a *fail* only with a contractual deadline exceeded under a healthy
  observer, a harness error only if the runner is shown at fault, and otherwise
  inconclusive with its reason.
- **Settled, for this contract:** the Command Complete was received (or is not owed), no
  stop command of this request is outstanding at the emulator, and the observation interval
  after it (one command timeout) has passed without a second reply.
- **Reset between cases:** power cycle of the emulated adapter and a new tester instance;
  a failed reset invalidates the next case, not this one.

## 7. Known defects and controls

| control | clause |
|---|---|
| `BT-9` | **not a control for this contract** (F-068); it is the control for the contract of a discovery that ends on its own, to be written |
| `BT-21` on a tree before its fix (the fix is the project's own patch, not yet upstream: a weak control alone) | F2a with the mapping table |
| `BT-8` on a tree before its fix (the fix, `86ef0f58bd`, is the project's own patch, accepted upstream) | F6 |
| the fix of 2026-11-02 by another author (`60b10121db`): an **external calibration control**. It was read while this contract was written, so it is not a blind one | F1, F3, O3 |
| the 2020 fix for a disallowed inquiry cancel: external calibration control | F5b |
| the main control for this contract is therefore the fix of 2026-11-02 above | — |
| a **blind** control: an upstream fix in these procedures, chosen by someone other than the contract's author and withheld until the scenarios are frozen | not yet chosen |
| seeded: reply sent twice (must be *seen* on the monitor channel); reply never sent; Success while this discovery's scan still runs. Each names the clause it should break | N1, N4 |
