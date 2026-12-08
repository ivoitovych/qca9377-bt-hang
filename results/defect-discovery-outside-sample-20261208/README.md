# Outside sample for the defect-discovery suite (drawn 2026-12-08)

**What it is for.** The reviewers of the defect-discovery architecture (version 3.3, 2026-12-07) asked for a test of
the classification on defects this project did not meet or choose. The sub-project owner asked that someone else
draw the sample. The main-branch maintainer drew it.

**Population.** Every mainline commit in `v7.2..36727e33dc6a` (mainline tip of 2026-12-07) that:
- is not a merge;
- touches `net/bluetooth/` or `drivers/bluetooth/`;
- carries a `Fixes:` trailer;
- is not authored by this project.

That gives 273 commits, all listed in `population.tsv`, sorted by commit id.

**Why from v7.2.** It is the window of the sub-project's own fix-history count (229 such commits from v7.2 to
2026-11-21). `v7.0..v7.2` alone holds 907 such commits, a burst not yet understood, and it is left out until it is.

**The draw.** 40 commits with `random.Random(20261208).sample()`, in `sample.tsv`. The seed was fixed before the
draw.

**To repeat it:** `python3 -I draw.py <linux tree> 36727e33dc6a 40 20261208 v7.2`. The same tree tip gives the same
sample.

**Not done here:** classifying the sample. That is the sub-project's work.

**Caveats:**
- Commit dates in the table are author dates, so some predate v7.2.
- "Fixes:" marks what the authors themselves call a fix. It is not a judgement of severity.
