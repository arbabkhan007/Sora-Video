# Annual Sports Day 2026 — cinematic campaign package

**The Educators · Abdali Campus** *(A Project of Beaconhouse)*
**5 December 2026 · Beaconhouse Sports Complex**
**“ONE SCHOOL. MANY HOUSES. ONE CHAMPION!”**

A 90-second Hollywood-trailer-style promo for the school's annual sports day, plus
three social cutdowns, generated entirely from code (no stock footage, no slideshow).

---

## Deliverables — `output/`

| File | Length | Format | Notes |
|---|---|---|---|
| `SportsDay2026_90s_16x9.mp4` | 90 s | 1920×1080 · 30 fps · H.264 + AAC | the main trailer, 2.39:1 letterbox inside 16:9 |
| `SportsDay2026_30s_16x9.mp4` | 30 s | 1920×1080 · 30 fps | social promo cut |
| `SportsDay2026_15s_teaser_16x9.mp4` | 15 s | 1920×1080 · 30 fps | teaser / story bumper |
| `SportsDay2026_reel_9x16.mp4` | 28 s | 1080×1920 · 30 fps | vertical reel (Instagram / TikTok / WhatsApp status) |

Picture is rendered frame-by-frame in Python (NumPy + Pillow) and piped straight into
ffmpeg; the score and the announcer voice-over are synthesised and mixed in
`build/audio.py`. Nothing is watermarked.

---

## The 90-second beat sheet

| Time | Beat | On screen |
|---|---|---|
| 0:00–0:08 | **The wait is over** | black + gold flare bursts → stadium lights slam on → aerial of the arena. “THE WAIT IS OVER…” / “THE COUNTDOWN TO GREATNESS BEGINS!” |
| 0:08–0:16 | **School reveal** | official logo in a light burst, “PROUDLY PRESENTS”, silhouetted students in the tunnel, title card |
| 0:16–0:40 | **Meet the houses** | equal 6.667 s each — **FALCONS 01** (gold/black, FLY · FIGHT · WIN), **LIONS 02** (crimson/gold, ROAR · RISE · REIGN), **DOLPHINS 03** (emerald/gold, SWIM · STRIKE · SHINE) |
| 0:40–0:58 | **Battle of the sports** | six 3-second action cards — COURAGE, STRENGTH, TEAMWORK, DETERMINATION, SPORTSMANSHIP, VICTORY |
| 0:58–1:10 | **The championship** | golden trophy, “WHO WILL CLAIM THE GLORY?” → “WHO WILL RISE AS CHAMPIONS?” |
| 1:10–1:22 | **The announcement** | the date and venue, held long and large: **5 DECEMBER 2026** · **BEACONHOUSE SPORTS COMPLEX** |
| 1:22–1:30 | **Finale** | fireworks, confetti, all three house crests — “ONE SCHOOL.” “MANY HOUSES.” “ONE CHAMPION!” → “LET THE GAMES BEGIN!” → “SEE YOU ON 5 DECEMBER 2026” over the logo |

Narration (English, deep sports-announcer read):

> Every champion has a story. Every victory begins with a dream.
> The Educators, Abdali Campus, proudly presents… Annual Sports Day, twenty twenty-six!
> A day when courage meets determination.
> Falcons House — fly, fight, win. Lions House — roar, rise, reign. Dolphins House — swim, strike, shine.
> Where every race brings a new challenge — courage, strength, teamwork, determination, sportsmanship, victory — and every moment creates a memory.
> Who will claim the glory? Who will rise as champions?
> Five December. Beaconhouse Sports Complex.
> One school. Many houses. One champion. Are you ready? **Let the games begin!**

---

## House treatment (official artwork, unchanged)

Each house keeps the colours, mascot, name and slogan of the supplied banner. The
banner itself is not stretched across the screen as a slide — it is inset as a
gold-framed crest card that slides up beside live-action arena footage, while the
house name, numeral and slogan are set in type over the action.

| # | House | Palette | Slogan | Ribbon |
|---|---|---|---|---|
| 01 | FALCONS | gold / black | FLY • FIGHT • WIN | SPEED \| FOCUS \| VICTORY |
| 02 | LIONS | red / gold | ROAR • RISE • REIGN | POWER \| COURAGE \| GLORY |
| 03 | DOLPHINS | green / gold | SWIM • STRIKE • SHINE | SPEED \| SPIRIT \| VICTORY |

Screen time is identical for all three (6.667 s in the master, 2.4–2.8 s in the cuts).

---

## Rebuilding

```bash
# dependencies: python3, numpy, pillow, ffmpeg
python3 build/prep.py          # cache: logo alpha, dolphin emblem, graded plates, crest cards
python3 build/film.py master   # then: promo30 | teaser15 | reel
python3 build/audio.py         # score + narration -> output/audio_*.wav
python3 build/mux.py           # attach audio, faststart, AAC 192k
```

`build/stills.py` renders a QC contact sheet from the master timeline without encoding.

```
assets/source/   the four supplied PNGs (logo + three house banners) — untouched
assets/plates/   16:9 background plates (AI-generated, see PROMPTS.md)
assets/audio/    narration takes
assets/fonts/    Anton, Bebas Neue, Archivo Black, Barlow Condensed (SIL OFL)
build/           core.py (engine) · film.py (shots) · audio.py · prep.py · mux.py
output/          final MP4s
```

---

## Credits & licensing

* Typefaces: **Anton**, **Bebas Neue**, **Archivo Black**, **Barlow Condensed** — SIL Open Font License.
* Background plates: generated for this project (prompts in `PROMPTS.md`).
* Logo and house crests: supplied by The Educators, Abdali Campus — reproduced without
  recolouring, renaming or redesign, as official brand assets.
* Music and sound design: procedurally synthesised for this project; free to use.
* Narration: synthetic voice-over.
