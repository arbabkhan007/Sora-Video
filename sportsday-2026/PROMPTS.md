# Plate & narration prompt sheet

Everything on screen is either (a) supplied brand artwork, (b) an AI-generated
background plate listed here, (c) type set in code, or (d) simulated FX
(embers, confetti, light bursts, rays, grain) drawn per frame in `build/core.py`.

## Shared look for every background plate

> Cinematic sports-film still, 16:9, shot on 35 mm with anamorphic flares, night game
> under stadium floodlights, deep teal-and-gold grade, volumetric haze, high dynamic
> range, shallow depth of field, no text, no logos, no watermarks, no readable signage,
> photorealistic, film grain, dramatic rim light, South-Asian school sports setting.

Plates are generated at 1376×768–1408×768 and then upscaled ×2 with Lanczos +
unsharp mask in `build/prep.py`; the zoom/pan and grade are applied per shot.

| File | Subject prompt (on top of the shared look) |
|---|---|
| `stadium_aerial.png` | high aerial of a floodlit running track and football pitch at night, packed crowd in the stands, city skyline on the horizon, four light towers blazing |
| `students_ready.png` | five school athletes in tracksuits standing in a dark concrete stadium tunnel seen from behind, backlit silhouettes, haze and light spill from the pitch ahead |
| `sport_sprint.png` | low-angle track sprint, four young athletes in school colours exploding off the blocks, cinders flying, crowd bokeh behind |
| `sport_cricket.png` | schoolboy batsman mid-cover-drive under floodlights, ball and dust frozen, wicket-keeper behind, packed stands |
| `sport_football.png` | school footballers contesting a header under floodlights at night, turf spray, motion blur, golden rim light |
| `sport_tugofwar.png` | rope pull on a grass field, two teams of students leaning back at full strain, dust and heat haze, dramatic low sun |
| `trophy_hero.png` | a tall golden championship trophy on a plinth in an empty floodlit stadium, sparks and confetti in the air, strong god-rays, extreme contrast |
| `house_falcons.png` | golden eagle motif atmosphere: gold-and-black banners, eagles circling above a floodlit pitch, black smoke, gold light shafts |
| `house_lions.png` | crimson-and-gold atmosphere: red banners and smoke, a lion's silhouette in beams of light, embers, deep red grade |
| `finale_crowd.png` | celebratory night crowd from a low angle, confetti and fireworks overhead, arms raised, floodlights flaring through haze |

House **DOLPHINS** deliberately has no atmosphere plate of its own: it is built from
the same arena plate tinted emerald plus a feathered crop of the dolphin emblem taken
directly from the supplied banner, so the mascot stays exactly as designed.

## Narration takes (`assets/audio/vo*.mp3`)

Single synthetic announcer voice, deep and theatrical, English. Takes:

```
vo01_story     Every champion has a story. Every victory begins with a dream.
vo02_school    The Educators, Abdali Campus, proudly presents... Annual Sports Day,
               twenty twenty-six!
vo03_courage   A day when courage meets determination.
vo04_falcons   Falcons House. Fly. Fight. Win.
vo05_lions     Lions House. Roar. Rise. Reign.
vo06_dolphins  Dolphins House. Swim. Strike. Shine.
vo07_battle    Where every race brings a new challenge. Courage. Strength. Teamwork.
               Determination. Sportsmanship. Victory. And every moment creates a memory.
vo08_glory     Who will claim the glory? Who will rise as champions?
vo09_date      Five December. Beaconhouse Sports Complex.
vo10_finale    One school. Many houses. One champion. Are you ready? Let the games begin!
```

`build/audio.py` slices the multi-sentence takes on their internal pauses (energy
envelope + gap merge) so each word card can be hit individually, then lays the cues
onto each cut's own timeline before mixing with the score.

## Score

Written procedurally in D minor at 120 BPM: pad chords (Dm–B♭–F–C), a bass ostinato
that enters at the house reveals, full drums and brass stabs through the battle
section, timpani and a stripped-back pad under the trophy, brass hits on the date and
venue, then fireworks and a full ensemble for the finale. A crowd murmur bed sits under
the stadium shots. Narration is ducked against the music by 4.5 dB and the mix is
limited to −14 LUFS integrated with true peak below −1 dBFS.
