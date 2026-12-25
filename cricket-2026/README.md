# Cricket Tournament 2026 — one 60-second film

**The Educators · Abdali Campus**
**30 December 2026 · Saeed Sports City, Lahore**

Big-Bash / IPL / PSL broadcast-trailer energy: floodlit stadium, hard cuts, gold
flares, huge condensed type, three team crests and an announcer that sits on top
of the music.

## Deliverable — `output/`

| File | Length | Format |
|---|---|---|
| `Cricket2026_FINAL_60s_16x9.mp4` | 60.00 s | 1920×1080 · 24 fps · H.264 High + AAC 192k · −14.3 LUFS / −0.4 dBTP |

This is the **current** film (v2 build: `build/film2.py` + `build/audio2.py`).
The four v1 cuts still in `output/` (`Cricket2026_60s_16x9.mp4`, `_30s_`,
`_15s_teaser_`, `_reel_9x16`) are the earlier package and are superseded — their
mix put the music too high under the announcer.

## The three teams

| # | Team | Grade | Captain | Colours | Tagline |
|---|---|---|---|---|---|
| 01 | **FALCON STRIKERS** | Grade 8 | Muhammad Arbab Khan | gold / black | STRIKE FAST. FLY HIGH. WIN BIG! |
| 02 | **LION KINGS** | Grades 9 & 10 | Amir Rasheed | red / black / gold | RULE WITH COURAGE. ROAR FOR VICTORY! |
| 03 | **DOLPHIN WARRIORS** | Grade 7 | Rashid Ashiq | green / gold | RIDE THE WAVE. RULE THE GAME! |

Each team card uses the supplied 4K poster as an official crest (framed in gold,
never recoloured, renamed or redrawn) beside live-action cricket footage graded
into the team's colour. Screen time is identical for all three.

## 60-second beat sheet

| Time | Beat |
|---|---|
| 0:00.0 | Black, anamorphic streaks, “THE EDUCATORS · ABDALI CAMPUS” |
| 0:02.2 | **THREE TEAMS.** — floodlit stadium slam · “ONE TROPHY · ONE DAY” |
| 0:06.4 | Trophy — **“WHO TAKES IT?”** |
| 0:10.4 | **FALCON STRIKERS** — crest, Grade 8, captain |
| 0:17.4 | **LION KINGS** — crest, Grades 9 & 10, captain |
| 0:24.4 | **DOLPHIN WARRIORS** — crest, Grade 7, captain |
| 0:31.4 | POWER · PACE · SKILL · PASSION — four 2.5 s action cards |
| 0:41.4 | **ONE CHAMPION.** |
| 0:45.4 | **30 DECEMBER 2026** · **SAEED SPORTS CITY · LAHORE** |
| 0:54.4 | Fireworks — three crests, **“LET THE GAME BEGIN!”** |

Hard cuts with a short flash on every card, punch-ins on the type, fade up 0.6 s,
fade out the last second.

## Sound — voice first

* Announcer is a single natural-sounding voice, one file per line (TTS merges
  sentences inside a take, so every beat is its own clip and the timeline places it).
* Voice chain: 85 Hz high-pass, +2 @160 Hz, +0.9 @1.2 kHz, +1.7 @3.1 kHz,
  −2.4 @7.2 kHz, 2.4:1 compression, 13/23 ms room, then every line levelled to the
  same speech RMS so short lines read as loud as long ones.
* Music bed sits at −28 LUFS and ducks a further 7 dB under the words; it comes
  back up in the gaps so the montage keeps its energy. Measured balance:
  **voice ≈ 18 dB above the music in every speech window.**
* Master: −14 LUFS integrated, −0.4 dBTP (true-peak limited before AAC).
* Score: E minor, 128 BPM — kick, claps, 16th hats, brass ostinato, pad chords
  (Em–C–G–D), sub impacts on the cuts, risers, crowd bed, four fireworks.

> Three teams. One trophy. And one day that decides everything.
> Falcon Strikers — Grade 8 — captain Muhammad Arbab Khan.
> Lion Kings — Grades 9 and 10 — captain Amir Rasheed.
> Dolphin Warriors — Grade 7 — captain Rashid Ashiq.
> One champion. Thirtieth December 2026. Saeed Sports City, Lahore. Let the game begin!

## Rebuild

```bash
python3 build/prep.py                    # crest cards from the 4K posters (cached)
python3 build/audio2.py                  # voice chain + score + mix -> output/audio_final.wav
python3 build/film2.py stills            # 12-frame QC sheet -> build/qc_final.png
python3 build/film2.py                   # render -> output/Cricket2026_FINAL_60s_16x9.mp4
```

Mux (video copy + the finished mix, true-peak limited inside AAC):

```bash
ffmpeg -i output/Cricket2026_FINAL_60s_16x9.mp4 -i output/audio_final.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -af "aresample=192000:resampler=soxr,alimiter=limit=0.82:attack=1:release=40:level=disabled,aresample=48000:resampler=soxr" \
  -shortest -movflags +faststart output/_mux.mp4
```

`build/core.py` is the type/light engine (gradient headlines with outline,
extrusion and glow; panels, bars, streaks, flares, bloom, grain, vignette).
`build/film2.py` holds the shots and the 60 s timeline, `build/audio2.py` the mix.

## Assets

* `assets/source/` — the three supplied 4K posters (2160×4320), untouched.
* `assets/plates/` — nine generated 16:9 cricket plates (stadium, batsman, bowler,
  catch, celebration, trophy, crowd, pitch, fireworks).
* `assets/audio/` — narrator takes (`v2_*.mp3`), v1 VO (`vo*.mp3`) kept for reference.
* `assets/fonts/` — Anton, Bebas Neue, Archivo Black, Barlow Condensed (SIL OFL).
* No logos, watermarks or third-party text appear anywhere in the film.
