# Contract: `mgmt.stop-discovery` (draft 4, 2026-12-06)

**Status: draft.** A *full* contract, which is the exception: most commands get only a row
(see `README.md` in this directory). This one is full because its state handling is where
general rules give false alarms. The first contract of the sub-project, written after three reviewers
found the illustrative version wrong. It states less than that version on purpose: what
is established is separated from what is open. No scenario generated from an *open* clause
counts as a correctness test until the clause is settled.

**Sources read.** BlueZ `1adfe662e`, `doc/mgmt-protocol.rst` (Stop Discovery, Start
Discovery, the Discovering event). Kernel bluetooth-next `cf357cfc02`,
`net/bluetooth/mgmt.c` (`stop_discovery`, `stop_discovery_sync`,
`stop_discovery_complete`, `mgmt_status`, `mgmt_errno_status`, `mgmt_cleanup`),
`hci_core.c` (`hci_discovery_active`). A later kernel may differ; the contract is
re-read against the revision under test.

**Provenance marks.** `[doc]` the documented interface. `[inv]` a structural invariant.
`[read]` our reading, to be confirmed by the maintainers. `[char]` what the code does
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
| N1 | With a discovery of the given type running, the command is accepted and later answered by exactly one Command Complete carrying the address type | `[doc]` `[inv]` |
| N2 | With no discovery running: Command Complete, Rejected | `[doc]`; the code agrees `[char]` |
| N3 | With a discovery of another type running: Command Complete, Invalid Parameters | `[doc]`; the code agrees `[char]` |
| N4 | On Success, the inquiry and the scan *belonging to this discovery* are no longer running on the controller, and a Discovering "off" for this type has been or is delivered. Not "the controller is not scanning": stopping a discovery makes the kernel re-evaluate passive scanning `[char]`, which may legitimately continue | `[read]` |
| N5 | After Success, Start Discovery of the same type is accepted | `[read]` |
| N6 | No order is required between the Command Complete and the Discovering event | `[doc]` is silent; the code changes state before replying and says why `[char]` |

## 3. Fault contract (a declared deviation of the environment)

What must still hold. None of these demands that discovery actually stops.

| # | deviation | must hold | mark |
|---|---|---|---|
| F1 | the controller refuses the stop command with a status | exactly one Command Complete; its status is one the **mapping table** (`mgmt.status-mapping.md`, an independent table, not the kernel's own) admits for that refusal, never Success; afterwards discovery is in a named state: still findable-and-stoppable, or stopped | `[inv]` `[read]` |
| F2a | the stop command is lost: the controller never executes it and never answers | the kernel's own command timeout fires (2 s at this revision `[char]`), witnessed in the trace; then as F1, with a status the mapping table admits for a timeout. The controller still scans, so discovery must remain stoppable | `[inv]`; **the present mapping is the defect `BT-21`** |
| F2b | the controller executes the stop and its answer is lost | as F2a for the reply; but the controller has stopped, so the state reported afterwards must not claim a discovery that can never be stopped | `[inv]` `[read]` |
| F3 | the answer arrives after the timeout | no second Command Complete; nothing is delivered to another request or socket; the controller state it reports is reconciled, so that discovery is not left "stopping" for ever | `[inv]` `[read]` |
| F4 | the answer is duplicated | as F3 | `[inv]` |
| F5 | "inquiry complete" arrives while the stop is pending. Exact history, as in the existing upstream test: inquiry and scan run together; the outstanding command is the scan-disable; the inquiry ends *on its own* (nothing was cancelled, so the event is legal) | one Command Complete; discovery ends in a named state; N5 holds | `[read]`; **this is `BT-9`**. An "inquiry complete" after a *successful cancel* is an illegal history `[spec]`: "No HCI_Inquiry_Complete event will be generated for the cancelled Inquiry process" (Core 7.0, Vol 4 Part E, 7.1.2). It belongs to the hostile campaign |
| F5b | a second legal history: the inquiry ends on its own while an **Inquiry Cancel** is outstanding; the controller then answers the cancel with "command disallowed", since nothing is left to cancel. An emulator that answered "success" here would produce an impossible history | the stop is achieved: one Command Complete, Success; N5 holds. The host must not report the disallowed cancel as a failure | `[spec]` for the legality (the cancel is only valid "before the HCI_Inquiry_Complete event occurs", same section); `[read]` for the host's duty; the kernel has done this since a fix of 2020 `[char]`. An external control |
| F6 | power-off while the stop is pending | at most one Command Complete, with a payload of the documented length; nothing left pending | `[inv]`; **`BT-8`'s kind** |
| F7 | the requester closes its socket while the stop is pending | no reply is owed; the request does not stay pending for ever; no other socket receives its reply | `[inv]` |
| all | every deviation | no detector report; bounded ending; after the controller behaves again, N5 holds | `[inv]` |

## 4. Open (not yet a contract)

| # | question | what the code does today `[char]` |
|---|---|---|
| O1 | A second Stop Discovery while the first is pending: which answer? | discovery in the "stopping" state does not count as active, so the second gets Rejected |
| O2 | Does closing the requester's socket stop the discovery? | no: socket release cleans up only mesh sends; a pending Stop still runs and its reply goes nowhere |
| O3 | After a failed stop (F1, F2), must discovery be reported as running again? | yes if the inquiry or the active scan is still running, else stopped; changed by the upstream fix of 2026-11-02 |
| O4 | Which management status should a controller timeout give? | "authentication failed" (`BT-21`); a status named Timeout exists |
| O5 | What bounds the whole procedure, as opposed to one command? | several commands may be sent in turn, each with its own timeout |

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
| the controller's answer leaves | emulator hook before or after the event | drop: yes (F-061). Delay and duplicate: need the answer kept and sent later, which no hook does today (F-062); step 3 of `PLAN.md` |
| Command Complete received | the **raw** control socket (or the monitor channel), not the client library's callback: the library completes, with a reply that matches no pending request, the first request pending on the same controller index (`FACTS.md` F-005), so a second reply is handed to whichever request was written next, or dropped, and F3/F4 would be invisible or misattributed | no |
| Discovering event received | every control socket | no |
| kernel command timeout | the kernel log or a tracepoint; **not** the tester's own timer | no; must be witnessed for F2 |

**Overlap must be witnessed at the kernel.** One handle of the client library writes no
new request while one is pending, so two requests sent through it never overlap; a
"second request while the first is pending" then tests nothing. Overlap is produced with
separate sockets or a send that does not wait, and the trace must show both requests at the
kernel before either answer.

**Holds never block.** A held command or answer is queued and released later; a hook that
sleeps can manufacture the hang it is meant to find.

**Absence is a finding only if the observer was alive** through the deadline; the trace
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
| `BT-9` on a tree before its fix | F5 |
| `BT-21` on a tree before its fix (the fix is the project's own patch, not yet upstream: a weak control alone) | F2a with the mapping table |
| `BT-8` on a tree before its fix (the fix, `86ef0f58bd`, is the project's own patch, accepted upstream) | F6 |
| the fix of 2026-11-02 by another author (`60b10121db`): an **external calibration control**. It was read while this contract was written, so it is not a blind one | F1, F3, O3 |
| the 2020 fix for a disallowed inquiry cancel: external calibration control | F5b |
| a **blind** control: an upstream fix in these procedures, chosen by someone other than the contract's author and withheld until the scenarios are frozen | not yet chosen |
| seeded: reply sent twice (must be *seen* on the raw socket); reply never sent; Success while this discovery's scan still runs. Each names the clause it should break | N1, N4 |
