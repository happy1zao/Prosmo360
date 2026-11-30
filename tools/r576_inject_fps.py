#!/usr/bin/env python3
# r576: make the 4K fps item hold exactly [60,100,120]
# 用法: python3 r576.py <gui_pid> dry|apply
# 注意：地址为某次运行时的实测值，重启后失效，需用 r585 重新扫描。
import struct, sys
PID = int(sys.argv[1]) if len(sys.argv) > 1 else 1407
MODE = sys.argv[2] if len(sys.argv) > 2 else "dry"

ICNT, IDATA = 0x7f7d7889d0, 0x7f7d7889d8     # int 列表 count / data
SCNT, SDATA = 0x7f7d788d20, 0x7f7d788d28     # str 列表 count / data
VALS = [11, 19, 20]                            # 60 / 100 / 120（内部 enum）
LBL = [0x7f7cc56586, 0x7f7cc56590, 0x7f7cc5659c]  # "60" "100" "120"

mem = open("/proc/%d/mem" % PID, "rb+", 0)
def rd(a, n):
    mem.seek(a); return mem.read(n)

def lab(p):
    n = rd(p - 4, 1)[0]
    raw = rd(p, n * 2)
    s = []
    for i in range(0, n * 2, 2):
        c = struct.unpack("<H", raw[i:i+2])[0]
        if c == 0: break
        s.append(chr(c))
    return "".join(s)

print("BEFORE int:", [struct.unpack("<I", rd(IDATA + 4*i, 4))[0] for i in range(struct.unpack("<I", rd(ICNT,4))[0])])
print("BEFORE str:", [lab(p) for p in [struct.unpack("<Q", rd(SDATA + 8*i, 8))[0] for i in range(struct.unpack("<I", rd(SCNT,4))[0])]])
print("target labels:", [lab(p) for p in LBL])
if MODE != "apply":
    sys.exit(0)

mem.seek(ICNT); mem.write(struct.pack("<I", len(VALS)))
mem.seek(IDATA)
for v in VALS:
    mem.write(struct.pack("<I", v))
mem.seek(SCNT); mem.write(struct.pack("<I", len(LBL)))
mem.seek(SDATA)
for p in LBL:
    mem.write(struct.pack("<Q", p))
print("APPLIED -> 60/100/120")
