#!/usr/bin/env python3
# r604 v2: locate & inject 4K fps options (60/100/120)
# geometry: ICNT and SCNT are 0x350 apart; vector = [count(4)][pad(4)][ptr(8)]
import struct, sys, re, json, os
sys.stdout.reconfigure(line_buffering=True)

PID = int(sys.argv[1])
MODE = sys.argv[2] if len(sys.argv) > 2 else "dry"
BAK = "/data/local/tmp/fps_item.bak"
GAP = 0x350

mem = open("/proc/%d/mem" % PID, "rb+", 0)

def rd(a, n):
    for _ in range(3):
        try:
            mem.seek(a); return mem.read(n)
        except InterruptedError: continue
        except OSError: return b""
    return b""

if MODE == "apply" and os.path.exists(BAK):
    try:
        b = json.load(open(BAK))
        if struct.unpack("<I", rd(b["ICNT"], 4) or b"\0"*4)[0] == 3 and \
           struct.unpack("<I", rd(b["ICNT"] + 8, 4) or b"\0"*4)[0] == 11:
            print("already patched"); sys.exit(0)
    except Exception:
        pass

def build_maps(max_size):
    m = []
    for l in open("/proc/%d/maps" % PID).read().splitlines():
        p = l.split()
        if len(p) < 2 or "r" not in p[1]:
            continue
        lo, hi = [int(x, 16) for x in p[0].split("-")]
        if hi - lo < 0x1000 or hi - lo > max_size:
            continue
        if len(p) > 5 and p[5].startswith("/dmabuf"):
            continue
        m.append((lo, hi))
    return m

def find_labels(maps):
    labels = {}
    for lo, hi in maps:
        for base in range(lo, hi, 0x100000):
            buf = rd(base, min(0x100000, hi - base))
            if not buf: continue
            for mm in re.finditer(rb"\x00\x57\x45", buf):
                o = mm.start()
                if o < 1: continue
                ln = buf[o-1]
                if not (1 <= ln <= 20): continue
                txt = ""
                ok = True
                for i in range(0, ln*2, 2):
                    c = struct.unpack("<H", buf[o+3+i:o+5+i])[0]
                    if c == 0: break
                    if not (48 <= c <= 57): ok = False; break
                    txt += chr(c)
                if ok and txt:
                    labels[base+o+3] = txt
    return labels

def find_pairs(maps, a100):
    out = []
    for lo, hi in maps:
        for base in range(lo, hi, 0x100000):
            buf = rd(base, min(0x100000, hi - base))
            if not buf: continue
            for i in range(len(buf)//8):
                q = struct.unpack("<Q", buf[i*8:i*8+8])[0]
                if q not in a100: continue
                d = base + i*8; s = d-8; icnt = s-GAP
                if struct.unpack("<I", rd(s,4) or b"\0"*4)[0] != 1: continue
                if struct.unpack("<I", rd(icnt,4) or b"\0"*4)[0] != 1: continue
                if struct.unpack("<I", rd(icnt+8,4) or b"\0"*4)[0] != 19: continue
                out.append((icnt, s))
    return out

pairs = []
a60 = a100 = a120 = []
for cap in (0x4000000, 0x10000000):
    maps = build_maps(cap)
    labels = find_labels(maps)
    a100 = [k for k, v in labels.items() if v == "100"]
    a60 = [k for k, v in labels.items() if v == "60"]
    a120 = [k for k, v in labels.items() if v == "120"]
    pairs = find_pairs(maps, a100)
    if pairs:
        print("labels ok: 60=%d 100=%d 120=%d" % (len(a60), len(a100), len(a120)))
        break

print("pairs:", [(hex(a), hex(b)) for a, b in pairs])
if not pairs:
    sys.exit(1)
if not (a60 and a100 and a120):
    print("label pool incomplete, skip"); sys.exit(2)

ICNT, SCNT = pairs[0]
print("pick ICNT=0x%x SCNT=0x%x" % (ICNT, SCNT))

if MODE == "apply":
    json.dump({"ICNT": ICNT, "SCNT": SCNT}, open(BAK, "w"))
    mem.seek(ICNT); mem.write(struct.pack("<I", 3))
    mem.seek(ICNT + 8)
    for v in (11, 19, 20):
        mem.write(struct.pack("<I", v))
    mem.seek(SCNT); mem.write(struct.pack("<I", 3))
    mem.seek(SCNT + 8)
    for p in (a60[0], a100[0], a120[0]):
        mem.write(struct.pack("<Q", p))
    print("APPLIED 60/100/120")
