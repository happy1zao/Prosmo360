# Round 74 · Self notes (real list structure, why everything failed before)

## 1. Hard fact

**The FPS option list is a standalone object, not a page node.**

```
L + 0x88 -> vi (int vector)   vi+0x20 count, vi+0x28 ints[]
L + 0x90 -> vs (str vector)   vs+0x20 count, vs+0x28 char*[] ("WE"+UTF16 digits)
L + 0xa0 -> some map used by AddOption for duplicate check
```

`AddOption@0xaf7e00` essentials:
```
ldr x8,[x1,#0xa0]                            ; has-list?
ldr x0,[x19,#0x88] / ldr w8,[x0,#0x20]       ; int vector count
bl  0x98bf90 (w1=idx)                        ; compare item
0x98bec0 / 0x98bfb0 insert int ; 0x98bfe0 / 0x98c0d0 insert str
```

## 2. Failure chain of earlier rounds

| round | method | what it really hit |
|---|---|---|
| r604 | locate by int==19 | another resolution's item |
| r607/r611 | exact label-pointer cache | pointer changes per boot/open |
| r613 | require int 0x350 before str, self-consistent | **text node** `count=1 / ptr->"100"`, not the list |
| r73+ | r613 in watcher | same, watcher log empty |
| r74 manual | set text-node count=3 | renders text only, UI ignores |

Key: list object's vi/vs are two independent heap objects referenced from L+0x88/+0x90; a text node is a flat "count+pointer". Similar looks, different meaning.

## 3. This boot's addresses (valid only now)

```
4K list L = 0x7f983f88f8
  vi = 0x7f983f89b0   (was count=1, int=19)
  vs = 0x7f983f8d00   (was count=1, ptr=0x7f98856590 -> "100")
  label pool: 60=0x7f98856586  100=0x7f98856590  120=0x7f9885659c
backup: /data/local/tmp/list4k_vi.bak / list4k_vs.bak
```

Other lists (samples):
```
0x7f983a4fa8  [5,6,10,11]              -> 30/48/50/60
0x7f983ca980  [6,11]                   -> 48/60
0x7f983a8270  [3,5,6,8,10,11]          -> 25..60
0x7f983ab538  [5,6,10,11,19,20]        -> 30..120
0x7f983ed658  [19,20,24]               -> 120/200/400
```

## 4. Locator algorithm (reusable)

1. iterate rw maps (<=4MB segment, read 64KB chunks);
2. for each 8-byte aligned L: `vi=*(L+0x88)`, `vs=*(L+0x90)` both in heap range;
3. `*(vi+0x20)==*(vs+0x20)` in 1..12;
4. `ints=[*(vi+0x28+4j)]`, `labels=decode(*(vs+0x28+8j))`;
5. for 4K filter `19 in ints and 20 not in ints` (currently unique hit).

## 5. Write recipe

```
*(vi+0x20)=3 ; *(vi+0x28)=11 ; *(vi+0x2c)=19 ; *(vi+0x30)=20
*(vs+0x20)=3 ; *(vs+0x28)=ptr60 ; *(vs+0x30)=ptr100 ; *(vs+0x38)=ptr120
```
Always back up 64 bytes first; heap vectors can be moved by realloc, verify by read-back.

## 6. Still open

- Does the page rebuild the list on open (which would overwrite our write)? Then we need build-time write or data-source change.
- Watcher r613 must be replaced with the algorithm in section 4, otherwise it still idles after reboot.

## 7. Device state

- fpsunlock: `enabled / active` (the `After=` typo was fixed last round)
- GUI pid 1490, started 18:28, no crash
- adb went offline once, recovered with `adb reconnect offline` + 8 s
