import sys

data = open(sys.argv[1], 'rb').read()
vals = []
starts = []
i = 0
while True:
    j = data.find(b'\x00\x00\x01', i)
    if j < 0:
        break
    starts.append((j + 3, j))
    i = j + 3
for k, (s, j) in enumerate(starts):
    e = starts[k + 1][1] if k + 1 < len(starts) else len(data)
    vals.append(data[s:e])
print("NAL types:", [(hex(v[0] >> 1 & 0x3f), len(v)) for v in vals][:12])

def unescape(b):
    out = bytearray(); z = 0
    for ch in b:
        if z >= 2 and ch == 3:
            z = 0; continue
        out.append(ch)
        z = z + 1 if ch == 0 else 0
    return bytes(out)

class BR:
    def __init__(self, b):
        self.b = b; self.p = 0
    def u(self, n):
        v = 0
        for _ in range(n):
            byte = self.b[self.p >> 3]
            v = (v << 1) | ((byte >> (7 - (self.p & 7))) & 1)
            self.p += 1
        return v
    def ue(self):
        z = 0
        while self.u(1) == 0:
            z += 1
        return (1 << z) - 1 + (self.u(z) if z else 0)

for v in vals:
    if ((v[0] >> 1) & 0x3f) != 33:
        continue
    r = BR(unescape(v[2:]))
    r.u(4); sub = r.u(3); r.u(1)
    r.u(2); r.u(1); r.u(5); r.u(32); r.u(4); r.u(44); r.u(8)
    for _ in range(sub):
        r.u(1); r.u(1)
    r.ue(); chroma = r.ue()
    if chroma == 3:
        r.u(1)
    w = r.ue(); h = r.ue()
    print("SPS: width=%d height=%d chroma=%d" % (w, h, chroma))
    break
