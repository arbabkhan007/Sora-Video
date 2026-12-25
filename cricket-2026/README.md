# Cricket Tournament 2026 — three-team trailer package

**The Educators · Abdali Campus**
**30 December 2026 · Saeed Sports City, Lahore**

Big-Bash / IPL / PSL energy: floodlit stadium, hard cuts on the beat, gold flares,
huge condensed type, three team crests and an announcer.

## Deliverables — `output/`

| File | Length | Format |
|---|---|---|
| `Cricket2026_60s_16x9.mp4` | 60 s | 1920×1080 · 24 fps · H.264 + AAC |
| `Cricket2026_30s_16x9.mp4` | 30 s | 1920×1080 · 24 fps |
| `Cricket2026_15s_teaser_16x9.mp4` | 15 s | 1920×1080 · 24 fps |
| `Cricket2026_reel_9x16.mp4` | 28 s | 1080×1920 · 24 fps (vertical) |

## The three teams

| # | Team | Grade | Captain | Colours | Tagline |
|---|---|---|---|---|---|
| 01 | **FALCON STRIKERS** | Grade 8 | Muhammad Arbab Khan | gold / black | STRIKE FAST. FLY HIGH. WIN BIG! |
| 02 | **LION KINGS** | Grades 9 & 10 | Amir Rasheed | red / black / gold | RULE WITH COURAGE. ROAR FOR VICTORY! |
| 03 | **DOLPHIN WARRIORS** | Grade 7 | Rashid Ashiq | green / gold | RIDE THE WAVE. RULE THE GAME! |

Each team card uses the supplied 4K poster as an official crest (framed in gold, never
recoloured, renamed or redrawn), beside live-action cricket footage in the team's
colour grade. Screen time is identical for all three.

## 60-second beat sheet

| Time | Beat |
|---|---|
| 0:00 | Black, anamorphic streaks, “THE EDUCATORS · ABDALI CAMPUS” |
| 0:01.2 | **THREE TEAMS.** — floodlit stadium slam |
| 0:03.4 | **ONE CUP.** — crowd, gold grade |
| 0:05.6 | **ONE CHAMPION.** — batsman |
| 0:07.8 | Title card: CRICKET TOURNAMENT 2026 · Saeed Sports City, Lahore |
| 0:10.2 | **FALCON STRIKERS** — crest + Grade 8 + captain |
| 0:16.2 | **LION KINGS** — crest + Grades 9 & 10 + captain |
| 0:22.2 | **DOLPHIN WARRIORS** — crest + Grade 7 + captain |
| 0:28.2 | POWER · PACE · SKILL · PASSION — four 3-second action cards |
| 0:40.2 | Trophy — “WHO TAKES IT?” |
| 0:46.2 | **30 DECEMBER 2026** · **SAEED SPORTS CITY · LAHORE** |
| 0:55.2 | Fireworks finale — three crests, “LET THE GAMES BEGIN!” |

Cuts are hard with a 2–3 frame flash and a punch-in on every card; dissolves are only
used inside the title and announcement cards. Fade up 0.5 s, fade out 0.9 s.

## Sound

Original score in E minor at 128 BPM: four-on-the-floor kick, claps and 16th hats,
brass bass ostinato, pad chords (Em–C–G–D), sub impacts on every cut, risers into the
title, trophy, announcement and finale, crowd bed through the stadium sections, four
fireworks in the finale. Announcer VO is generated, sliced on its own pauses and
placed per cut; music ducks 4.2 dB under it. Mastered to −16 LUFS.

> Three teams. One cup. One champion.
> Falcon Strikers — Grade 8 — captain Muhammad Arbab Khan.
> Lion Kings — Grades 9 and 10 — captain Amir Rasheed.
> Dolphin Warriors — Grade 7 — captain Rashid Ashiq.
> Thirtieth December. Saeed Sports City, Lahore. Are you ready? Let the game begin!

## Rebuild

```bash
python3 build/prep.py                     # crest cards from the 4K posters
python3 build/film.py master              # promo30 | teaser15 | reel | stills
python3 build/audio.py                    # score + VO per cut
python3 build/mux.py
```

`build/core.py` is the type/light engine (gradient-filled headlines with outline,
extrusion and glow; panels, bars, streaks, flares, bloom, grain, vignette).
`build/film.py` holds the shots and the four timelines.

## Assets

* `assets/source/` — the three supplied 4K posters (2160×4320), untouched.
* `assets/plates/` — nine generated 16:9 cricket plates (stadium, batsman, bowler,
  catch, celebration, trophy, crowd, pitch, fireworks).
* `assets/fonts/` — Anton, Bebas Neue, Archivo Black, Barlow Condensed (SIL OFL).
* No logos, watermarks or text from third parties appear anywhere in the films.
