# Round 69 addendum (2026-12-01 02:30-02:50)

## Watcher why-not-restore: root cause partially found

- Manual factory reset -> after 6 s still count=1; log kept printing `already patched`. That was a **fast-path bug**: it only validated the int vector (3 slots), never the label vector, so leftovers were treated as "already injected".
- After fixing the fast path: label pool healthy (`60=1 100=1 120=1`) but `candidates: []` -> the vector object is no longer at that address once the page closes. **The option object only exists while the page is open**; afterwards the old address is a leftover that cannot drive the UI.
- Watcher polling lowered to 1 s and restarted (`fpsunlock.service` active), so it grabs the item the moment the page opens.

## Native 2:1 preview proven live

`r609_streamtest.py` maps all nine 3,145,728 B (2048x1024 NV12) dma-bufs of `dji_camera3`, then samples them 4 times at 0.3 s: `meanY` 17.9–18.05, and the Y-plane tail bytes differ on every round -> the pool is rotating, i.e. a live native stream (still no screen capture).

## 8K60 gate, one more layer confirmed

- us param tree: 8K has only `3840x3840_P24_2_P30` and `3840x3840_P48_2_50`; 4K pano only `1920x1920_P100_P120`.
- `plugins.conf`: `3840x3840_5994` occurs **0 times** (and `1920x1920_5994` 0 times) -> 8K60 is missing from the restriction tables as well, not only from us.

## Files

- `tools/dev/r607_expand.py` v3 (fast-path fixed, BAK stores `l60`)
- `tools/dev/r608_scan.py`, `tools/dev/r609_streamtest.py`, `tools/dev/watch.sh` (1 s poll)
