# round64 — cst 正确调用配方（关键更正）

```
SetPanoModeType(CST_PANO_MODE_PANO)
Sleep 800
SetModeProfile(VIDEO_PANO)
SetVideoFmt(1X1_4K, P50)
Record(...)
```
- 只发 SetModeProfile(VIDEO_PANO) → -1001，日志 `fs_machine(cs_topmode_common_video) on_event MODE_PROFILE fail -1003`。
- 先发 SetPanoModeType 再切 → 通过；失败点后移到 Record 的 -1002（停录确认超时，不代表录制失败）。
- 因此此前"8K60 被服务层准入表拒绝"的结论作废。

## 回滚
- `cp /data/local/tmp/gst_before.json /system/etc/gst_frwk_sp.json`（163 组原版）
- `cp /data/local/tmp/cap_before_p60.json /system/etc/capability.json`（105,029 B 最原始）
