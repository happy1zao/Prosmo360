#!/usr/bin/env python3
# r606b: grab native dmabuf frames from dji_camera3 via pidfd_getfd + libc.mmap
# device python3 has no mmap module -> use ctypes
import os, sys, ctypes

pid = int(sys.argv[1])
libc = ctypes.CDLL("libc.so.6", use_errno=True)
libc.syscall.restype = ctypes.c_long
pidfd = libc.syscall(434, pid, 0)
if pidfd < 0:
    sys.exit("pidfd_open errno=%d" % ctypes.get_errno())

PROT_READ, MAP_SHARED = 1, 1
libc.mmap.restype = ctypes.c_void_p
libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]

out = []
dumped = 0
for fdname in sorted(os.listdir("/proc/%d/fd" % pid), key=int):
    try:
        tgt = os.readlink("/proc/%d/fd/%s" % (pid, fdname))
    except OSError:
        continue
    if "/dmabuf" not in tgt:
        continue
    tfd = int(fdname)
    nfd = libc.syscall(438, pidfd, tfd, 0)
    if nfd < 0:
        out.append("fd %d dup errno=%d" % (tfd, ctypes.get_errno()))
        continue
    size = os.fstat(nfd).st_size
    if size < 1024:
        os.close(nfd); continue
    p = libc.mmap(None, size, PROT_READ, MAP_SHARED, nfd, 0)
    if p in (None, 0) or p == -1:
        out.append("fd %d mmap errno=%d size=%d" % (tfd, ctypes.get_errno(), size))
        os.close(nfd); continue
    head = ctypes.string_at(p, 64)
    nz = sum(1 for b in head if b)
    out.append("fd %d size=%d headnz=%d head=%s" % (tfd, size, nz, head[:12].hex()))
    if size == 3145728 and dumped < 2:
        data = ctypes.string_at(p, size)
        fn = "/data/local/tmp/dmabuf_%d.raw" % tfd
        open(fn, "wb").write(data)
        out.append("  -> %s (%d B)" % (fn, len(data)))
        dumped += 1
    libc.munmap(ctypes.c_void_p(p), size)
    os.close(nfd)

print("\n".join(out))
