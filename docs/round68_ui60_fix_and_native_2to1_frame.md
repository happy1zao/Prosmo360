# Round 68 — fix "only 60 left", capability truth, first native 2:1 frame captured

## 1. Owning the mistake: injecting 60 was wrong

Symptom: the 4K frame-rate page showed only "60". Cause: the previous injection set was `[11,19,20]` and the GUI synced the selected item back into the param (11 = 60fps). 60 does not exist: cst `SetVideoFmt(1X1_1920P, P60)` returns `failed(-1001)`.

Fixes: reset param to `P100` via cst; injection set is now two items (int `[19,20]`, labels `["100","120"]`); `r604_apply.py` now read-back verifies.

## 2. Capability allows 120; options come from UST

`capability.json` -> `camcap_video_format` -> `topmode:video_pano num=14` contains `1X1_1920P` with both `P100` and `P120`. GUI-side filtering hides 120.

`plugins.conf` -> `plugins_configs[0].groups[18].parameter.is_fps_from_ust = true` — the fps options come from the **UST param tree**, which is why capability.json edits never worked.

## 3. Native 2:1 frame captured

GUI in preview state: `dji_camera3` holds 9 x 3,145,728 B (2048x1024 NV12) `qcom,dji_cam` dma-bufs. Path: `pidfd_open(434) -> pidfd_getfd(438) -> libc.mmap(PROT_READ, MAP_SHARED)`. Pulled and converted (pure Python NV12->PNG): a real 2048x1024 image with sensor noise.

3MB pool only exists while preview is live; in cst record mode the pool is 720x512 (552960 B) and blank. Encoded 552960 B buffers start with `00000001 41ec...` (HEVC VPS).

## 4. Tools added

`nv12_to_png.py`, `hevc_nal_probe.py`, `r606_dmabuf_grab.py`, `t_4k100.json`, `r604_apply_fps.py`.
