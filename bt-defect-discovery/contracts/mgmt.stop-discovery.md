# Contract: `mgmt.stop-discovery` (draft 1, 2026-12-06)

**Status: draft.** The first contract of the sub-project, written after three reviewers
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
| N4 | On Success, the inquiry and the scan belonging to this discovery are no longer running on the controller, and a Discovering "off" for this type has been or is delivered | `[read]` |
| N5 | After Success, Start Discovery of the same type is accepted | `[read]` |
| N6 | No order is required between the Command Complete and the Discovering event | `[doc]` is silent; the code changes state before replying and says why `[char]` |

## 3. Fault contract (a declared deviation of the environment)

What must still hold. None of these demands that discovery actually stops.

| # | deviation | must hold | mark |
|---|---|---|---|
| F1 | the controller refuses the stop command with a status | exactly one Command Complete; its status is the mapping of that status (a separate mapping contract), never Success; afterwards discovery is in a named state: still findable-and-stoppable, or stopped | `[inv]` `[read]` |
| F2 | the controller never answers | the kernel's own command timeout fires (2 s at this revision `[char]`), witnessed in the trace; then as F1, with the status the mapping contract gives for a timeout | `[inv]`; **the present mapping is the defect `BT-21`** |
| F3 | the answer arrives after the timeout | no second Command Complete; nothing is delivered to another request or socket; the controller state it reports is reconciled, so that discovery is not left "stopping" for ever | `[inv]` `[read]` |
| F4 | the answer is duplicated | as F3 | `[inv]` |
| F5 | "inquiry complete" arrives while the stop is pending | one Command Complete; discovery ends in a named state; N5 holds | `[read]`; **this is `BT-9`** |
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

Checkpoints are labels, not an order.

| checkpoint | observed by | controllable? |
|---|---|---|
| request written | the tester | yes |
| stop command(s) arrive at the emulated controller (inquiry cancel, scan disable; which ones depends on the discovery type and the controller) | emulator hook before the command | yes: hold, refuse, drop |
| the controller's answer leaves | emulator hook before the event | yes: hold, delay, duplicate |
| Command Complete received | the tester's control socket | no |
| Discovering event received | every control socket | no |
| kernel command timeout | the kernel log or a tracepoint; **not** the tester's own timer | no; must be witnessed for F2 |

**Not observable by a tester today:** the kernel's list of pending management commands and
its command credits. Until a tracepoint or test hook exists, "nothing left pending" is
claimed only as far as it shows from outside: no further reply, the leak detector clean,
and N5.

## 6. Recovery probe, quiescence, reset

- **Probe:** Start Discovery of the same type, then Stop Discovery, both Success. Run
  before any reset.
- **Settled, for this contract:** the Command Complete was received (or is not owed), no
  stop command of this request is outstanding at the emulator, and the observation interval
  after it (one command timeout) has passed without a second reply.
- **Reset between cases:** power cycle of the emulated adapter and a new tester instance;
  a failed reset invalidates the next case, not this one.

## 7. Known defects and controls

| control | clause |
|---|---|
| `BT-9` on a tree before its fix | F5 |
| `BT-21` on a tree before its fix | F2 with the mapping contract |
| `BT-8` on a tree before its fix | F6 |
| the independent fix of 2026-11-02 (`60b10121db`), as a held-out control | F1, F3, O3 |
| seeded: reply sent twice; reply never sent; Success while the controller still scans | N1, N4 |
