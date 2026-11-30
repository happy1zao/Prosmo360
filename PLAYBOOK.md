# 00 PLAYBOOK — Osmo 360 (OQ101) 逆向总纲

更新时间：2026-11-30

## 1. 硬约束
1. 只做应用层，不碰 bootloader/ABL/eFuse。
2. 一点提示音都不能出。
3. 改动前备份到 /data/local/tmp，能一条 cp 回滚。
4. 每轮写 docs/roundNN 文档。

## 2. 当前状态
- 4K 帧率三项 60/100/120 通过活体 GUI 内存注入实现，GUI 重启即失效。
- 注入配方：选项项 = int 列表(内部 enum) + str 列表(标签，UTF-16LE，每串前 4 字节头 05 00 57 45)。改 count 时要把标签指针整段写入，标签按该项自身 str 下标取。
- enum：3→24,5→25,6→30,8→48,10→50,11→60,19→100,20→120,23→200,24→240,25→400,26→480。

## 3. 两张总控配置
- /system/etc/plugins.conf：策略层。hdr10_video.OV68A40.{hlg,dlogm}=true；camera_restrict 按 mode_profile 限制 ISO/FOV/EIS/digital_effect；image_size 给 RAW 尺寸（最大 129.8MB）；custom_user_setting_params 含 digital_effect。
- /system/etc/gst_frwk_sp.json：管线层，163 个 video_stream_groups。每组 main_stream_info(w/h/fps/format/bitrate) + group_param(shdr_enable/formal_sensormode/dual_ltm_enable/EIS)。
  - 8K30 组有 dual_ltm_enable:"on"，8K48/50 没有 → 8K50 动态范围差的最强嫌疑。
  - 文件 8K bitrate=65,000,000，实拍 170,000,000 → 运行时倍率 + 170M 上限。
  - shdr_enable 全表 off（含 4K120）。

## 4. cst 正确配方（踩过的坑）
```
SetPanoModeType(CST_PANO_MODE_PANO)
Sleep 800
SetModeProfile(VIDEO_PANO)
SetVideoFmt(RESOLUTION_1X1_4K, FRAMERATE_P50)
Record(wait_stop_ms=20000, sequences=[{Sleep 3000}])
```
缺 SetPanoModeType 时 SetModeProfile 与任何 8K 分辨率都返回 -1001（日志 fs_machine on_event MODE_PROFILE fail -1003）。这是顺序问题，不是权限问题。Record 的 -1002 = 停录确认超时，不代表录制失败。

运行：`LD_PRELOAD=/usr/lib/libdcam_hook.so /usr/bin/dji_cst --cases-file <json> -m <case>`。cst 会置 DebugMode.mode_setting enable=1，收尾还原。

## 5. 已验证做不通
- 改 capability.json / camcap blob / 出厂 us json / v_format 节点 → UI 零变化
- 只改 int 列表 → 显示 Unknown
- 只改内存里 21 处 100→120 → 零变化
- 不打 SetPanoModeType 就测 8K → 一律 -1001（假象）

## 6. 任务队列
1. 8K60 录制（正确配方下先测 P60 真实错误码）
2. 8K50 动态范围（原始 vs dual_ltm_enable:"on" 对照）
3. 全景 HLG（digital_effect=hlg，看组名与 ISP）
4. 单镜/全景 RAW（jandr 用例出 DNG；全景 RAW 反推参数）
5. 把 1–4 加进 UI（注活体数组）

## 7. 编号对照
- 1X1_4K=111(8K), 1X1_1920P=115(4K), 1x1_3000P=117(6K)
- 帧率：1=P24,2=P25,3=P30,4=P48,5=P50,6=P60,7=P120,10=P100
- mode_profile：1=VIDEO_NORMAL, 0x41=BOOST, 0x4a=BOOST_LOWLIGHT, 0x1a=LIVESTREAMING, 0x5a=VIDEO_PANO
