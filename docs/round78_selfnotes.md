# round78 自用笔记：撤离记录 + 二进制补丁设计

## 撤离动作

```sh
systemctl stop fpsunlock; systemctl disable fpsunlock
rm -rf /etc/systemd/system/gui.service.d
systemctl daemon-reload
```

保留但不再启用：`/data/opt/fpsunlock/{r632_pairfix.py,watch.sh,ensure_watch.sh,log.txt}`

## 撤离后基线

```text
load 7.32/4.62/1.99  Mem 2613/2521/92 free
qmmf-server 240% RES 702M；dji_camera3 25%；weston 16%
```

## 已知锚点

```text
PostRecordFormat 0xaf54c0 ；getMaxFpsByResolution 0xaf81a0（调用点 0xaf5518）
AddOption 0xaf7e00 ；批量加项 0xaf5670 ；列表挂 +0x468/+0x8bd0
能力表: +0x424 count, +0x28+4i res, +0x42c+4i maxfps
```

## 补丁目标

`res==115 && mode==0x5a` 时追加 `AddOption(20)`，与现有 `AddOption(19)` 共存。

## 待确认

- `AddOption` 真实签名（x0/x1/x2 约定）
- 4K 页走 `PostRecordFormat` 还是 `0xaf5670` 批量路径

## 安全流程

pull 备份+md5 → 副本补丁 + capstone 复核 → rw remount push → reboot → 失败则 push 回备份
