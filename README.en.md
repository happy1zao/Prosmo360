# Prosmo360

Live 2:1 dual-fisheye preview, device reverse engineering and programmability tools for the
Osmo 360 (1st gen): pull the camera preview stream on a PC without the phone app, screenshots or
shooting the screen - plus controlled modifications of the stock GUI.

> **Disclaimer**: research and study only, on hardware you legally own and are allowed to modify.
> Not affiliated with DJI.

## Status

| Item | State |
|---|---|
| 2:1 dual-fisheye live preview (relay / read-while-recording) | working |
| 4K panorama frame-rate cell showing **100 / 120** | achieved, survives cold boot |
| 8K60 | not achieved (no P60 key in the capability tree) |
| Single-lens / panorama RAW (DNG) | not available |

How the 4K frame-rate hack works, and the root causes behind its flakiness (`/etc` overlay vs.
early systemd unit parsing, plus a 94 MB overlay partition filled by crash dumps), are documented
in [4K panorama frame-rate 100/120](docs/fps-100-120.en.md).

## Quick start

```bat
git clone https://github.com/happy1zao/osmo360-live-preview.git
cd osmo360-live-preview
py -3 -m pip install -r requirements.txt
```

Requires `adb` and `ffmpeg` on PATH (or `ADB` / `FFMPEG` env vars), a rooted camera, and
`ADB_SERIAL` for multi-device setups.

```bat
start_preview.bat        :: relayed preview (one click on Windows)
pano_live.bat            :: read-while-recording 2:1 preview
```

## Layout

| Path | Contents |
|---|---|
| `osmo360/` | Python package: `transport`, `video`, `audio`, `control`, `session`, `pipeline`, `live` |
| `probe/` | On-device C probe, camera-side scripts, cross-compile and rollback |
| `tools/pc/` | PC-side analysis and preview scripts |
| `preview.py` | Preview window + console |
| `docs/` | Onboarding, status, preview guide, 4K frame-rate deep dive |

## Docs

- [Start Here (English)](docs/00_START_HERE.en.md) · [快速上手（中文）](docs/00_START_HERE.zh.md)
- [Status (English)](docs/01_STATUS.en.md) · [状态与里程碑（中文）](docs/01_STATUS.zh.md)
- [Detailed Guide (English)](docs/preview-guide.en.md) · [预览详解（中文）](docs/preview-guide.zh.md)
- [4K panorama frame-rate 100/120 (English)](docs/fps-100-120.en.md) · [中文](docs/fps-100-120.zh.md)

## License

[MIT](LICENSE) © 2026 happy1zao
