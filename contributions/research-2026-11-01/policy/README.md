# research-policy: CO-08, CO-15, CO-16, CO-24 (2026-11-01)

(The work area named here is archived: see `docs/work-area-archives.md`.)


Research only. Nothing here was sent, posted or filed.

| path | what |
|---|---|
| `notes/CO-08.md` | U10/T8 SBC-XQ: record check, new capture readings, upstream quirk practice, the operator's test |
| `notes/CO-15.md` | U11: WirePlumber 0.5.19 has no "new device wins"; the configuration routes |
| `notes/CO-16.md` | U9: BlueZ policy, the reason-21 explanation, #294 and the 2020 resume precedent |
| `notes/CO-24.md` | U5: the no-saved-profile case answered from source |
| `scripts/sbc-channel-levels.py` | per-channel SBC signal per second from a btsnoop capture (no addresses printed) |
| `scripts/gitlab.py` | read-only gitlab.freedesktop.org reader (issue/MR + notes via the public discussions JSON) |
| `web/` | raw upstream downloads (GitLab/GitHub JSON, lore Atom and one raw lore mail); third-party public data, unedited |
| `cache/lore-linux-bluetooth-0.git` | full bare clone of lore linux-bluetooth epoch 0 (search subjects with `git log --all --grep`) |
| `progress.log` | the run log |

Raw captures were decompressed only into the session scratchpad (real addresses), never here.

The 14 raw downloads of `web/` (archived with the work area, see `docs/work-area-archives.md`): one raw lore mail, `lore-2020-rfc-resume-luiz.txt` (the 2020 resume RFC cited in `notes/CO-16.md`); two lore search feeds, `lore-q-reconnect-power.atom` and `lore-q-reconnectstartup.atom` (CO-16); seven GitLab issue JSON files: PipeWire issues 5545, 3939, 2291 (twice, as `pipewire-issue-2291.json` and `pw-issue-2291.json`), 1590 and 5416, and WirePlumber issue 1036 (CO-08, CO-15, CO-24); four GitHub JSON files for BlueZ issue 294 (`bluez-294.json`, `-events`, `-comments`) and a BlueZ issue search for "reconnect power" (CO-16). The assignment of each file to a note in the parentheses is inferred from the file names and the note titles, not checked against the notes' citations. `cache/lore-linux-bluetooth-0.git` is a bare clone of the lore linux-bluetooth archive.
