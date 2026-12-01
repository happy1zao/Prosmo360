# Round 75 · Worklog (public)

Time: 2026-12-01 ~19:20

## 1. One key fact first: last round's write did work

You reported that before the reboot the page showed 60/100/120. So writing into the option-list vectors was correct, and the UI really reads them. The only remaining problem is that it disappears after reboot.

## 2. Why a reboot always loses it

Two reasons stacked:

1. The write went into the GUI process RAM, which is wiped when the process restarts;
2. Worse: **the list object only exists while the page exists**. After boot a full-memory scan returns `hit=[]`; the list is created when the 4K page is opened, and it is built from the stored current value (100), i.e. a single item.

So an autostart daemon idles right after boot and must write in the sub-second window after the page is opened.

## 3. Locator tightened to its final form this round

Re-checking the addresses from the accepted run: `ICNT=0x7fa18a29d0`, `SCNT=0x7fa18a2d20` — exactly **0x350** apart. The real list found this round is `vi=0x7f983f89b0 / vs=0x7f983f8d00` — same 0x350 gap.

So the final rule needs only three checks, with no cached addresses:

```
vi: count@+0x20 in {1,2}, ints contain 19(100) and not 20(120)
vs = vi + 0x350: same count, pointers decode to "60"/"100"/"120"
```

On hit: `vi.count=3, ints=[11,19,20]`; `vs.count=3, ptrs=[60,100,120]`.

## 4. Daemon v6 deployed

- `/data/opt/fpsunlock/r629_pairfix.py` — 0.44 s per run
- `/data/opt/fpsunlock/watch.sh` — 0.5 s loop, logs only on `APPLIED`
- `fpsunlock.service` — `enabled / active`, restarted this round

## 5. How to use after a reboot

1. Open the 4K frame-rate page once;
2. Stay 1–2 s (the daemon writes in this window, `APPLIED` appears in the log);
3. Leave the page and re-enter — it should read 60/100/120.

This is the ceiling of the RAM-injection route without a compiler: any rebuild inside the process must be re-patched by the daemon. True persistence needs either changing the capability data source or a binary patch of the GUI.

## 6. Conclusion

- Write target fully confirmed (accepted last round + cross-checked addresses this round);
- Failure cause narrowed from "service not started" to "list exists only while the page is open + RAM is not persistent";
- Daemon now uses a 0.5 s structural check with essentially no false-positive room.
