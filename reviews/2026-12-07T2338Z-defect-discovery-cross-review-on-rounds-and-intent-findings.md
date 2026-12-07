# Defect discovery: the reviewers on further rounds and on the owner's intent — findings

2026-12-07. All seven outside reviewers were asked two things: whether review rounds on the
design should go on, and what they make of the owner's restatement of what the component
model is for. They answered twice, the second time having read each other. This page
records what came of it. Findings only; the full texts are kept privately. Nothing in this
round was a statement about source code, so there was nothing to check against the trees.

## 1. The owner's restatement, in short

What is to be prevented is the growth of a monolith, in which every part acquires a
dependency on every other and each fix becomes expensive. The model is a distribution's
packages: each with its own development cycle and tests, living among a few direct
dependencies and users. A tree in which each part uses two others is the ideal and gives
the direction; it is not expected to be reached, and a limited number of dependencies per
part is already good. A second aim, not stated before: the work should divide into small,
well-scoped tasks that several implementers can do at once. The rounds should end not in
agreement on everything but in a "go" from everyone, with the disagreements recorded.

## 2. What all seven say

- **The aim of the component model is sound and was never what they objected to.** The
  objection was to one sentence that claimed a proof (a bound on dependencies proves linear
  complexity) and to building the machinery before the parts.
- **Divisible work is a requirement in its own right** and had been underweighted. It
  changes what must be settled early: not a package graph, but task cards with pinned
  inputs, a list of what may be touched, and an acceptance test that exists beforehand.
- **A task and a part are different units.** One part may take several tasks; a task need
  not create a part.
- **A "go" from everyone is reachable if it has a scope:** the first wave of work and the
  decisions it needs, with three answers (go; go with a recorded dissent; block with a
  concrete counterexample), additions out of order and removals welcome.
- **Isolation: fix the property, leave the mechanism to an experiment.** The kernel under
  test needs a guest in any case; host-side tools need a sandbox of their own, and a proven
  tool is preferred to a home-grown one.

## 3. Where they differ

| Point | Positions | Taken as |
|---|---|---|
| another round on the whole document | 1: no, issue errata and start four tasks; 6: one more, as a ballot and not a review; 2, 3, 7, 8, 9: yes, focused | one sign-off round on a corrected self-contained version, as a ballot; reviewer 1's objection recorded as a dissent, with the observation that would prove it right |
| the number three | 2, 7, 8: keep it as the normal limit; 1, 3, 6, 9: a threshold for a second look; 6: the rule worth enforcing is another one | a threshold; **and the rule reviewer 6 names is adopted: a part is built and tested seeing only what it declares**, so that an undeclared dependency fails by itself |
| "nothing shared before its second use" | 9, 2: too strict for parallel work, since tasks must agree an interface first; 1, 6: keep it | no general *machinery* before a second use; the minimum *interface* that two tasks need in order to work apart is agreed first |
| how soon to work in parallel | 2, 8: a first wave of six to eight tasks now; 3, 7: only against interfaces that have settled | the first wave is parallel **across** streams, which share almost nothing; inside a stream an interface is provisional, then candidate, then stable, and only a stable one is built against by many |

## 4. Three things taken that are new

1. **Built and tested seeing only what is declared** (reviewer 6). What keeps a
   distribution's packages apart is not that they have few dependencies but that each is
   built in a clean environment where an undeclared one is simply absent. The same testbed
   that isolates the suite from the host does this for its parts.
2. **An acceptance test run outside the implementer's reach** (reviewer 6). A pass reported
   by the one who did the work is not a pass. The main project has met a fabricated pass
   before.
3. **Three levels of checking** (reviewers 9, 2): a part's own tests; its direct users'
   tests when its interface changes; runs across parts at intervals. Local tests do not
   replace the other two.

## 5. A caution one reviewer gave about the reviewers

Four of them reversed their advice to stop directly after reading the owner's view.
Reviewer 6 notes that this is weak evidence, as it would be had they turned the other way.
The points kept from this round are the ones that do not depend on that turn.

## 6. What changes

| Where | Change |
|---|---|
| `bt-defect-discovery/COMPONENTS.md` | the owner's intent in his words; development locality as a requirement; the declared-only rule; three levels of checking; how stable an interface must be before many build against it; a part named in the design is not yet a part in the tree; two things need a boundary |
| `bt-defect-discovery/PLAN.md` | work packages (the card; what is never handed out; a first sketch of nine cards); the acceptance test run by someone else; the minimum interface agreed first; the first wave |
| `bt-defect-discovery/DECISIONS.md` | new: the design as numbered decisions with the ballot; four decisions added from this round (D45 to D48); two dissents recorded; two questions to every reviewer |
| `reviews/2026-12-07T2336Z-defect-discovery-architecture-v3.4-for-sign-off.md` | version 3.4: the self-contained document for the sign-off round |
