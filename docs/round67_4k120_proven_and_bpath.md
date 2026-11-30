# Round 67 — 4K120 proven; B path (boot watcher) landed; 2:1 preview root = proxy stream

## 1. 4K120 is available at hardware level

cst case (`SetPanoModeType` -> `SetModeProfile(VIDEO_PANO)` -> `SetVideoFmt(1X1_1920P, P120)`) exits 0 and records 3s.

Evidence from cam.log:

```
_camdev_get_current_recording_bps: stream_index=0 cnode_v_format->1920x1920 fps=11988 bps=170000000
_camdev_get_current_recording_bps: stream_index=1 cnode_v_format->2048x1024 fps=2997 bps=8000000
CHIUSECASE CreateDescriptor() Pipeline[DjiMultiRealtimePanoVideoHfr0]
        Selected sensor Mode W=1920, H=1920 Mode=21 frameRate: 120
```

sensor mode 21 = 1920x1920@120, dual pipeline Hfr0/Hfr1. So UI hiding 120 is purely GUI-side option filtering; us json already lists `1920x1920` with `P100_P120`.

## 2. Memory patch geometry (reproducible)

Option item = two vectors `[count(4)][pad(4)][ptr(8)]`; ICNT and SCNT are always 0x350 apart.

This round: ICNT=0x7fa18a29d0, SCNT=0x7fa18a2d20 (label `0x7f9f356590` = "100").
Patch: ICNT.count=3, IDATA=[11,19,20]; SCNT.count=3, labels 60/100/120.

Pitfalls fixed: locate int vector by `SCNT-0x350`, not by local +-0x800 search; heap may cross the 64MB boundary, so scan twice (64MB then 256MB).

## 3. B path: systemd boot watcher

- `/data/opt/fpsunlock/r604_apply.py` (v2, fast path + two-stage scan)
- `/data/opt/fpsunlock/watch.sh` (every 3s, `pidof dji_gui_on_disp0`, log to `/data/opt/fpsunlock/log.txt`)
- `/etc/systemd/system/fpsunlock.service` (`Restart=always`, enabled)

Boundary: option objects are page-scoped; after the page rebuilds, the watcher restores 60/100/120 within ~3s, i.e. "open fps page, 2-3s later three items appear", not permanent.

Gotchas: `/system/bin/sh` does not exist (use `/bin/sh`, 203/EXEC otherwise); use absolute `/usr/bin/python3`.

## 4. Root of the 2:1 preview stream

`gst_frwk_sp.json` group `filter_param` = `main_stream_encode` / `proxy_stream_encode` / `lv_front_disp` (556x314).
Combined with cam.log `stream_index=1 -> 2048x1024 @29.97, 8Mbps`, the 2:1 preview is the **proxy stream** produced inside `dji_camera3`'s own gst pipeline (`gstd` pipeline list is empty).

Two native entry points: pre-encode NV12 dmabuf (2048x1024, 3,145,728B) or the encoded proxy stream (idr-interval 20).

## 5. P3 frame grab works (no more EIO)

`pidfd_open(434) -> pidfd_getfd(438) -> libc.mmap(PROT_READ, MAP_SHARED)` maps dji_cam dmabufs successfully (`r606_dmabuf_grab.py`).
Device python has no `mmap` module, must use ctypes libc calls.

## 6. Next

1. A: find the GUI fps option-list builder/filter. `ArchwayCamera_loadFpsValueArray@0x67f210` only builds the 12-item label table (only caller `0x67e4e4` in `ArchwayCamera__Init`). Candidates: `DjiDataIntOptionListNN_*` fillers and `MetaDataCapabilityMeta_getMaxFpsByResolution@0xaf81a0`.
2. 2:1 native frame: run `r606` while preview is live, dump the 3MB NV12 buffer.
3. 8K60: still blocked by us json `3840x3840` having no `P60`.
