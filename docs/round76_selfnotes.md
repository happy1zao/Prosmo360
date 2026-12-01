# round76 自用笔记（地址/配方/坑）

## 标签块格式（定论，实测）

```text
[u16 len][ASCII "WE"][UTF-16LE 数字][00 00][pad]
len = 2 + 位数 + 1        # WE24=5, WE100=6
指针 = 块起始 + 4         # 指向第一个数字字节
块长 = 2 + 2 + 2*位数 + 2
```

健康样例：`0x7f93556550` = `05 00 | 57 45 | 32 00 34 00 | 00 00` → `WE24`，指针 `0x7f93556554`。

**别再犯**：
- 数字不能写 ASCII（`31 30 30`），必须 `31 00 30 00 30 00`
- `"WE"` 必须 ASCII（`57 45`），不是 UTF-16
- 别漏 2 字节长度前缀

## 列表结构（沿用 r75）

```text
vi+0x20 = count      ints 从 +0x28 起，4 字节步进
vs = vi + 0x350      count@+0x20, 指针 8 字节步进
```

## r632 判别 + 写入

- 候选：`int==19` 且 `count in (1,2)`，`19 in ints`、`20 not in ints`，`vs` 项数==`vi` 项数，标签能解纯数字
- 干跑（pid 1400，本 boot）：`hits: [('0x7f7ee989b0', 1, [19], ['100'])]` —— **唯一候选**
- 写入：`count=2 / ints=[19,20] / ptrs=[a+4, a+16]`，`a` 由 `free_scratch()` 在 vi 附近找 32B 全 0 区（优先 `vi+0x100`）
- 自校验：读回 ints 与标签文本，`verify=True`

## 服务

```text
/etc/systemd/system/fpsunlock.service
  DefaultDependencies=no / StartLimitIntervalSec=0
  ExecStart=/bin/sh /data/opt/fpsunlock/watch.sh
  Restart=always / Nice=-5 / WantedBy=multi-user.target
watch.sh: 0.5s 轮询 pidof dji_gui_on_disp0，命中 APPLIED 才写 log
```

## 本轮踩坑顺序（很值钱）

1. 先按 8 字节步长写 → 行空白（元素非法 0）
2. 改成 2 项 + 无前缀 ASCII 标签 → 显示两项都 "0"
3. 加长度前缀但仍 ASCII 数字 → 行又空白
4. 换真实干净串对照（`WE24`/`WE25` 的原始字节）→ 发现 ASCII-WE + UTF-16 数字 → 成功

## 下一步（若重启仍失效）

- A：从 `obj+0x70+8*i`（loadFpsValueArray 建的 12 项标签表，enum 0x13=100 / 0x14=120）直接取真串指针
- B：把列表判据收紧到"该列表属于 video_pano 的能力对象"（`capObj+0x468`），避免误伤其他分辨率页
- C：守护改成"页面出现后 1s 内连写 3 次"，防止 GUI 建项后立刻覆盖

## 相关文件

- `tools/dev/r632_pairfix.py`（守护主体）
- `tools/dev/watch.sh`（v7）
- 设备 `/data/opt/fpsunlock/{r632_pairfix.py,watch.sh,log.txt}`
