# Contracts

**A row first, a document only by exception.** Most commands need no contract file. The
general properties of the design (part 4, section 5) apply to every command, and what a
command adds is one row:

| per command | source |
|---|---|
| the documented reply: form, parameter length, statuses | the interface documentation |
| one line: what Success promises about the controller's real state | the documentation, or an agreed reading |
| the recovery probe | chosen |

No such table exists yet; it is written by iteration K2 of `../PLAN.md`, for its procedure
only. **One row is already known to disagree with the code:** for Set Device Class the
documentation says Command Status on failure, and the kernel answers a failed queued
operation with Command Complete (`../FACTS.md` F-027; `../REGISTER.md` DD-0001). A row
records what the documentation says; the disagreement is a result, not a reason to change
the row.

A **full contract** is written only where the general rules would give a false alarm,
because the procedure has state of its own. So far:

| file | why it is full |
|---|---|
| `mgmt.stop-discovery.md` | discovery has its own state machine, can end on its own, and can be restarted while a stop completes |

**Not yet written:** `mgmt.status-mapping.md`, the independent table of which management
status is *proposed* for which kind of failure from below. It must not be copied from the
kernel's own table, or the defect `BT-21` would be judged by the code it is in. Until the
maintainers have agreed to a row, a status that differs from it is reported as
"disagrees with the proposed mapping", not as a violation. A clause of a full contract
takes precedence over the table.

Every clause carries its provenance: `[doc]` documented interface, `[inv]` structural
invariant, `[prop]` our proposed reading, awaiting confirmation (written `[read]` until 2026-12-07), `[char]` what the code does today,
which is never used to judge it.
