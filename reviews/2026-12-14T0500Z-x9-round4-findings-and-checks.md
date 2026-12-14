# X9, the BlueZ CI bot: round 4, the reviewers' findings and research, and what was done

Round 4 was asked with `2026-12-13T0500Z-x9-round4-review-request.md`: pull request A (the mail fix) for a last
look, pull request B (the sync fix) held, and the reviewers' own research for two decisions that are the owner's.
Six answers came back, numbered 1, 2, 3, 6, 7, 8, all distinct this time. Their texts are kept outside this
repository. They are opinions and evidence, weighed here; nothing below is done because a reviewer said so.
Nothing is posted upstream.

## Verdicts

| | A, the mail fix | B, the sync fix | One pull request or two |
|---|---|---|---|
| 1 | submit as it is | do not send now; keep the offer in A's text | two, A first, B not opened beside it |
| 2 | submit after one localized correction | hold | two, A first |
| 3 | submit as is | hold | A now; B separately only if wanted |
| 6 | submit | keep held | two, A first |
| 7 | submit after one small correction | hold | two, A first |
| 8 | submit | keep held | A first, independently |

**On both of the owner's decisions the six agree:** two pull requests with A first, and B not sent now but
offered in A's text. Four would submit A as it stood; two asked for one correction first.

## Pull request A

| # | Finding | Found by | Checked here | Done |
|---|---|---|---|---|
| 1 | The mail's fields were checked before the close, but the message itself was still built after it, by the bot's `EmailTool`. Text that the email library refuses in a header (a second header smuggled into a name, a message id or an address) raised after the close: closed, no mail, the step failed | 2 (on the email library), 7 (with the real `EmailTool`); 1, 3 and 8 saw the double composition and would not hold A for it | True. `EmailTool.compose()` builds the message and serializes it for its log line. New tests with the real `EmailTool` fail on the round-4 code (4 test methods) | The whole message is composed once, before the close, and sent after it. One function is split in two. Pull requests opened by people keep their old order |
| 2 | The same, for a character that cannot be encoded | 7 | **Not reproduced:** in the bot's own image (Python 3.14) such a patch name does not raise | No test for it; its outcome depends on the Python version |
| 3 | The patch id in the series' entry is not checked before it is asked for; `True` or `1.0` could match an answer with id 1 | 2, 7, 8 (as optional) | Against a real patchwork such a request fails. The check is two lines | Added, with a test that the patch is not even asked for |
| 4 | The email configuration without a token (the kernel repository's workflow) is not tested | 7 | The workflow file was not read here | Tested: the mail is composed, the pull request closed, nothing sent; with a field missing it waits |
| 5 | If the close fails, the composed mail must not be sent | 2 | — | Tested |
| 6 | The pull request text: "whenever some patch is new" promises too much; "It is not rare" generalizes from ten days; `#2851` inside `bluez/action-ci` points to the wrong repository; a failed read no longer fails the step, which the maintainer may ask about; the sentences on 502 and 404 say more than the runs; "I have a fix" sounds finished | 2, 3, 7, 8 | All true | Rewritten. Every pull request is named `bluez/bluez#…`. The offer reads "a separate proposal" |
| 7 | Another title | 3, 7 (two different ones) | — | Kept |
| 8 | Refuse a patch id that occurs twice in a series | 7, as optional | — | Not done |
| 9 | The mail's text | all six accept it | — | Unchanged |

## Pull request B: the research

| # | What the reviewers found | Found by | Checked here |
|---|---|---|---|
| 10 | **No trace that the state B repairs ever occurred.** In the workflow logs they could read, no run failed on the undefined name; the failures were patchwork answering 502 or 504, or timing out, and failures of other jobs. Logs are kept about 90 days, so this is not "never" | 1 (counts of failed runs, logs not read), 2, 3, 7 (51 successful and 17 failed runs), 8 | Not repeated |
| 11 | **The queue is far from empty:** 120 to 180 series processed in each run they read | 2, 7, 8 | The run that sent our false mail processed 168 series. Patchwork lists 422 new, unarchived patches today, the oldest of 2026-11-14 |
| 12 | Both repositories ask patchwork for the same project, so "nothing new" means nothing new in all of Bluetooth, kernel included | 2, 7 | Not checked beyond the query in that log |
| 13 | **A closure is final since September 2026:** `fa19384` makes the bot refuse to create a pull request again for a series it has closed. A wrong closure is no longer repaired by the next run | 1, 2, 3 | Known from round 2 (the same code is why the mail says "no further action") |
| 14 | **The comparable bot confirms before it closes:** kernel-patches-daemon reads a pull request's own series again before closing it; absence from a list is not enough | 1, 2, 3, 6, 7; 8 found no close comparison | Not checked |
| 15 | A list can come out too short with every answer correct: patchwork pages by number, and a patch accepted between two pages shifts the next page. The bot's reading of the `Link` header also stops on other legal spellings of it | 2, 7 (ran the spellings) | The reasoning holds by reading the code; not run |
| 16 | The dry-run commit `f102fd6` is the original author's, not the present maintainer's | 1, 6 | True; our texts say "upstream" |
| 17 | Commits 1 and 2 alone would turn a failure that is visible into a success that closes nothing | 1, 2, 8 | True by reading |
| 18 | Commit 1's message says too much: a string id in a patch's series reference, or a patch without an id, does not by itself shorten the result; a patch without its series is dropped only if no other new patch names that series | 3; 2, 7 the last point | True. The message and the text are corrected; B's code is unchanged |
| 19 | B's third commit extends the dry run's closing to the empty case | 7 | True. Said in B's text |

**What they recommend for B, if the maintainer ever asks for it:** confirm a closure by reading that series first,
for the empty case at least (2, 3, 7, 8); or only its first commit, the one that repairs a closure the bot can
make today (1). One reviewer names a fifth way, not taken: A itself closes silently when nothing is pending (6).

## The evidence

| # | Finding | Found by | Done |
|---|---|---|---|
| 20 | `public-no-later-than.py` took GitHub's `base.sha` for the commit a pull request was built on; they differ for two of the four pull requests used | 2, 7 | Repeated here: true for #2925 and #2979. The script now takes the parent of the pull request's first commit. All conclusions stand |
| 21 | #2925's one line is a change of behaviour (`strcmp` became `strcasecmp`), not a detail | all six | It has its own clause wherever the seven are named |
| 22 | Patchwork's own hash of a patch includes its context lines, so a patch mailed with 8 lines of context cannot hash like a commit shown with 3 | 2, 6 | Not checked. The page keeps it as an observation and still claims no cause |
| 23 | The Sync logs right after the 24 mails show 23 of those series still selected as new, and only #2935's absent | 7 | Checked for #2935's run only |

## What is left

- **A:** one more change was made after four reviewers called it ready, so it gets one more short look:
  `2026-12-14T0530Z-x9-round5-review-request.md`.
- **B:** held. Its texts are corrected; its code is as in round 4.
- **The owner's two decisions,** with the six in agreement on both: two pull requests with A first; B not sent
  now and offered in A's text.
