# U36: the cross-review after the experiments, and what was checked

Six reviewers (1, 2, 3, 6, 7, 8) read each other's research answers, our reaction to them
(`2026-12-15T0300Z-u36-research-findings-and-checks.md`) and the experiments of 2026-12-15
(`results/u36-laptop-probe-2026-12-15/`, `results/u36-emulator-2026-12-15/`). Their texts are kept outside this
repository. They are opinions and evidence, weighed here. Nothing is sent upstream; no new experiment was run for
this page.

## 1. What all six now say

- The experiments settled what the first round disputed: GNOME is not needed; a started stream decides; a
  host-side link disconnect does not stop the headset; refused, it retries a few times and stops; 2 to 3 s is too
  short; current upstream completes a link-only return by itself.
- **The matter is ready for a question on the linux-bluetooth list.** Not for a patch, and not with a mechanism or a
  number chosen in the mail.
- The owner's two principles stand: the disconnect has to be remembered past the end of the link, and in one
  central place.

## 2. Where our own account said more than the runs showed

All of these were ours, all are corrected in the records with this page.

| We wrote | What the runs support | Raised by |
|---|---|---|
| "GNOME is not involved" | GNOME is not *needed* to reproduce it | 2, 7 |
| "A different teardown is not the fix" | A host-side link disconnect is not. Suspending the stream before the disconnect was not tested as such (section 3) | 2, 3, 6, 7, 8 |
| "it pages three times and then stops" | In each of three refusal runs it paged three times; none followed in the time watched (up to 113 s). A count of three and a budget of about 8 s cannot be told apart | 1, 2, 3, 7 |
| "about 10 s outlasts it"; "2 to 3 s would catch the first page and let the second in" | A refusal of 10 s after the link's end would have covered every page seen. Neither sentence was tested by lifting the refusal at that time | 1, 2, 3, 7, 8 |
| "9 of 10" on upstream master | The profiles came back 10 of 10; `Device1.Connected` came back 9 of 10 (the tenth is BT-31) | 2, 7 |
| "current BlueZ is worse" | Current BlueZ connects the profiles itself after a bonded device's link returns; the change that does so repairs a real problem and is not a fault | 2, 3, 7 |
| the upstream revision as `7ee714ce5` | Full id `7ee714ce58a25b5c350294d80d34b7428ac50706`, the tip of `master` at `git.kernel.org/pub/scm/bluetooth/bluez.git` when fetched on 2026-12-15; one reviewer could not find it on a mirror | 7 |

Also true, about the experiment itself: the refusal used the public `Blocked` property, which removes and
re-creates the device's services and stores the flag. It measured the headset's reaction to a rejected page. It
was not a trial of a fix (1, 2, 8).

## 3. The open hypothesis: suspend the stream, then disconnect

Reviewers 2, 3, 6, 7 and 8 ask whether experiment C already contains "stream started, suspended, then
disconnected". **Checked in bluetoothd's log: one of the five idle runs does, the other four do not.**

| Idle run | The stream on that connection | Disconnect | Came back |
|---|---|---|---|
| 1 (03:43:48) | started 03:43:29.497 (`START request succeeded`), **suspended 03:43:46.554** (`SUSPEND request succeeded`, `STREAMING -> OPEN`) | 03:43:48.329, **1.77 s after the suspend** | no, in the 20 s watched |
| 2 to 5 | never started on that connection (`OPEN -> CLOSING` at the disconnect, no START before it) | — | no |

So there is one case of a suspend shortly before the disconnect, and the headset stayed away. One case is a
lead. If it holds with the disconnect at once after the suspend, the remedy for this headset could be a small
change in the audio disconnect path, with no hold at all; it would not answer the general question of what
Disconnect means. This is the experiment that could change the question to the list, and it is cheap.

## 4. Source points the reviewers disagreed on, checked

| Point | Who | Checked | Result |
|---|---|---|---|
| A block set from inside the daemon does not come back to it as an event | 1, 3, 6 yes; 2, 8 cautious | Kernel `net/bluetooth/mgmt.c` `block_device()`: `mgmt_event(MGMT_EV_DEVICE_BLOCKED, …, sk)`, the last argument being the socket to skip | True |
| A temporary block does not outlive a daemon restart | 1, 6 yes; 3, 7, 8 doubted | `clear_blocked()` at adapter start (read for the previous page) | True for a restarted daemon. Open: the time until the restart; two owners of one list; other management clients see the events |
| The daemon cannot count rejected pages | 6, 2, 7 | Kernel `hci_conn_request_evt()`: on the reject list it calls `hci_reject_conn()` and leaves, no management event | True. A quiet period restarted by each rejected page (1) cannot be built on the reject list as it is; a fixed time can |
| Refusing the page and accepting-then-dropping are different for the headset | 1, 2, 6, 7, 8 | Not measurable from records | Open. Experiment D is the nearest thing (the host drops an established link; the headset came back 3 of 3), which speaks against accept-then-drop, but it was the original link, not a returned one |
| BT-31: the event is missing from the capture itself | 7 | The raw log: in the anomalous run no `MGMT Event: Device Connected` appears at all, and `Auth Complete` precedes the `Read Remote Extended Features` event; in a normal run the order is the other way round and the event follows a Remote Name Request | True. The cause is therefore below bluetoothd. A design that relies on bluetoothd's `connected_callback()` alone would not have seen that link |
| Related upstream work | 2, 7 | The local list archive: "input: Do not re-page HID devices that disconnected on purpose" (2026-11-21 to 12-01, applied as `82e9f0dac`); "[PATCH BlueZ v4 16/39] device: Fix accepting profiles before connection is known" (the maintainer, 2026-12-11) | Both exist. The first is a precedent for "a deliberate disconnect is not a link loss", for the host's own reconnects; the second concerns GATT and the same ordering problem, and is not about U36 |

## 5. Process points, accepted

- **The owner's one-word "Connected." was taken as the word to start all of B to E** (6, 7). It may have meant only
  that the headset was on. The batch included the runs that write a flag into the daemon's storage. For the next
  batch the question is put plainly and the answer awaited.
  *The owner, later the same day: he had been asked to say when the headset was connected so that the tests
  could run, and "Connected." was that answer; the reading was right.*
- **The probe printed "Blocked set back to false" without checking** (7). The second version of the probe sets the
  property, reads it back and stops with an error if it did not change. The state was verified by hand after the
  first batch (`Blocked=false`).
- The idle runs came after the started runs, on one device; later comparisons should be in mixed order (7).

## 6. What follows

**For the question to the list** (all six: draft it now): BlueZ's own gap first, the specification as context (6);
the measurements as measurements; one headset tested and said so (1); the options named and none chosen: a hold of
fixed length, a stronger disconnect that an application asks for, or no change with a narrower remedy (2, 7, 8);
the 2017 auto-connect behaviour for LE stays; `Blocked` cannot be the hold; a second defect seen on the way is
separate.

**Experiments that would change that question, in order of what they could change.** None is run; each needs the
headset switched on and the owner's explicit word.

| | Experiment | Why |
|---|---|---|
| 1 | Suspend, then disconnect after 0, 0.5, 1 and 2 s; against a started stream with the same waits; mixed order | Section 3: could replace the hold by a small change for this class of headset |
| 2 | Refuse for exactly 10 s after the link's end, lift it, watch two more minutes | Tests the number instead of predicting it |
| 3 | Accept the returning link and end it at once, each time | Whether the daemon-only design makes the headset give up, or loop |
| 4 | The Shure, with 1 and 2 | Whether this is one headset |
| 5 | Which voice prompt | Corroboration only |

The second version of the probe has these modes (`suspended` with a delay, `hold`, `drop`). It has been run only
in its plan-only form.
