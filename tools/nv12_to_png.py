import sys, zlib, struct

raw = open(sys.argv[1], 'rb').read()
W, H = int(sys.argv[2]), int(sys.argv[3])
out = sys.argv[4]
need = W * H * 3 // 2
assert len(raw) >= need, (len(raw), need)
Y = raw[:W * H]
C = raw[W * H: need]

rows = bytearray()
for y in range(H):
    rows.append(0)
    yu = Y[y * W:(y + 1) * W]
    cu = C[(y // 2) * W:(y // 2 + 1) * W]
    r = bytearray()
    for x in range(W):
        yy = yu[x]
        u = cu[(x // 2) * 2]
        v = cu[(x // 2) * 2 + 1]
        c = yy - 16; d = u - 128; e = v - 128
        rr = (298 * c + 409 * e + 128) >> 8
        gg = (298 * c - 100 * d - 208 * e + 128) >> 8
        bb = (298 * c + 516 * d + 128) >> 8
        r.append(0 if rr < 0 else 255 if rr > 255 else rr)
        r.append(0 if gg < 0 else 255 if gg > 255 else gg)
        r.append(0 if bb < 0 else 255 if bb > 255 else bb)
    rows += r

def chunk(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)

png = b'\x89PNG\r\n\x1a\n'
png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
png += chunk(b'IDAT', zlib.compress(bytes(rows), 6))
png += chunk(b'IEND', b'')
open(out, 'wb').write(png)
print('wrote', out, W, H)
