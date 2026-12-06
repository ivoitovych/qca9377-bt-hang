# Contracts

**A row first, a document only by exception.** Most commands need no contract file. The
general properties of the design (part 4, section 5) apply to every command, and what a
command adds is one row:

| per command | source |
|---|---|
| the documented reply: form, parameter length, statuses | the interface documentation |
| one line: what Success promises about the controller's real state | the documentation, or an agreed reading |
| the recovery probe | chosen |

No such table exists yet; it is the first thing the pilot writes, for its two or three
procedures only.

A **full contract** is written only where the general rules would give a false alarm,
because the procedure has state of its own. So far:

| file | why it is full |
|---|---|
| `mgmt.stop-discovery.md` | discovery has its own state machine, can end on its own, and can be restarted while a stop completes |

**Not yet written:** `mgmt.status-mapping.md`, the independent table of what kind of
failure from below admits which management statuses. It must not be copied from the
kernel's own table, or the defect `BT-21` would be judged by the code it is in.

Every clause carries its provenance: `[doc]` documented interface, `[inv]` structural
invariant, `[read]` our reading awaiting confirmation, `[char]` what the code does today,
which is never used to judge it.
