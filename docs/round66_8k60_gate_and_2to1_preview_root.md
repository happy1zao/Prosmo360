# round66 — 8K60 真实卡点 + 2:1 预览流的根

## 一、8K60：卡在"用户参数树"的 v_format 白名单，不是编码器
正确配方下（SetPanoModeType → SetModeProfile → SetVideoFmt）实测：

```
run test item: SetVideoFmt:{"frame_rate":"FRAMERATE_P60","resolution":"RESOLUTION_1X1_4K"}
usm: _usm_apply_and_save_full_node (1520), us param v_format set value does not support
test case:t_8k60b, item:SetVideoFmt failed(-1001)
```

证据：`/system/etc/dji_default_camera_ov68a40_us.json`（630 KB）里所有 `name=WxH_P...` 组合：

| 分辨率 | 允许的帧率组 | 说明 |
|---|---|---|
| 3840x3840（8K 全景） | P24_2, P30, P48_2_50 | **没有 P60** |
| 3000x3000（6K 全景） | P24_2, P30, P48_2_P60 | 6K 有 60 |
| 3840x2160 / 3840x2880 | P25,30,50,60 | 单镜 4K 有 60 |
| 1920x1920 | P100_P120 | 4K120 |
| 3840x1920（2:1） | P25,30,50,60 | 2:1 有 60 |

两条路：① 在 us json 里补 8K 的 P60 组合节点（node_key 是十六进制打包码，需先解编码）；② 改 `_usm_apply_and_save_full_node` 校验分支放行。

过了这关还有两道：`gst_frwk_sp.json` 没 `video_3840x3840_5994_video_pano` 组（需克隆）；sensor 是否真有 3840x3840@60 模式（`sensormodule.ofilm_ov68a40_*.bin` 的 mode 表未解）。

## 二、2:1 预览流的根
1. `gstd -a 0.0.0.0` 存在，但 `gst-client list_pipelines` 返回 count 0 —— gstd 是空的，不是预览的根。
2. GUI 进程里 gst 库计数 0。
3. `dji_camera3`(4941) 有 16 处 gst 库映射 —— 预览管线在相机进程里。
4. `dji_camera3` 有 18 块 dmabuf，均为 3,145,728 B = 2048×1024×1.5 = **2048×1024 NV12**，即 2:1 代理预览帧。
5. GUI 侧只有 6 块 1,327,104 B 小缓冲（显示纹理）。
6. `/proc/4941/mem` 读 dmabuf 返回 `EIO`，内核不允许通过 proc mem 读 dma-buf。

链条：`sensor → qmmf-server → dji_camera3 gst 管线 → 2048×1024 NV12 dmabuf 池 → fd 传递 → GUI 小纹理 → weston → 屏幕`

拿原生帧三条路：
- P1 hook（推荐）：给 dji_camera3 挂 LD_PRELOAD，hook `gst_app_sink_pull_sample`，NV12 拷到 `/dev/shm` 环形缓冲 + TCP 拉流；需 aarch64 交叉编译，且要重启相机进程。
- P2 ptrace 注入：不重启进程，attach 后 mmap + dlopen 同一套 hook。
- P3 dup dma-buf fd：从 fd 表 dup 出 dma-buf，自己进程 mmap；root 可用 pidfd_getfd，完全无侵入。

本机无 clang / NDK，需先在 VM 或另一台机器补 aarch64 工具链。

## 三、A/B/C（4K120 持久化）
- 反汇编 `ArchwayCamera_loadFpsValueArray@0x67f210`：用 helper `0x99f550`（内部 enum + 十进制值）生成 12 个标签串，存到对象 +0x70/+0x78/…，**只造标签表，不造选项列表**。A 路目标改为选项列表构造处。
- 12 项标签表静态在 `0x7fa1846470`（count=12），标签池 `0x7f9f356554` 起全 12 个都在。
- 重启后堆重建，`0x7f8d79b4e0` 指针失效 → 只能每次启动自动重扫（B）或改代码（A）。

## 四、下一步
1. 用户确认 4K 帧率页现状。
2. 解 node_key 编码，补 8K P60 组合。
3. 克隆 8K60 流组。
4. 补工具链做 P1 hook 拿原生 2:1 帧流。
5. 8K50 dual_ltm A/B、HLG、RAW。
