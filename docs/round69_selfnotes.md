# Round 69 · Self notes (addresses / recipes / pitfalls)

## 1. The only correct 4K 3-item injection (verified this round)

```
PID  = dji_gui_on_disp0 (3643 stable)
ICNT = 0x7fa18a29d0      # int vector count
IDATA= 0x7fa18a29d8      # int elements
SCNT = 0x7fa18a2d20      # str vector count  <- always ICNT + 0x350
SDATA= 0x7fa18a2d28      # label pointers
labels: 60=0x7f9f356586  100=0x7f9f356590  120=0x7f9f35659c
write: ICNT count=3, ints=[11,19,20]
       SCNT count=3, ptrs=[0x7f9f356586,0x7f9f356590,0x7f9f35659c]
```

Rules:
- int and label must be written together. int=19 with label still "60" → UI renders by label → single 60 remains.
- Identify target by: factory count==1 AND int==11 AND first str pointer → "60" text. Never identify by int==19.
- Head layout: `[count u32][pad u32][elem...]`; str elements are 8-byte pointers to UTF-16LE strings whose 4-byte header is `[len][00][57][45]`.

## 2. B-path watcher failure (reproduced)

Reset item to count=1 / int=11 / ptr→60, wait 6 s → still count=1, not restored. `r607_expand.py 60 dry` prints `labels: 60=1 100=2 120=1` / `candidates: []`. `r608_scan.py` (unfiltered) does not list `0x7fa18a2d20` at all → that block is a leftover after the page rebuild; readable/writable but not live.

Conclusion: object migrates when the page closes. Watcher stopped (`systemctl stop fpsunlock.service`); unit still `enabled`.

## 3. Other vector families (do not touch)

`0x7f8d9bcf08 / 0x7f8d9bd600 / 0x7f8d9bd808 / 0x7f8d9bdf00 / 0x7f8d9be108 / 0x7f8d9be800` = count-1 single-element 60/100/120 vectors (likely per-slot slow-motion). `0x7fa1846490/0x7fa18467b0` are display-pointer pairs (first dword is not count, values like 0x9F35568C).

## 4. Native 2:1 capture (verified live)

```
python3 /data/local/tmp/r606_dmabuf_grab.py 4941
→ 9 × 3,145,728 B (2048x1024 NV12)
PC: python.exe tools\pc\nv12_to_png.py dump\native_2048x1024_nv12.raw 2048 1024 out.png
```
- `/proc/<pid>/mem` on dmabuf → EIO. Must use `pidfd_open(pid) → pidfd_getfd(fd) → libc.mmap(PROT_READ|MAP_SHARED)`.
- `r609_streamtest.py`: 4 rounds × 0.3 s, Y bytes change each round → live rotating pool. Recording state only has 720x512 (552,960 B) blank pool, meanY 1.87.

## 5. Config truth

- `capability.json` → `camcap_video_format` → `topmode:video_pano num=14` contains `1X1_1920P` `P100/P120`.
- `plugins.conf` → `plugins_configs[0].groups[18].parameter.is_fps_from_ust = true`.
- `dji_default_camera_ov68a40_us.json`: `1920x1920` only `P100_P120`; `3840x3840` only `P24_2/P30/P48_2_50` (8K60 gate).
- `gst_frwk_sp.json`: `filter_param` = `main_stream_encode` / `proxy_stream_encode`(idr-interval=20) / `lv_front_disp`(556x314).

## 6. Scripts this round

- `tools/dev/r608_scan.py` — unfiltered label-vector scan (diagnose whether the target is still alive)
- `tools/dev/r609_streamtest.py` — repeated sampling of 3 MB preview dma-bufs
- `tools/dev/r607_expand.py` — label-based locate + apply/dry; trust lowered, use only with page open

## 7. TODO

1. A path: locate 4K v_format node in UST tree, or hook filter table at `0xaf81a0`.
2. One-shot injector for page-open workflow.
3. 2:1 continuous capture with timestamps.
4. 8K60: add P60 combination to us `3840x3840` + clone gst groups.
