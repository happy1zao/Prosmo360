# round63 — 总控台：plugins.conf + gst_frwk_sp.json

## 两张明文 JSON 在管一切
- `/system/etc/plugins.conf`（策略层，1 行巨型 JSON）
- `/system/etc/gst_frwk_sp.json`（管线层，511 KB，163 个视频流组）

## plugins.conf 关键字段
- `"hdr10_video": {"OV68A40": {"hlg": true, "dlogm": true, "codec_type": 0}}` → HLG/D-LogM 机型级已打开。
- `camera_restrict.video_pano.iso_restrict` 只限制 D-LogM 高 ISO，**没有禁止 hlg**。
- `video_lowlight_ctrl_info.restrict_info.unsupport_item="dlog_m,hlg,normal_enhance"`，只针对单镜 4K 若干 fps。
- `audio_sub_stream_disable_list` 里出现 `video_3840x2160_10000_10bit_hlg`、`..._11988_10bit_hlg`、`video_3840x2880_*_10bit_hlg`、`..._slowmotion_hlg` → 全机型 HLG 组只有单镜 4K/4:3 4K，全景无 hlg 组。
- `image_size.OV68A40.raw_size_*`：24.4MB … 96.77MB, 129.77MB → 单张 RAW 最大约 129.8 MB。
- `custom_user_setting_params` 含 `digital_effect` → 效果是用户可设置项。

## gst_frwk_sp.json 关键组对照
| group_id | main w×h@fps | bitrate | shdr | formal_sensormode | dual_ltm |
|---|---|---|---|---|---|
| video_3840x3840_2997_video_pano | 3840×3840@30 | 65,000,000 | off | 0 | **on** |
| video_3840x3840_4795_video_pano | 3840×3840@48 | 65,000,000 | off | 94 | 无 |
| video_3840x3840_5000_video_pano | 3840×3840@50 | 65,000,000 | off | 93 | 无 |
| video_1920x1920_11988_video_pano | 1920×1920@120 | 70,000,000 | off | 15 | 无 |
| video_3840x2160_11988 | 3840×2160@120 | 95,000,000 | off | 15 | 无 |

三个结论：
1. SHDR 全表 off（连 4K120），不是 8K 特例。
2. 8K30 有 dual_ltm_enable:on，8K48/50 没有 → 最强 DR 差异点（高概率）。
3. 文件 bitrate 65M，实拍 170M → 运行时倍率 + 170M 截断。

## 8K60
表里 3840×3840 只有 2397/2500/2997/4795/5000，无 60。sensor mode 实测见 7680x7680@18(mode10)、1920x1920@22/23/24/25、1920x960@32(mode89)、1920x1920@24(mode65)。8K48/50 用 mode 94/93。
