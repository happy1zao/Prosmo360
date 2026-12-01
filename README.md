# Prosmo360

Osmo 360（一代）2:1 双鱼眼实时预览、设备逆向与可编程化工具集：在 PC 上取到相机预览流，
不依赖手机 App、不截屏、不拍屏；同时对原厂 GUI 做可控改造。

> **免责声明**：仅供学习与研究，仅限在本人合法持有且获准改造的设备上使用，与 DJI 无隶属关系。

## 当前进展

| 项目 | 状态 |
|---|---|
| 2:1 双鱼眼实时预览（中继 / 录制中边写边读） | 可用 |
| 4K 全景帧率格显示 **100 / 120** | 已达成，冷启动自动生效 |
| 8K60 | 未达成（能力树无 P60 键） |
| 单镜 / 全景 RAW(DNG) | 未打通 |

4K 帧率的机制、根因与坑（`/etc` overlay 与 systemd 早期解析、94 MB overlay 被崩溃转储占满）
见 [4K 全景帧率 100/120](docs/fps-100-120.zh.md)。

## 快速开始

```bat
git clone https://github.com/happy1zao/osmo360-live-preview.git
cd osmo360-live-preview
py -3 -m pip install -r requirements.txt
```

前置：`adb` 与 `ffmpeg` 在 PATH 中（或用环境变量 `ADB` / `FFMPEG` 指定路径），相机已 root，
设备序列号通过 `ADB_SERIAL` 指定（单设备可留空）。

```bat
start_preview.bat        :: 中继预览（Windows 一键）
pano_live.bat            :: 录制中 LRF 边写边读 2:1 预览
```

## 目录

| 路径 | 内容 |
|---|---|
| `osmo360/` | Python 包：`transport`、`video`、`audio`、`control`、`session`、`pipeline`、`live` |
| `probe/` | 设备端 C 探针、相机端脚本、交叉编译与回滚 |
| `tools/pc/` | PC 侧分析与预览脚本 |
| `preview.py` | PC 预览窗口 + 控制台 |
| `docs/` | 上手、状态、预览详解、4K 帧率专题 |

## 文档

- [快速上手（中文）](docs/00_START_HERE.zh.md) · [Start Here (English)](docs/00_START_HERE.en.md)
- [状态与里程碑（中文）](docs/01_STATUS.zh.md) · [Status (English)](docs/01_STATUS.en.md)
- [预览详解（中文）](docs/preview-guide.zh.md) · [Detailed Guide (English)](docs/preview-guide.en.md)
- [4K 全景帧率 100/120（中文）](docs/fps-100-120.zh.md) · [English](docs/fps-100-120.en.md)

## 依赖

Python 第三方包见 [`requirements.txt`](requirements.txt)。`adb`、`ffmpeg` 为外部二进制，不在 pip 依赖内。

## 许可

[MIT](LICENSE) © 2026 happy1zao
