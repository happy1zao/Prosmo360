# Round 77 — 开机自启终于查清：一个条件把服务整条命都掐了

## 结论先说

4K 全景帧率页现在稳定是 **100 / 120 两项**（用户确认），守护 `fpsunlock.service` 在本次开机后 `active` 且真实写入了内存（日志 `APPLIED ... verify=True`）。

之前"每次重启都只有 100"的根因不是守护逻辑错，而是 **systemd 开机时把这个 unit 直接跳过了**：

```text
ConditionResult=no      ← 未满足条件，job 被判"不执行"
ExecMainStartTimestamp= ← 空，说明进程从没被拉起来
Result=success          ← 但 systemctl 还返回成功，极具迷惑性
```

罪魁是 `[Unit]` 里的这一行：

```ini
RequiresMountsFor=/data
```

它在这套定制 systemd（`/data`、`/etc` 都是 overlay + `x-systemd.automount`）上会引入一个开机时无法满足的条件，于是 unit 被静默跳过；连后来加的 `fpsunlock.timer`（同样带条件）也一起被跳过。

改成：

```ini
[Unit]
Description=Osmo360 4K frame-rate item unlock watcher
After=data.mount
StartLimitIntervalSec=0
```

去掉 `RequiresMountsFor`、去掉 `Nice=-5`（同样在这套 systemd 上不可靠），服务即可正常 `start`、`active`、`Restart=always` 生效。

## 额外兜底：跟 GUI 服务走

给 `gui.service` 加 drop-in（不改厂商原文件）：

```text
/etc/systemd/system/gui.service.d/10-fpsunlock.conf
[Service]
ExecStartPost=/bin/sh /data/opt/fpsunlock/ensure_watch.sh
```

`ensure_watch.sh` 现在只做一件事：`systemctl start fpsunlock.service`（幂等），并往 `ensure.log` 记录时间、返回码和状态，方便重启后取证。

## 守护配方（r632，已验收）

```text
vi+0x20 = count=2      ints 从 +0x28，4 字节步进 → [19, 20]（100/120）
vs = vi+0x350          count=2，指针 8 字节步进
标签块（自建在 vi 尾部空闲区）:
  [u16 len=2+位数+1][ASCII "WE"][UTF-16LE 数字][00 00]
  指针 = 块起始 + 4
```

- 判别：`vi` 含 19 不含 20、`vs` 项数与 `vi` 一致、标签可解出纯数字
- 写入后自校验：回读 ints 与标签文本，`verify=True` 才落日志
- 轮询 1 s，心跳每 10 轮写一次（少写 flash）

## 现场证据（本次成功）

```text
20:22:17 hits: [('0x7f7a47e9b0', 1, [19], ['100'])]
20:22:17 APPLIED vi=0x7f7a47e9b0 vs=0x7f7a47ed00 lab=0x7f7a47eab0 verify=True
```

## 仍需闭环

- 完整重启后的"服务自启 + 开页自动补写"链路尚未完成一次端到端取证（最后一次重启后设备 USB 未重新枚举，`adb devices` 空）
- 上一轮结论"8 字节 int 步长"已废弃，**int 必须 4 字节步进**
- 标签编码结论：`WE` 必须 ASCII、数字必须 UTF-16、指针指数字首字节（+4）

## 回滚

```sh
systemctl stop fpsunlock
rm -f /etc/systemd/system/gui.service.d/10-fpsunlock.conf
systemctl daemon-reload
```

内存写入本身不持久，重启即恢复原厂 100。
