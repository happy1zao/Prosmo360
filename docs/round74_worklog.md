# Round 74 · Worklog (public)

Time: 2026-12-01 ~19:00

## 1. Last round's systemd fix only solved half

The service now really autostarts (`is-enabled=enabled`, `is-active=active`), but the 4K frame-rate page still shows a single `100`. The service was not the blocker — my detection rule was looking at the wrong object.

## 2. The real structure of the FPS option list

Disassembly of `MetaDataCapabilityMeta_PostRecordFormat@0xaf54c0` and its callee `AddOption@0xaf7e00` gives the real layout:

```
List object L:
  L+0x88 -> int vector vi : vi+0x20 = count, vi+0x28.. = enum values (u32)
  L+0x90 -> str vector vs: vs+0x20 = count, vs+0x28.. = char* (UTF-16LE "WE"+digits)
```

Earlier scripts assumed an int/str pair 0x350 apart living inside the page. What they actually hit was a **plain text node** (`count=1` + pointer to "100"), not the list — which is why writing into it changed nothing on screen.

## 3. Scan result with the correct structure

40+ real list objects exist, one per resolution/profile, e.g.
`[30,48,60,100]`, `[30,48,60,100,120,200]`, `[25,30,48,50,60,100,120,200,240,400]`.

The only list containing 100 but not 120 **with a single item** is `L=0x7f983f88f8` (vi=`0x7f983f89b0`, vs=`0x7f983f8d00`) — i.e. the one the 4K page renders.

## 4. Write performed (RAM only, this boot)

```
vi+0x20 = 3   vi+0x28 = [11, 19, 20]        # 60 / 100 / 120
vs+0x20 = 3   vs+0x28 = pointers of "60","100","120"
```

Original 64 bytes backed up to `/data/local/tmp/list4k_vi.bak` and `/data/local/tmp/list4k_vs.bak`.

## 5. Next

Reopen the 4K frame-rate page:
- three items -> this is the list the page reads; fold this structural locator into the watcher so it re-applies after every reboot.
- still one item -> the page rebuilds the list on open; then we must write at build time or change the data source.
