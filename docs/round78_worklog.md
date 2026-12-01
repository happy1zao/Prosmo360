# Round 78 — 撤掉守护、回到原厂，并把"为什么这条路线本身不对"讲清楚

## 做了什么

- `systemctl stop/disable fpsunlock`
- 删除 `/etc/systemd/system/gui.service.d/10-fpsunlock.conf`，`daemon-reload`
- 确认没有 `watch.sh` 常驻进程残留
- 设备回到"无任何注入"的状态：4K 帧率菜单恢复原厂单项 100

## 现状观测（撤掉之后）

```text
load 7.32 / 4.62 / 1.99   (8 核)
Mem 2613 MB total / 2521 MB used / 92 MB free
qmmf-server 240% CPU, RES 702 MB
dji_camera3 25% CPU
weston 16% CPU
```

- `qmmf-server` 长时间 240% 是全景预览/编码管线的正常重负载，不是守护造成的
- 内存常年只剩 ~90 MB 空闲，这台机器本来就在内存边缘运行，所以"每秒扫 2 GB"的守护不该做

## 本质结论

1. 列表是"现建"的：GUI 打开页面/切分辨率时按能力表重新构建，RAM 补丁每次被覆盖回 `[100]`
2. 常驻守护追重建是策略错误：每轮扫 ~2 GB（0.44 s），且标签必须写进堆空隙，有踩坏风险
3. 该机 systemd 不可靠：`RequiresMountsFor` 触发 Condition 跳过、`gui.service` drop-in 开机未执行

## 正确路线

改生成逻辑而非生成结果：对 `MetaDataCapabilityMeta_PostRecordFormat@0xaf54c0` 做 ELF 字节补丁，使 `115 + VIDEO_PANO` 时追加 100 与 120 两项。一次性、重启生效、无需守护、不碰运行时内存。回滚：备份 + push 回去 + reboot。
