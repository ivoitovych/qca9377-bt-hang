# The originally attached test program, unmodified, against the pushed commit (2026-12-03)

- **Program:** `gvfs-cdda-track-test.py`, SHA-256 `3e52485addf56cc80d9cee923d79de84dc6f1b361b54dc9da56b4ab0f7b6e520`.
  It is the file uploaded to !369's description on 2026-11-07, copied byte for byte.
- **Sources:**
  - the pushed commit `5b722652`, from the fork branch `cdda-refuse-invalid-tracks`;
  - GNOME master `926dd3c`, its parent.
- **Environment:** an ubuntu:26.04 container, gcc 15.2.0, libcdio 2.2.0 (source tree beside the checkouts) and
  libcdio-paranoia 10.2+2.0.2, as the description states.
- **Command,** as the description instructs, from each checkout:
  `python3 gvfs-cdda-track-test.py daemon/gvfsbackendcdda.c ../libcdio-2.2.0 <first> <track> [--data 3]`.

| Arguments | Description's table | master `926dd3c` | pushed `5b722652` |
|---|---|---|---|
| `2 4` | reads | reads 3,528,000 PCM bytes, EOF | reads 3,528,000 PCM bytes, EOF |
| `97 99` | reads | reads | reads |
| `2 1` | refused | opens sectors -401 to -401 | refused |
| `2 5` | refused | opens sectors 4500 to -401 | refused |
| `1 3` | reads | reads | reads |
| `1 3 --data 3` | refused | opens sectors 3000 to 4499 | refused |
| `1 2 --data 3` | reads | reads | reads |

- **Result:** all seven rows match the table on both columns. It compiled and ran with no warning or error.
- **Files:** `results.tsv` (the exact command per row), `versions.txt` and `program-sha256.txt`. The full log is in
  the private local backup.
