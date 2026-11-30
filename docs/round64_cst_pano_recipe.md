# round64 — cst 正确调用配方（关键更正）

## 结论：切换全景模式必须先设 pano_mode_type
```
SetPanoModeType(CST_PANO_MODE_PANO)
Sleep 800
SetModeProfile(VIDEO_PANO)        ← 通过
SetVideoFmt(1X1_4K, P50)          ← 通过
Record(...)                        ← 已真正启动
```
- 只发 SetModeProfile(VIDEO_PANO) → -1001，日志 `fs_machine(cs_topmode_common_video) on_event MODE_PROFILE fail -1003`。
- 先发 SetPanoModeType 再切 → 通过，失败点后移到 Record 的 -1002（停录确认超时，3 次重试后放弃）。
- 因此此前“8K60 被服务层准入表拒绝”的结论作废，需在正确 topmode 下重测。

## 本轮动作
- 改 gst_frwk_sp.json：8K48/50 加 dual_ltm_enable:"on"，克隆 video_3840x3840_5994_video_pano（164 组）；为排查已还原原始 163 组（备份 /data/local/tmp/gst_before.json）。
- 设备重启一次清相机栈；GUI 重启导致内存注入的 4K 三项失效。
- capability.json 当前 105,279 B（md5 c236cb1b…），/system 现为只读，改前需 mount -o rw,remount /。
