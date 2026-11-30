# Round 69 · Work log (public)

Time: 2026-12-01 02:00–02:35

## 1. 4K frame-rate item: the recipe finally matches

Confirmed working: target item = the one whose factory label is "60" and int value is 11. Expand it to 3 entries:

- ints `[11, 19, 20]`
- labels `["60","100","120"]`
- the two vectors are always `0x350` apart; writing the count must be accompanied by writing the whole label-pointer array.

Two earlier mistakes:
1. I searched for int==19 (100) and patched a *different* resolution's item, so the 4K page did not change.
2. I set int=19 but left the label pointing to "60" — UI renders by label, so only one "60" remained.

## 2. 4K legality

- 4K120 is real at hardware level: cst shows sensor `Mode 21 1920x1920 @120`, pipelines `DjiMultiRealtimePanoVideoHfr0/1`, main stream `fps=11988 bps=170000000`, 3 s recording succeeded.
- `1X1_1920P` + `P60` is rejected (`-1001`); 60 is the factory default of the 4K slot because that slot belongs to another group (2:1 / 3840x1920, whose us entry has `P25_P30_P50_P60`).
- Capability layer is not the gate: `capability.json` `topmode:video_pano` (14 entries) already contains `P100`/`P120` for `1X1_1920P`.
- Key clue: `plugins.conf` `groups[18].parameter.is_fps_from_ust = true` — options come from the UST param tree, not the capability table. This explains why 20+ rounds of capability.json edits did nothing.

## 3. 2:1 preview: native frame obtained, and it is live

- While preview runs, `dji_camera3` holds nine `3,145,728 B` (2048×1024 NV12) `qcom,dji_cam` dma-bufs.
- Read via `pidfd_open → pidfd_getfd → libc.mmap`, pulled to PC, converted with a pure-Python NV12→PNG writer.
- Content verified real: green status LED glow bottom-right, normal Y-plane sensor noise — not a screen grab.
- New: sampling the same buffers 4× at 0.3 s intervals shows the Y-plane bytes change every round (`meanY ≈ 18`, tail bytes differ) → the pool is rotating, i.e. a live 2:1 stream, not a static frame.

## 4. Auto-rewrite (B path): unreliable, disabled

Watcher was switched to "locate by label 60". Test: force the item back to factory state, wait 6 s → not restored (`candidates: []`). A full unfiltered scan (`r608_scan.py`) no longer finds the vector at that address at all → once the page is closed the object is rebuilt elsewhere, so a fixed address / label-based scan is not dependable. Service stopped; `enabled` left on (it will start again after reboot).

Practical consequence: the reliable method is a one-shot injection *while the page is open*. True persistence requires code-level (A path).

## 5. Next

1. A path: find the 4K v_format node in the UST runtime tree, or hook the GUI filter (`MetaDataCapabilityMeta_getMaxFpsByResolution@0xaf81a0`, `DjiDataIntOptionListNN_*`).
2. One-shot injector script to replace the watcher.
3. 8K60: gateway still us json `3840x3840` lacking `P60`.
4. 8K50 dynamic range / single-lens RAW(DNG): queued.
