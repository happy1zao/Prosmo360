# Round 75 · Self notes (0x350 pairing is the only correct discriminator; timing truth)

## 1. Conclusion: vi / vs are always 0x350 apart

Two independent pieces of evidence:

```
accepted run:  ICNT=0x7fa18a29d0  SCNT=0x7fa18a2d20  diff=0x350
this round:    vi  =0x7f983f89b0  vs  =0x7f983f8d00  diff=0x350
```

So r613's "int sits 0x350 before str" was actually right — it failed because its extra conditions also matched structurally similar but semantically different objects (plain text nodes). Tightening to "must be 100, must not contain 120, count<=2, labels decodable" makes the hit set unique.

## 2. Timing truth (most important)

```
boot -> list does not exist (r629 hit=[], 0.44 s full scan)
open page -> list created from stored current value 100 -> count=1, ints=[19]
          -> within 0.5 s daemon writes count=3 ints=[11,19,20], labels 60/100/120
close/reopen -> if GUI reuses the object: three items; if rebuilt: single again (daemon re-patches)
```

That is the whole "lost after reboot" mechanism: not the service, but the object is gone + RAM is volatile + the object only exists after opening the page.

## 3. Deployment

```
/data/opt/fpsunlock/r629_pairfix.py    # locate+write, 0.44 s per run
/data/opt/fpsunlock/watch.sh           # 0.5 s loop, logs only APPLIED
/etc/systemd/system/fpsunlock.service  # enabled+active
/data/opt/fpsunlock/log.txt            # e.g. "19:21:03 APPLIED vi=.. vs=.."
backups: /data/local/tmp/list4k_vi.bak, list4k_vs.bak (r74 target)
```

Usage: `r629_pairfix.py <pid> [--apply]`; without `--apply` it only prints hits.

## 4. r629 discriminator (copy verbatim)

```python
vi: w(vi+0x20) in (1,2) and 19 in ints and 20 not in ints
vs = vi + 0x350 ; w(vs+0x20) == count
labels = text_at(q(vs+0x28+8*j))  # "WE"+UTF16, must decode
write: vi.count=3 ints=[11,19,20] ; vs.count=3 ptrs=[60,100,120]
label pool: scan for b"WE"+digits within +/-0x600 of vi
```

## 5. Pitfalls

- Never do a syscall per 8-byte position (that made one scan take 3 minutes); read 64 KB chunks, use `bytes.find` inside them, then read only the headers. r629 is 0.44 s.
- `text_at` must tolerate pointers sitting 0–8 bytes before the "WE" prefix.
- Always read back count/ints/ptrs after writing; heap vectors can move.
- adb sometimes goes offline: `adb reconnect offline`, wait 8 s.

## 6. Next steps for real persistence (pick one)

- A: find what data source the list is built from (runtime capability table / us node) and modify it so three items exist at boot;
- B: byte-patch the GUI binary (needs a way around the missing compiler, or pure byte rewrite + checksum handling).
