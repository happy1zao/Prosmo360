# PLAYBOOK — Osmo 360 (OQ101) 逆向总纲

更新时间：2026-12-01

## 1. 硬约束
1. 只做应用层，不碰 bootloader/ABL/eFuse。
2. 一点提示音都不能出。
3. 改动前备份到 /data/local/tmp，能一条 cp 回滚。
4. 每轮写 docs/roundNN 文档。
5. **只改 GUI 活体内存的补丁，重启必丢**（round65 实测）。任何"看起来生效"的方案都要标注"重启是否存活"。

## 2. 两张总控配置
- /system/etc/plugins.conf：策略层。hdr10_video.OV68A40.{hlg,dlogm}=true；camera_restrict 按 mode_profile 限制；image_size 给 RAW 尺寸（最大 129.8MB）；custom_user_setting_params 含 digital_effect。
- /system/etc/gst_frwk_sp.json：管线层，163 个 video_stream_groups。8K30 组有 dual_ltm_enable:"on"，8K48/50 没有；shdr_enable 全表 off；文件 8K bitrate=65,000,000 而实拍 170,000,000。

## 3. cst 正确配方
```
SetPanoModeType(CST_PANO_MODE_PANO)
Sleep 800
SetModeProfile(VIDEO_PANO)
SetVideoFmt(RESOLUTION_1X1_4K, FRAMERATE_P50)
Record(wait_stop_ms=20000, sequences=[{Sleep 3000}])
```
缺 SetPanoModeType 时一切 8K 都返回 -1001（日志 fs_machine on_event MODE_PROFILE fail -1003）。Record 的 -1002 = 停录确认超时。

运行：`LD_PRELOAD=/usr/lib/libdcam_hook.so /usr/bin/dji_cst --cases-file <json> -m <case>`。

## 4. 已验证做不通
- 改 capability.json / camcap blob / 出厂 us json / v_format 节点 → UI 零变化
- 只改 int 列表 → 显示 Unknown
- 只改内存里 21 处 100→120 → 零变化
- 不打 SetPanoModeType 就测 8K → 一律 -1001（假象）

## 5. 任务队列
1. 8K60 录制（正确配方下测 P60）
2. 8K50 动态范围（dual_ltm A/B）
3. 全景 HLG（digital_effect=hlg）
4. 单镜/全景 RAW（jandr 用例出 DNG）
5. 五项能力进 UI（且要重启存活）

## 6. 编号对照
- 1X1_4K=111(8K), 1X1_1920P=115(4K), 1x1_3000P=117(6K)
- 帧率：1=P24,2=P25,3=P30,4=P48,5=P50,6=P60,7=P120,10=P100
- UI 内部 enum：3→24,5→25,6→30,8→48,10→50,11→60,19→100,20→120,23→200,24→240,25→400,26→480
- mode_profile：1=NORMAL, 0x41=BOOST, 0x4a=BOOST_LOWLIGHT, 0x1a=LIVESTREAMING, 0x5a=VIDEO_PANO

## 7. GitHub
仓库 happy1zao/osmo360-live-preview，分支 main。用 github-remote 的 push_files 推文本类成果（docs/、tools/），不推大二进制。
