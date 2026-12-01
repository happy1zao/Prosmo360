# round77 自用笔记：为什么 unit 开机不跑 + 最终文件清单

## 关键坑：ConditionResult=no

排查信号：

```text
systemctl is-enabled fpsunlock → enabled
systemctl is-active fpsunlock   → inactive
systemctl show -p ExecMainStartTimestamp → 空
systemctl show -p Result → success
systemctl show -p ConditionResult → no
```

- `enabled` + 符号链接正常 + `boot_svg.service` 同目录能跑，说明不是"wants 链接没生效"
- `ExecMainStartTimestamp` 空 = 进程从未被创建
- `ConditionResult=no` = 有隐含条件不满足 → job 静默跳过
- 隐含条件来自 `RequiresMountsFor=/data`（`/data`、`/etc` 是 overlay + `x-systemd.automount`，这套 systemd 处理不了）
- `fpsunlock.timer` 也带同样条件 → 一起被跳过，所以"加 timer"完全无效
- `Nice=-5` 在这套 systemd 上也不可靠，一并去掉

## 最终 unit（可用版）

```ini
[Unit]
Description=Osmo360 4K frame-rate item unlock watcher
After=data.mount
StartLimitIntervalSec=0

[Service]
Type=simple
ExecStart=/bin/sh /data/opt/fpsunlock/watch.sh
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
```

## 兜底 drop-in

```ini
# /etc/systemd/system/gui.service.d/10-fpsunlock.conf
[Service]
ExecStartPost=/bin/sh /data/opt/fpsunlock/ensure_watch.sh
```

`ensure_watch.sh`：只 `systemctl start fpsunlock.service`，并把 `date / rc / is-active` 写进 `/data/opt/fpsunlock/ensure.log`。

> 注意：早期版本用 `nohup watch.sh &` 直接拉进程，会被 GUI 服务重启时的 cgroup 一起带走，已废弃。

## 写标签的最终配方（血泪版）

```python
lab = struct.pack("<H", 2 + len(s) + 1) + b"WE" + s.encode("utf-16-le") + b"\x00\x00\x00\x00"
# 指针 = 块起始 + 4
```

历史错误顺序（别再犯）：
1. int 用 8 字节步长 → 写出 `[11,0,19]` → 整行空白
2. 标签全 ASCII → 显示 "0"
3. 有长度前缀但数字仍 ASCII → 整行空白
4. 正确：`WE` ASCII + 数字 UTF-16 + len 前缀 + 指针 +4

## 设备诊断命令（快速）

```sh
systemctl is-active fpsunlock
systemctl show fpsunlock -p Result,ExecMainStatus,ExecMainStartTimestamp,ConditionResult
cat /data/opt/fpsunlock/heartbeat.txt      # 每 10 轮更新
cat /data/opt/fpsunlock/ensure.log         # 只在 GUI 启动时写
tail -5 /data/opt/fpsunlock/log.txt        # APPLIED 记录
pgrep -f "/data/opt/fpsunlock/watch.sh"
```

## 未完成

- 一次完整重启的端到端取证（服务自启 → 开页 → 自动 APPLIED）未跑通，最后一次重启后 adb 未枚举，待设备恢复
- 若 `ensure.log` 在开机后有记录但 `is-active=inactive`，说明 systemctl start 被条件拦，回到 ConditionResult 排查
