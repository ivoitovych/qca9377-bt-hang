# The defect-discovery register

**What this is.** The list of candidate defects found by this sub-project's own methods
(walkers, static rules, variant searches, fuzzing). It is separate from the main project's
issue register (`docs/issues.md`) on purpose: that register holds defects met in use, each
investigated by hand; this one will hold candidates produced in numbers, most of which
must first be confirmed, de-duplicated against upstream and sorted by class.

**It is empty.** Nothing has been built or run yet. This page fixes the schema and the
rules before the first entry, so that the first entries do not invent them.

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
- **triaged:** checked against upstream (tree, mailing list, stable queues), given a class
  and a severity, and checked for the sensitivity rule below.
- **Rejected entries are kept.** A false alarm says something about an invariant or a rule,
  and that is a result too.

## Promotion into the main project

An entry is promoted only when the operator decides to work on it. Promotion means:
1. it receives an id in the main project's registers and, if it is to be sent, a dossier;
2. this register keeps the entry with status `promoted` and the new id, and **nothing
   else is updated here afterwards**: from that moment the main project's records are the
   one home of its state.

So a defect is never tracked in two places at once.

## Sensitive findings

A finding that corrupts memory and can be triggered by a remote device, or that weakens
pairing or keys, is **not described in this public file**. It gets its id and class here
with the word "withheld", and its entry is kept privately until a fix is released. The
decision to treat a finding as sensitive is made at triage; in doubt, it is sensitive.

## Counts

When entries exist, this page carries one table: entries per class and per status. That
table is the sub-project's result in one view, and the per-class counts are the base rates
the classification asks for.
