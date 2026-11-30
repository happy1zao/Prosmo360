#!/usr/bin/env python3
# r585: 重启后重新定位 GUI 选项数组（ASLR 无关）：先找标签串，再找指针数组
# 用法: python3 r585_find.py <gui_pid> scan
import struct, sys, re

PID = int(sys.argv[1])
mem = open("/proc/%d/mem" % PID, "rb+", 0)
maps = []
for l in open("/proc/%d/maps" % PID).read().splitlines():
    p = l.split()
    if len(p) < 2 or "r" not in p[1]:
        continue
    lo, hi = [int(x, 16) for x in p[0].split("-")]
    if hi - lo > 0x20000000 or hi - lo < 0x1000:
        continue
    maps.append((lo, hi))

def rd(a, n):
    try:
        mem.seek(a); return mem.read(n)
    except Exception:
        return b""

# 标签串头: [len][00][57][45] + UTF-16LE
labels = {}
for lo, hi in maps:
    for base in range(lo, hi, 0x100000):
        buf = rd(base, min(0x100000, hi - base))
        if not buf: continue
        for m in re.finditer(rb"\x00\x57\x45", buf):
            o = m.start()
            if o < 1: continue
            ln = buf[o-1]
            if not (1 <= ln <= 20): continue
            s = base + o + 3
            raw = buf[o+3:o+3+ln*2]
            txt = ""; ok = True
            for i in range(0, len(raw), 2):
                c = struct.unpack("<H", raw[i:i+2])[0]
                if c == 0: break
                if not (48 <= c <= 57): ok = False; break
                txt += chr(c)
            if ok and txt: labels[s] = txt
print("labels found:", len(labels))
for t in ("60", "100", "120"):
    print("  %-4s -> %s" % (t, [hex(k) for k, v in labels.items() if v == t]))

# 连续指针数组（data 区），count 在 data-8
print("pointer runs:")
for lo, hi in maps:
    for base in range(lo, hi, 0x100000):
        buf = rd(base, min(0x100000, hi - base))
        if not buf: continue
        n = len(buf) // 8
        i = 0
        while i < n:
            q = struct.unpack("<Q", buf[i*8:i*8+8])[0]
            if q in labels:
                j = i
                while j < n and struct.unpack("<Q", buf[j*8:j*8+8])[0] in labels:
                    j += 1
                if j - i >= 2:
                    d = base + i*8
                    cnt = struct.unpack("<I", rd(d-8, 4))[0] if d >= 8 else 0
                    labs = [labels[struct.unpack("<Q", buf[k*8:k*8+8])[0]] for k in range(i, min(j, i+14))]
                    print("  data=0x%x runlen=%d count@-8=%d labels=%s" % (d, j-i, cnt, ",".join(labs)))
                    i = j; continue
            i += 1
