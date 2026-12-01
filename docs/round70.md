# Round 70 (2026-12-01 18:15–18:25)

## Correction: the service was never gone

After a 10-hour uptime reboot, `/etc/systemd/system/fpsunlock.service` still existed, `is-enabled` = enabled, `is-active` = active. What resets is the three fps options, not the service.

## Why it could not re-inject after reboot

- ASLR moved everything: old `ICNT=0x7fa18a29d0 / SCNT=0x7fa18a2d20` now read 0; the label pool moved to `0x7fa5856586`.
- The label layout is `[len][00]"WE"[digit][00]…`, and pointers may point at the *string head* (2 bytes before the digits). Exact-match on the digit address therefore fails on every fresh boot — this is the real root cause of "works until reboot".
- The old scanner also scanned ~200 MB every second, saturating one core and printing 17k log lines, so it often missed the one-second window while the page was open.

## Watcher v2 (`r611_watch.py`)

- Label addresses are scanned once and cached at `/data/local/tmp/fps_label_cache.json` (validated by the `[len][00]"WE"` header, rebuilt on GUI restart).
- Per round it scans only rw mappings ≤256 KB (~4 MB total) → 0.27 s per round (0.79 s cold).
- Pointer match now allows ±4 bytes to tolerate the string-head layout.
- `watch.sh` polls every 1 s and appends to the log only on a successful `APPLIED`.

## Current state

- Service active, label pool correctly identified, `candidates: []` while the page is closed — by design, the option object only exists while the page is being built.
- Verification still pending: open the 4K fps page for 1–2 s and see whether it auto-expands to 60/100/120.
