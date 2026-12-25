# Inter-House Cricket Tournament 2026 — official 60-second promo

**The Educators · Abdali Campus**
**Wednesday, 30 December 2026 · Saeed Sports City, Lahore**

A league-style cricket trailer: floodlit stadium, drone push, ball to the lens,
three house teams with their own colour identity, a battle montage and a trophy
under fireworks.

## Deliverable — `output/`

| File | Length | Format |
|---|---|---|
| `Cricket2026_InterHouse_60s_4K_16x9.mp4` | 60.00 s | 3840×2160 · 24 fps · H.264 High 5.1 + AAC 192k · −14 LUFS |

Exactly one film ships: the seven scenes below, in order, at exactly 60.0 s.
Earlier 60/30/15/reel cuts have been removed so there is no confusion about which
file is current.

## The seven scenes

| Scene | Time | Picture | On-screen text |
|---|---|---|---|
| 1 | 00:00–00:07 | black → streaks → floodlit stadium, drone push in, smoke, ball to camera | THE EDUCATORS / ABDALI CAMPUS · PROUDLY PRESENTS · INTER-HOUSE CRICKET TOURNAMENT 2026 |
| 2 | 00:07–00:14 | batsman, bowler, ball on bat | ONE GROUND. THREE TEAMS. ONE CHAMPION. · 30 DECEMBER 2026 · WEDNESDAY · SAEED SPORTS CITY |
| 3 | 00:14–00:24 | Falcon Strikers, gold/black | FALCON STRIKERS · CAPTAIN: MUHAMMAD ARBAB KHAN · GRADE 8 |
| 4 | 00:24–00:34 | Lion Kings, red/black | LION KINGS · CAPTAIN: AMER RASHEED · GRADES 9 & 10 |
| 5 | 00:34–00:44 | Dolphin Warriors, green/blue | DOLPHIN WARRIORS · CAPTAIN: RASHID ASHIQ · GRADE 7 |
| 6 | 00:44–00:53 | six, yorker, catch, stumps, celebration, trophy | WHO WILL RULE THE PITCH? · WHO WILL LIFT THE TROPHY? · THREE TEAMS. ONE DREAM. ONE CHAMPION. |
| 7 | 00:53–01:00 | trophy under fireworks → branded end card | THE EDUCATORS ABDALI CAMPUS · INTER-HOUSE CRICKET TOURNAMENT 2026 · 30 DECEMBER 2026 \| WEDNESDAY · SAEED SPORTS CITY · LET THE GAME BEGIN! |

Team identity is locked to the brief and to the supplied posters:

| # | Team | Grade | Captain | Colours |
|---|---|---|---|---|
| 01 | FALCON STRIKERS | Grade 8 | Muhammad Arbab Khan | yellow / black |
| 02 | LION KINGS | Grades 9 & 10 | Amer Rasheed | red / black / gold |
| 03 | DOLPHIN WARRIORS | Grade 7 | Rashid Ashiq | green / blue |

Each supplied 4K poster is used as the team's official crest, gold-framed, never
recoloured, renamed or redrawn. All three teams get identical screen time (10 s).

## Sound

* One narrator, one file per line, each line fits its scene window (long scenes
  are time-compressed up to 1.32× with pitch preserved rather than cut short).
* Voice chain: 85 Hz high-pass, +2 @160 Hz, +0.9 @1.2 kHz, +1.7 @3.1 kHz,
  −2.4 @7.2 kHz, 2.4:1 compression, short room, every line levelled to the same
  speech RMS.
* Score: E minor 128 BPM, heartbeat under the black, four-on-the-floor with
  claps and hats, brass ostinato, sub impacts on every cut, risers into the
  announcement, team intros, montage and finale, crowd bed, four fireworks.
* Music runs at −28 LUFS and ducks a further 7 dB under the voice; measured
  balance is **voice ≈ +18 dB over the music** in every speech window, with the
  bed coming back up in the gaps.
* Master: −14 LUFS integrated, true-peak limited to −0.4 dBTP before AAC.

Narration (verbatim from the brief):

> Get ready for the ultimate battle of talent, passion and determination! The Educators
> Abdali Campus proudly presents the Inter-House Cricket Tournament 2026! Three powerful
> teams. Three fearless captains. One ground where champions will rise! Representing Grade
> Eight! Led by Muhammad Arbab Khan, introducing the fearless Falcon Strikers! Fast, focused
> and ready to dominate! Representing Grades Nine and Ten! Led by Amer Rasheed, here come the
> mighty Lion Kings! Courage, strength and the hunger to conquer! Representing Grade Seven!
> Led by Rashid Ashiq, introducing the unstoppable Dolphin Warriors! United in spirit, powerful
> in action! Every run matters! Every wicket counts! Every moment brings us closer to glory!
> Who will rise and claim the crown? Thirty December, Wednesday! Saeed Sports City! The
> Educators Abdali Campus. Let the battle begin!

## Rebuild

```bash
python3 build/audio3.py             # voice fit + score + mix -> output/audio_final.wav
python3 build/film3.py stills       # 15-frame QC sheet -> build/qc_final.png
python3 build/film3.py render 4k    # -> output/Cricket2026_InterHouse_60s_4K_16x9.mp4
```

Mux (video copy + finished mix, true-peak limited inside AAC):

```bash
ffmpeg -i output/Cricket2026_InterHouse_60s_4K_16x9.mp4 -i output/audio_final.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -af "aresample=192000:resampler=soxr,alimiter=limit=0.82:attack=1:release=40:level=disabled,aresample=48000:resampler=soxr" \
  -shortest -movflags +faststart output/_mux.mp4
```

`build/core.py` is the type/light engine (gradient headlines with outline,
extrusion and glow; panels, bars, streaks, flares, bloom, grain, vignette).
`build/film3.py` holds the seven scenes and the 60 s timeline; `build/audio3.py`
holds the narration map and the mix. `build/prep.py` builds the crest cards from
the supplied posters. `build/film.py`, `build/film2.py` and `build/audio*.py`
are the earlier builds, kept for reference.

## Assets

* `assets/source/` — the three supplied 4K posters (2160×4320), untouched.
* `assets/plates/` — nine generated 16:9 cricket plates (stadium, batsman, bowler,
  catch, celebration, trophy, crowd, pitch, fireworks).
* `assets/audio/` — narrator takes `v3_*.mp3` (this cut) and `v2_*.mp3` / `vo*.mp3`
  from the earlier builds.
* `assets/fonts/` — Anton, Bebas Neue, Archivo Black, Barlow Condensed (SIL OFL).
* No logos, watermarks or third-party text appear anywhere in the film; the school
  crest in the supplied posters is used as supplied.
