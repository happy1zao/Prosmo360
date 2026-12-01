#!/usr/bin/env python3
# r611_watch.py — Osmo360 4K fps watcher/injector (v2)
# usage: python3 r611_watch.py <pid> apply|dry [--verbose]
import struct, re, sys, os, json
sys.stdout.reconfigure(line_buffering=True)

PID = int(sys.argv[1]); MODE = sys.argv[2] if len(sys.argv) > 2 else "apply"
VERBOSE = "--verbose" in sys.argv
GAP = 0x350
CACHE = "/data/local/tmp/fps_label_cache.json"
BAK = "/data/local/tmp/fps_item_fast.bak"
mem = open("/proc/%d/mem" % PID, "rb+", 0)

def rd(a, n):
    try:
        mem.seek(a); return mem.read(n)
    except OSError:
        return b""

def maps(limit):
    out = []
    for l in open("/proc/%d/maps" % PID).read().splitlines():
        p = l.split()
        if len(p) < 2 or "rw" not in p[1]: continue
        lo, hi = [int(x, 16) for x in p[0].split("-")]
        if hi - lo > limit: continue
        out.append((lo, hi))
    return out

def parse_label(buf, o):
    ln = buf[o-1]
    if not (1 <= ln <= 20): return None
    t = ""
    for i in range(0, ln*2, 2):
        c = struct.unpack("<H", buf[o+3+i:o+5+i])[0]
        if c == 0: break
        if not (48 <= c <= 57): return None
        t += chr(c)
    return t if t in ("60", "100", "120") else None

def scan_labels():
    d = {}
    for lo, hi in maps(0x10000000):
        for base in range(lo, hi, 0x10000):
            buf = rd(base, min(0x10000, hi - base))
            if not buf: continue
            for mm in re.finditer(rb"\x00WE", buf):
                t = parse_label(buf, mm.start())
                if t: d[t] = base + mm.start() + 3
    return d

lab = {}
if os.path.exists(CACHE):
    try:
        c = json.load(open(CACHE))
        ok = True
        for k, v in c.items():
            b = rd(v - 3, 16)
            if not b or not (1 <= b[0] <= 20) or b[1] != 0 or b[2:4] != b"WE":
                ok = False; break
        if ok: lab = dict(c)
    except Exception:
        lab = {}
if len(lab) < 3:
    lab = scan_labels()
    if len(lab) >= 3:
        json.dump({k: v for k, v in lab.items()}, open(CACHE, "w"))

if len(lab) < 3:
    if VERBOSE: print("label pool incomplete")
    sys.exit(2)

q60 = lab["60"]; q100 = lab["100"]; q120 = lab["120"]
C60 = set(q60 - d for d in range(0, 5))

hits = []
for lo, hi in maps(0x40000):
    for base in range(lo, hi, 0x10000):
        buf = rd(base, min(0x10000, hi - base))
        if not buf: continue
        for i in range(0, (len(buf) // 8) * 8, 8):
            q = struct.unpack("<Q", buf[i:i+8])[0]
            if q not in C60: continue
            if buf[i-8:i-4] != b"\x01\x00\x00\x00": continue
            s = base + i - 8
            ic = s - GAP
            if struct.unpack("<I", rd(ic, 4) or b"\0"*4)[0] != 1: continue
            if struct.unpack("<I", rd(ic+8, 4) or b"\0"*4)[0] != 11: continue
            hits.append((ic, s, q))

if VERBOSE:
    print("candidates:", [(hex(a), hex(b)) for a, b, _ in hits])
if not hits:
    sys.exit(1)

ICNT, SCNT, P60 = hits[0]
if MODE == "apply":
    json.dump({"ICNT": ICNT, "SCNT": SCNT, "l60": P60}, open(BAK, "w"))
    mem.seek(ICNT); mem.write(struct.pack("<I", 3))
    mem.seek(ICNT+8)
    for v in (11, 19, 20): mem.write(struct.pack("<I", v))
    mem.seek(SCNT); mem.write(struct.pack("<I", 3))
    mem.seek(SCNT+8)
    for p in (P60, q100, q120): mem.write(struct.pack("<Q", p))
    ic = struct.unpack("<I", rd(ICNT, 4) or b"\0"*4)[0]
    sc = struct.unpack("<I", rd(SCNT, 4) or b"\0"*4)[0]
    print("APPLIED ICNT=0x%x SCNT=0x%x verify icnt=%d scnt=%d" % (ICNT, SCNT, ic, sc))
