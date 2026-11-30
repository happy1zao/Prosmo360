# round63 — 总控台：plugins.conf + gst_frwk_sp.json

## 两张明文 JSON 在管一切
- `/system/etc/plugins.conf`（策略层，1 行巨型 JSON）
- `/system/etc/gst_frwk_sp.json`（管线层，511 KB，163 个视频流组）

## plugins.conf 关键字段
- `"hdr10_video": {"OV68A40": {"hlg": true, "dlogm": true, "codec_type": 0}}`
- `camera_restrict.video_pano.iso_restrict` 只限制 D-LogM 高 ISO，没有禁止 hlg。
- HLG 组只存在单镜 4K / 4:3 4K（`video_3840x2160_*_10bit_hlg`、`video_3840x2880_*_10bit_hlg`、`..._slowmotion_hlg`），全景无 hlg 组。
- `image_size.OV68A40.raw_size_*` 最大 129.77 MB。
- `custom_user_setting_params` 含 `digital_effect`。

## gst_frwk_sp.json 关键组
| group_id | main | bitrate | shdr | formal_sensormode | dual_ltm |
|---|---|---|---|---|---|
| video_3840x3840_2997_video_pano | 3840x3840@30 | 65,000,000 | off | 0 | on |
| video_3840x3840_4795_video_pano | 3840x3840@48 | 65,000,000 | off | 94 | 无 |
| video_3840x3840_5000_video_pano | 3840x3840@50 | 65,000,000 | off | 93 | 无 |
| video_1920x1920_11988_video_pano | 1920x1920@120 | 70,000,000 | off | 15 | 无 |
| video_3840x2160_11988 | 3840x2160@120 | 95,000,000 | off | 15 | 无 |

三个结论：
1. SHDR 全表 off（连 4K120），不是 8K 特例。
2. 8K30 有 dual_ltm_enable:on，8K48/50 没有 → 最强 DR 差异点。
3. 文件 bitrate 65M vs 实拍 170M → 运行时倍率 + 170M 截断。
