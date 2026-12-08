# The defect-discovery register

**What this is.** The list of candidate defects found by this sub-project's own methods
(walkers, static rules, variant searches, fuzzing). It is separate from the main project's
issue register (`docs/issues.md`) on purpose: that register holds defects met in use, each
investigated by hand; this one will hold candidates produced in numbers, most of which
must first be confirmed, de-duplicated against upstream and sorted by class.

**It has two entries, both candidates** (2026-12-07). Nothing of the suite has been built
or run; both came from outside reviewers reading source during a review of the design, and
were then checked in source here. The schema and rules below were fixed before them.
"Found by reading" is a method like the others: an entry says so.

## Identifiers

`DD-nnnn`, four digits, never reused. The prefix is used nowhere else in the repository.
A `DD` id is internal: it does not appear in anything sent upstream.

## One entry

| field | content |
|---|---|
| id | `DD-nnnn` |
| class | the leaf of the classification tree (for example `3.1`), so that counts per class can be made |
| component | kernel core, a transport driver, the daemon, a library, the sound server, a tool |
| found by | the method and the exact case: walker and step, static rule, or "variant of" an earlier id |
| trees | the exact revisions on which it was seen, and those on which it was not |
| reproducer | the command that shows it, and how often it shows (n of m) |
| evidence | where the raw output is kept |
| status | one of the states below, with its date |
| upstream | what was found when checking whether it is already known or fixed |
| promoted to | the main project's id (`BT-n`, `U-n`, `CO-nn`) once promoted |

## Life cycle

```
candidate -> confirmed -> triaged -> promoted      (enters the main project's pipeline)
                                  -> reported      (given upstream as part of a class report, no fix from us)
                                  -> parked        (real, low value now; the reason is written)
          -> duplicate   (already fixed or reported upstream; the commit or thread is named)
          -> rejected    (not a defect; the reason is written, and the invariant or rule that
                          raised it is corrected)
```

- **candidate:** raised by a method; not yet reproduced a second time.
- **confirmed:** reproduced deterministically, on a named tree, with the reproducer stored.
- **triaged:** checked against upstream (tree, mailing list, stable queues) and given a
  class and a severity.
- **Rejected entries are kept.** A false alarm says something about an invariant or a rule,
  and that is a result too.

## Promotion into the main project

An entry is promoted only when the operator decides to work on it. Promotion means:
1. it receives an id in the main project's registers and, if it is to be sent, a dossier;
2. this register keeps the entry with status `promoted` and the new id, and **nothing
   else is updated here afterwards**: from that moment the main project's records are the
   one home of its state.

So a defect is never tracked in two places at once.

## Entries

| id | DD-0001 |
|---|---|
| class | not assigned yet |
| component | kernel core, management interface |
| found by | reading: outside reviewers 6, 7 and 2, in their reviews of the design's version 3.3 (`reviews/2026-12-07T0755Z-defect-discovery-architecture-v3.3-reviews-findings-and-checks.md`, row 3); checked here in source |
| what | **Set Device Class answers a failure of its queued operation with Command Complete** (the mapped error status and three bytes of class), where the management documentation says the command "generates a Command Complete event on success or a Command Status event on failure". Only its immediate rejections (not supported, busy, invalid parameters) use Command Status. A powered-off adapter is not rejected: it gets Command Complete with success, as the documentation says. (Corrected 2026-12-08: this entry named "not powered" among the rejections, which three reviewers found wrong; F-027) |
| trees | seen in source at the kernel's Bluetooth tree `cf357cfc02` (2026-11-20) against BlueZ documentation `1adfe662e` (2026-11-18). Not looked for elsewhere |
| reproducer | none yet. Expected from the main project's existing silent-controller tester case: its reply is a Command Complete. Not run by this sub-project |
| evidence | `FACTS.md` F-003 and F-027, with their commands in `FACTS-evidence.txt` |
| status | **candidate**, 2026-12-07. Which side is wrong (the code or the document) is not ours to say; a client that follows the document and waits for Command Status would not see the failure |
| upstream | not checked |
| promoted to | — |

| id | DD-0002 |
|---|---|
| class | not assigned yet |
| component | kernel core, management interface |
| found by | reading: outside reviewer 6, same review (row 6); checked here in source |
| what | **On the synchronous path a controller's status loses its meaning on the way to the client.** It is turned into an error number and then into a management status by a second table. An authentication failure from the controller (0x05) becomes an error number that table has no case for, and is reported as Failed. (The controller's own timeout statuses 0x08 and 0x10 become Authentication Failed on the same path; that part is the main project's timeout-status defect `BT-21`, which is thereby wider than "the controller is silent", and whose one-line candidate fix covers it) |
| trees | seen in source at `cf357cfc02`. Not looked for elsewhere |
| reproducer | none yet |
| evidence | `FACTS.md` F-022 and F-029, with their commands |
| status | **candidate**, 2026-12-07. Low on its own: Failed is imprecise, not false. Entered because it is the same loss of meaning as `BT-21` by another route, and a pattern for the static stream |
| upstream | not checked |
| promoted to | — |

The widening of `BT-21` is the main project's to record, since that defect and its send
candidate are there; it is reported to the main maintainer and not tracked here.

## Counts

Two entries, both `candidate`, class not assigned. When there are more, this page carries one table: entries per class and per status. That
table is the sub-project's result in one view, and the per-class counts are the base rates
the classification asks for.
