#!/usr/bin/env python3
# r601: 列出进程的 dmabuf 区域（尺寸），并可尝试导出
# 注意：/proc/pid/mem 读 dmabuf 会返回 EIO，导出实际不可用，仅作证据采集。
import sys, struct
PID = int(sys.argv[1])
ACT = sys.argv[2] if len(sys.argv) > 2 else "list"
ARG = sys.argv[3] if len(sys.argv) > 3 else None

regs = []
for l in open("/proc/%d/maps" % PID).read().splitlines():
    if "dmabuf" not in l:
        continue
    p = l.split()
    lo, hi = [int(x, 16) for x in p[0].split("-")]
    regs.append((lo, hi, hi - lo))

print("dmabuf regions:", len(regs))
for lo, hi, sz in sorted(regs, key=lambda r: r[2]):
    print("0x%x-0x%x  size=%d  (%.2f MB)" % (lo, hi, sz, sz / 1048576.0))

if ACT == "dump":
    src = 0x7f4b6f8000 if ARG is None else int(ARG, 16)
    mem = open("/proc/%d/mem" % PID, "rb")
    mem.seek(src)
    try:
        buf = mem.read(0x300000)
        open("/data/local/tmp/frame.bin", "wb").write(buf)
        print("dumped", len(buf))
    except OSError as e:
        print("read failed:", e)
