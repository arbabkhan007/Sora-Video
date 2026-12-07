# Serenity — a cinematic journey by the sea

A 60-second, 16:9, 24 fps seaside film: slow drone moves over turquoise water, foam
on golden sand, palms in the breeze, surf exploding on dark rock, then golden hour
and a final horizon. No text, no logos, no watermarks, no stock footage.

**Deliverable:** `output/Serenity_60s_16x9.mp4` — 1920×1080, 24 fps, H.264 High,
AAC 192 kbps stereo, −16 LUFS.

## Shot list

| Time | Scene | Move | Grade |
|---|---|---|---|
| 0:00–0:06.6 | Aerial over crystal-clear turquoise lagoon | slow push-in, drifting right | aqua, glitter on the surface |
| 0:06.6–0:10 | Reveal: white-sand coastline and headland | 1.5 s dissolve, slow pull-back | clean daylight |
| 0:10–0:20 | Waves rolling onto golden sand, foam lace | low lateral dolly along the shoreline | warm |
| 0:20–0:30 | Palms over an empty beach, soft cumulus | tracking shot, opposite direction | warm |
| 0:30–0:40 | Surf crashing on coastal rock | push-in, backlit spray | dramatic |
| 0:40–0:50 | Golden hour: sun over the water, glitter path | slow push-in, god-rays | golden |
| 0:50–0:55.8 | Whole coastline at sunset from the air | pull-back and rise | dusk |
| 0:55.8–1:00 | Final ocean horizon, sun on the water | slow drift, fade to black | dusk |

Every cut is a hard scene from a still plate carried by a single continuous camera
move — eased, never jumping — with 1.3–1.7 s optical dissolves between scenes, a
1.6 s fade up from black and a 1.8 s fade out, plus a low float wobble so the camera
reads as a drone in light air.

## How it is made

* `build/core.py` — plate camera (crop/scale through a virtual lens), film grade,
  highlight bloom, moving water glitter, god-rays, sea haze, grain, vignette.
* `build/film.py` — the eight shots, the timeline with dissolves, the encoder pipe.
  `python3 build/film.py stills` writes a 12-frame QC contact sheet without encoding.
* `build/audio.py` — the soundtrack, written from scratch: A-major pad progression
  (I–V–vi–IV at 66 BPM), felt-piano arpeggios that thicken as the film builds,
  string swells from the rocks onward, high bells in the golden hour, a two-layer
  ocean bed (rumble + surf hiss with slow irregular swells), five distant gull calls,
  convolution reverb, −16 LUFS master.
* `build/mux.py` — attaches the audio and rewrites the MP4 with faststart.

```bash
python3 build/film.py render     # ~25 min on 2 cores, 1080p24
python3 build/audio.py
python3 build/mux.py
```

## Plates

Eight 16:9 stills in `assets/plates/`, generated for this project and upscaled ×2 with
an unsharp pass before the camera moves across them. Prompts follow one style header:
*ultra-realistic photograph, 16:9, ARRI Alexa 65, natural light, no people, no boats,
no text, no logos, cinematic travel documentary still* — with per-plate subjects:
ocean lagoon from 60 m, curving coastline from the air, wave on golden sand, palms in
the breeze, wave on volcanic rock, sun on the ocean at golden hour, coastline at
sunset from 120 m, and the final horizon.

## Notes

The film is built from generated stills plus camera motion and atmosphere, so the
ocean is photographic rather than simulated — there are no cartoon effects and no
warped geometry. If you supply real drone footage of the campus coastline, the same
grade, dissolve and sound bed can be laid over it.
